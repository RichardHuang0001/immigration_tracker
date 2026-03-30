import argparse
from datetime import datetime


def load_records(filename):
    records = []

    with open(filename, "r", encoding="utf-8") as file:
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


def analyze_exit_periods(filename):
    records = load_records(filename)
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
                    f"{pending_entry['date'].strftime('%Y/%m/%d')}"
                ),
            })
            pending_entry = None
            continue

        days = (pending_entry["date"] - date).days + 1
        periods.append({
            "exit": date,
            "entry": pending_entry["date"],
            "days": days,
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

    total_days = sum(period["days"] for period in periods)

    overall_range = None
    if records:
        dates = [record["date"] for record in records]
        overall_range = (min(dates), max(dates))

    return {
        "records": records,
        "periods": periods,
        "anomalies": anomalies,
        "total_days": total_days,
        "overall_range": overall_range,
    }


def format_date(date_obj):
    return date_obj.strftime("%Y/%m/%d")


def parse_cli_date(value, label):
    try:
        return datetime.strptime(value, "%Y%m%d")
    except ValueError as exc:
        raise ValueError(f"{label} 参数格式错误: {value}，应为 8 位日期 YYYYMMDD") from exc


def build_arg_parser():
    parser = argparse.ArgumentParser(description="统计出入境记录中的出境天数")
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
        "--file",
        default="travel_records.txt",
        help="要分析的记录文件，默认 travel_records.txt",
    )
    return parser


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


def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    print("出入境记录统计：")
    print("=" * 60)

    try:
        result = analyze_exit_periods(args.file)
        overall_range = result["overall_range"]

        if overall_range is None:
            print("没有可分析的记录。")
            return

        effective_range = get_effective_range(
            overall_range,
            args.from_date,
            args.to_date,
        )
        periods = clip_periods_to_range(
            result["periods"],
            effective_range[0],
            effective_range[1],
        )
        anomalies = filter_anomalies_by_range(
            result["anomalies"],
            effective_range[0],
            effective_range[1],
        )
        total_days = sum(period["days"] for period in periods)
    except ValueError as exc:
        print(f"错误: {exc}")
        raise SystemExit(1)

    print(
        f"文件记录区间: {format_date(overall_range[0])} - "
        f"{format_date(overall_range[1])}"
    )
    print(
        f"统计区间: {format_date(effective_range[0])} - "
        f"{format_date(effective_range[1])}"
    )
    print(f"总出境天数: {total_days} 天")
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


if __name__ == "__main__":
    main()
