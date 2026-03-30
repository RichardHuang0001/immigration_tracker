from datetime import datetime

def load_records(filename):
    records = []

    with open(filename, 'r', encoding='utf-8') as file:
        for raw_line in file:
            line = raw_line.strip()
            if not line:
                continue

            parts = line.split('\t')
            if len(parts) != 2:
                continue

            action = parts[0]
            date_str = parts[1]
            date_obj = datetime.strptime(date_str, '%Y/%m/%d')
            records.append((action, date_obj))

    return records

def calculate_travel_days(filename):
    records = load_records(filename)

    # travel_records.txt 按 PDF 序号顺序写出，即最新记录在前。
    # 对于“已完成的境外停留”，正确的配对方式是：
    # 当前记录是“入境”，且下一条更早的记录是对应的“出境”。
    total_days = 0
    trips = []

    for i in range(len(records) - 1):
        action, date = records[i]
        next_action, next_date = records[i + 1]

        if action == '入境' and next_action == '出境':
            entry_date = date
            exit_date = next_date
            days = (entry_date - exit_date).days + 1

            if days <= 0:
                raise ValueError(
                    f'检测到异常配对: 出境 {exit_date:%Y/%m/%d}, 入境 {entry_date:%Y/%m/%d}'
                )

            total_days += days
            trips.append({
                'entry': entry_date.strftime('%Y/%m/%d'),
                'exit': exit_date.strftime('%Y/%m/%d'),
                'days': days
            })

    return total_days, trips, records

def main():
    filename = 'travel_records.txt'
    total_days, trips, records = calculate_travel_days(filename)
    
    print("出入境记录分析：")
    print("=" * 60)
    
    # 按时间顺序排序（最新的在前）
    trips.sort(key=lambda x: x['entry'], reverse=True)
    
    for i, trip in enumerate(trips, 1):
        print(f"{i:2d}. 出境: {trip['exit']} - 入境: {trip['entry']} ({trip['days']}天)")
    
    print("=" * 60)
    print(f"总计已完成出行次数: {len(trips)} 次")
    print(f"总计境外停留时间: {total_days} 天")

    if trips:
        avg_days = total_days / len(trips)
        print(f"平均每次出行: {avg_days:.1f} 天")

    if records and records[0][0] == '出境':
        print("提示: 最新一条记录是出境，说明当前可能仍有一段未完成行程，未计入已完成统计。")

if __name__ == "__main__":
    main()
