import argparse
import re
from datetime import datetime
from pathlib import Path

import PyPDF2


PDF_RECORD_PATTERN = re.compile(r"(\d+)\s+(入境|出境)\s+(\d{4}-\d{1,2}-\d{1,2})")


def parse_cli_date(value, label):
    try:
        return datetime.strptime(value, "%Y%m%d")
    except ValueError as exc:
        raise ValueError(f"{label} 参数格式错误: {value}，应为 8 位日期 YYYYMMDD") from exc


def format_date(date_obj):
    return date_obj.strftime("%Y/%m/%d")


def build_arg_parser():
    parser = argparse.ArgumentParser(
        description="从移民局 PDF 或记录文件中统计出境天数"
    )
    parser.add_argument(
        "input_path",
        nargs="?",
        help="输入文件路径，可为 PDF 或 travel_records.txt；省略时自动探测",
    )
    parser.add_argument(
        "--from",
        dest="from_date",
        help="统计起始日期，格式 YYYYMMDD",
    )
    parser.add_argument(
        "--to",
        dest="to_date",
        help="统计结束日期，格式 YYYYMMDD",
    )
    parser.add_argument(
        "--save-records",
        dest="save_records",
        help="将提取到的标准化记录保存到指定文件",
    )
    return parser


def resolve_input_path(input_arg):
    if input_arg:
        path = Path(input_arg).expanduser()
        if not path.exists():
            raise ValueError(f"输入文件不存在: {path}")
        return path

    pdf_files = sorted(Path.cwd().glob("*.pdf"))
    if len(pdf_files) == 1:
        return pdf_files[0]
    if len(pdf_files) > 1:
        names = ", ".join(path.name for path in pdf_files)
        raise ValueError(f"当前目录存在多个 PDF，请显式指定输入文件: {names}")

    txt_path = Path("travel_records.txt")
    if txt_path.exists():
        return txt_path

    raise ValueError("未找到可用输入文件，请传入 PDF 或记录文件路径")


def extract_records_from_pdf(pdf_path):
    with open(pdf_path, "rb") as file:
        pdf_reader = PyPDF2.PdfReader(file)
        full_text = "".join(page.extract_text() or "" for page in pdf_reader.pages)

    matches = PDF_RECORD_PATTERN.findall(full_text)
    if not matches:
        raise ValueError(f"未能从 PDF 中提取到出入境记录: {pdf_path}")

    records = []
    for seq_num_str, action, date_str in matches:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        records.append({
            "seq_num": int(seq_num_str),
            "action": action,
            "date": date_obj,
        })

    records.sort(key=lambda item: item["seq_num"])
    normalized_records = []
    for index, record in enumerate(records, start=1):
        normalized_records.append({
            "line_no": index,
            "action": record["action"],
            "date": record["date"],
        })

    return normalized_records


def load_records_from_text(text_path):
    records = []

    with open(text_path, "r", encoding="utf-8") as file:
        for line_no, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line:
                continue

            parts = line.split("\t")
            if len(parts) != 2:
                raise ValueError(f"第 {line_no} 行格式错误: {raw_line.rstrip()}")

            action, date_str = parts
            if action not in {"出境", "入境"}:
                raise ValueError(f"第 {line_no} 行动作类型错误: {action}")

            date_obj = datetime.strptime(date_str, "%Y/%m/%d")
            records.append({
                "line_no": line_no,
                "action": action,
                "date": date_obj,
            })

    return records


def load_records(input_path):
    suffix = input_path.suffix.lower()
    if suffix == ".pdf":
        return extract_records_from_pdf(input_path)
    return load_records_from_text(input_path)


