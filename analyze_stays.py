from datetime import datetime

def calculate_travel_days(filename):
    # 读取文件
    with open(filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()
    
    # 解析数据
    records = []
    for line in lines:
        line = line.strip()
        if line:
            parts = line.split('\t')
            if len(parts) == 2:
                action = parts[0]
                date_str = parts[1]
                date_obj = datetime.strptime(date_str, '%Y/%m/%d')
                records.append((action, date_obj))
    
    # 计算出行天数
    total_days = 0
    trips = []
    
    i = 0
    while i < len(records):
        action, date = records[i]
        
        if action == '入境':
            entry_date = date
            # 寻找对应的出境记录
            exit_date = None
            
            # 向前查找最近的出境记录
            for j in range(i + 1, len(records)):
                if records[j][0] == '出境':
                    exit_date = records[j][1]
                    break
            
            if exit_date:
                # 计算天数：(入境日期 - 出境日期) + 1天
                days = (entry_date - exit_date).days + 1
                # 当天往返算1天（当入境和出境是同一天时）
                if entry_date == exit_date:
                    days = 1
                
                total_days += days
                trips.append({
                    'entry': entry_date.strftime('%Y/%m/%d'),
                    'exit': exit_date.strftime('%Y/%m/%d'),
                    'days': days
                })
        
        i += 1
    
    return total_days, trips

def main():
    filename = 'travel_records.txt'
    total_days, trips = calculate_travel_days(filename)
    
    print("出入境记录分析：")
    print("=" * 60)
    
    # 按时间顺序排序（最新的在前）
    trips.sort(key=lambda x: x['entry'], reverse=True)
    
    for i, trip in enumerate(trips, 1):
        print(f"{i:2d}. 出境: {trip['exit']} - 入境: {trip['entry']} ({trip['days']}天)")
    
    print("=" * 60)
    print(f"总计出行次数: {len(trips)} 次")
    print(f"总计在境时间: {total_days} 天")
    
    # 计算平均每次出行天数
    if trips:
        avg_days = total_days / len(trips)
        print(f"平均每次出行: {avg_days:.1f} 天")

if __name__ == "__main__":
    main()