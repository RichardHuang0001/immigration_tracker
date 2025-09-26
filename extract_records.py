import PyPDF2
import re
from datetime import datetime

def extract_entry_exit_data(pdf_path, output_path='travel_records.txt'):
    """
    从PDF中提取出入境数据并保存到文本文件
    """
    try:
        # 打开PDF文件
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            # 提取所有页面的文本
            full_text = ""
            for page in pdf_reader.pages:
                full_text += page.extract_text()
        
        print("提取的文本内容（前500字符）:")
        print(full_text[:500])
        print("=" * 50)
        
        # 主要使用第一个模式，它能匹配到所有记录
        pattern = r'(\d+)\s+(入境|出境)\s+(\d{4}-\d{1,2}-\d{1,2})'
        matches = re.findall(pattern, full_text)
        
        print(f"找到 {len(matches)} 条记录")
        
        records = []
        for match in matches:
            seq_num_str, action, date_str = match
            
            # 处理日期格式
            try:
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                formatted_date = date_obj.strftime('%Y/%m/%d')
                seq_num = int(seq_num_str)
                records.append((seq_num, action, formatted_date))
            except ValueError as e:
                print(f"日期解析错误: {date_str}, 错误: {e}")
                continue
        
        # 按序号排序
        records.sort(key=lambda x: x[0])
        
        # 写入文件
        with open(output_path, 'w', encoding='utf-8') as output_file:
            for seq_num, action, date in records:
                output_file.write(f"{action}\t{date}\n")
        
        print(f"成功提取 {len(records)} 条出入境记录")
        print(f"数据已保存到: {output_path}")
        
        # 显示前20条记录作为预览
        print("\n前20条记录:")
        for i, (seq_num, action, date) in enumerate(records[:20]):
            print(f"{i+1:2d}. {action}\t{date}")
        
        if len(records) > 20:
            print(f"... 还有 {len(records) - 20} 条记录")
        
        return records
        
    except Exception as e:
        print(f"处理PDF时出错: {e}")
        import traceback
        traceback.print_exc()
        return []

def main():
    # PDF文件路径
    pdf_path = "46555471a45d8f8d2843398caf762805.pdf"
    
    # 提取数据
    records = extract_entry_exit_data(pdf_path)
    
    if records:
        print(f"\n提取完成！共 {len(records)} 条记录")
        print("现在可以运行计算脚本了！")
    else:
        print("未能提取到数据，请检查PDF文件")

if __name__ == "__main__":
    main()