def save_records(records, output_path):
    path = Path(output_path).expanduser()
    with open(path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(f"{record['action']}\t{format_date(record['date'])}\n")


def analyze_records(records):
    periods = []
    anomalies = []
    pending_entry = None

    for record in records:
        action = record["action"]
        date = record["date"]

        if action == "入境":
            if pending_entry is not None:
                anomalies.append({
                    "line_no": pending_entry["line_no"],
                    "action": pending_entry["action"],
                    "date": pending_entry["date"],
                    "reason": "在更早的记录中未找到对应的出境记录",
                })
            pending_entry = record
            continue

        if pending_entry is None:
            anomalies.append({
                "line_no": record["line_no"],
                "action": record["action"],
                "date": record["date"],
                "reason": "在更晚的记录中未找到对应的入境记录",
            })
            continue

        if date > pending_entry["date"]:
            anomalies.append({
                "line_no": record["line_no"],
                "action": record["action"],
                "date": record["date"],
                "reason": (
                    f"出境日期晚于已匹配的入境日期 "
                    f"{format_date(pending_entry['date'])}"
                ),
            })
            pending_entry = None
            continue

        periods.append({
            "exit": date,
            "entry": pending_entry["date"],
            "days": (pending_entry["date"] - date).days + 1,
            "exit_line": record["line_no"],
            "entry_line": pending_entry["line_no"],
        })
        pending_entry = None

    if pending_entry is not None:
        anomalies.append({
            "line_no": pending_entry["line_no"],
            "action": pending_entry["action"],
            "date": pending_entry["date"],
            "reason": "在更早的记录中未找到对应的出境记录",
        })

    overall_range = None
    if records:
        dates = [record["date"] for record in records]
        overall_range = (min(dates), max(dates))

    return {
        "records": records,
        "periods": periods,
        "anomalies": anomalies,
        "overall_range": overall_range,
    }


def get_effective_range(overall_range, from_arg, to_arg):
    if overall_range is None:
        return None

    range_start, range_end = overall_range
    effective_start = parse_cli_date(from_arg, "--from") if from_arg else range_start
    effective_end = parse_cli_date(to_arg, "--to") if to_arg else range_end

    if effective_start > effective_end:
        raise ValueError("--from 不能晚于 --to")

    return effective_start, effective_end


def clip_periods_to_range(periods, range_start, range_end):
    clipped_periods = []

    for period in periods:
        clipped_start = max(period["exit"], range_start)
        clipped_end = min(period["entry"], range_end)

        if clipped_start > clipped_end:
            continue

        clipped_periods.append({
            "exit": clipped_start,
            "entry": clipped_end,
            "days": (clipped_end - clipped_start).days + 1,
            "original_exit": period["exit"],
            "original_entry": period["entry"],
        })

    return clipped_periods


def filter_anomalies_by_range(anomalies, range_start, range_end):
    return [
        anomaly
        for anomaly in anomalies
        if range_start <= anomaly["date"] <= range_end
    ]


def print_report(source_path, overall_range, effective_range, periods, anomalies):
    print("出入境记录统计：")
    print("=" * 60)

    if overall_range is None:
        print("没有可分析的记录。")
        return

    print(f"输入文件: {source_path}")
    print(
        f"文件记录区间: {format_date(overall_range[0])} - "
        f"{format_date(overall_range[1])}"
    )
    print(
        f"统计区间: {format_date(effective_range[0])} - "
        f"{format_date(effective_range[1])}"
    )
    print(f"总出境天数: {sum(period['days'] for period in periods)} 天")
    print(f"有效出境区间数: {len(periods)}")
    print("=" * 60)
    print("有效出境区间：")

    if periods:
        for index, period in enumerate(periods, start=1):
            print(
                f"{index:2d}. {format_date(period['exit'])} - "
                f"{format_date(period['entry'])} ({period['days']}天)"
            )
    else:
        print("无")

    print("=" * 60)
    print("异常记录：")

    if anomalies:
        for index, anomaly in enumerate(anomalies, start=1):
            print(
                f"{index:2d}. 第{anomaly['line_no']}行 "
                f"{anomaly['action']} {format_date(anomaly['date'])} - "
                f"{anomaly['reason']}"
            )
    else:
        print("无")


def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    try:
        input_path = resolve_input_path(args.input_path)
        records = load_records(input_path)

        if args.save_records:
            save_records(records, args.save_records)

        analysis = analyze_records(records)
        overall_range = analysis["overall_range"]
        effective_range = get_effective_range(
            overall_range,
            args.from_date,
            args.to_date,
        )

        if effective_range is None:
            print_report(input_path, None, None, [], [])
            return

        periods = clip_periods_to_range(
            analysis["periods"],
            effective_range[0],
            effective_range[1],
        )
        anomalies = filter_anomalies_by_range(
            analysis["anomalies"],
            effective_range[0],
            effective_range[1],
        )
        print_report(input_path, overall_range, effective_range, periods, anomalies)
    except ValueError as exc:
        print("出入境记录统计：")
        print("=" * 60)
        print(f"错误: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
