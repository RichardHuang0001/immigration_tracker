# Immigration Tracker

🛂 一个用于分析个人出入境记录的 Python 工具，自动计算已完成行程的境外停留天数并生成统计报告。

## ✨ 功能特点

- 📄 **自动提取** - 从PDF文件中提取出入境记录
- 📊 **智能计算** - 自动计算每次已完成行程的停留天数
- 📈 **统计分析** - 生成详细的旅行统计报告
- 🚀 **简单易用** - 两条命令即可完成分析

## 🚀 快速开始

### 1️⃣ 安装依赖
```bash
pip install -r requirements.txt
```

### 2️⃣ 获取数据
在微信小程序搜索 **"移民局"**，下载出入境记录PDF文件到项目目录。

### 3️⃣ 配置文件路径
打开 `extract_records.py`，修改 `pdf_path` 变量为你下载的PDF文件名：
```python
# 修改这一行，替换为你的PDF文件名
pdf_path = "你的PDF文件名.pdf"
```

### 4️⃣ 运行分析
```bash
# 提取PDF数据
python3 extract_records.py

# 分析全部记录范围内的出境天数
python3 analyze_stays.py

# 只统计指定起始日期之后的出境天数
python3 analyze_stays.py --from 20260101

# 只统计指定结束日期之前的出境天数
python3 analyze_stays.py --to 20251231

# 统计自定义区间内的出境天数
python3 analyze_stays.py --from 20251101 --to 20251231
```

## 📊 输出示例

```
出入境记录分析：
============================================================
 1. 出境: 2024/12/15 - 入境: 2024/12/15 (1天)
 2. 出境: 2024/11/08 - 入境: 2024/11/08 (1天)
 3. 出境: 2024/10/12 - 入境: 2024/10/18 (7天)
 4. 出境: 2024/09/24 - 入境: 2024/09/25 (2天)
 ...
============================================================
📈 总计已完成出行次数: 23 次
⏱️  总计境外停留时间: 270 天
📊 平均每次出行: 11.7 天
```

## 📁 项目结构

```
immigration-tracker/
├── 📄 extract_records.py    # PDF数据提取器
├── 📊 analyze_stays.py      # 停留天数分析器
├── 📋 travel_records.txt    # 出入境数据文件
├── 📦 requirements.txt      # 项目依赖
└── 📖 README.md            # 使用说明
```

## ⚙️ 技术要求

- **Python** 3.6+
- **PyPDF2** 3.0.0+

## 🛠️ 工作原理

### 数据提取 (`extract_records.py`)
- 使用PyPDF2解析PDF文件
- 正则表达式匹配出入境记录
- 标准化日期格式输出

### 停留分析 (`analyze_stays.py`)
- 读取标准化数据文件
- 按记录顺序，将每条 `出境` 与其后的最近一条 `入境` 配对成有效区间
- 计算出境天数：`(入境日期 - 出境日期) + 1天`
- 支持通过 `--from YYYYMMDD` 和 `--to YYYYMMDD` 指定统计边界，任一参数都可单独省略
- 跨统计边界的有效区间会按统计边界裁剪后再计入总天数
- 未能正确配对的异常记录不会计入总统计，但会在输出中单独列出

### 数据格式
```
出境	2024/12/15
入境	2024/12/15
出境	2024/11/8
入境	2024/11/8
```

## ❓ 常见问题

<details>
<summary><strong>PDF提取失败怎么办？</strong></summary>

1. 检查PDF文件完整性
2. 确认PDF文件路径在 `extract_records.py` 中配置正确
3. 尝试重新下载PDF
4. 手动创建 `travel_records.txt` 文件
</details>

<details>
<summary><strong>支持哪些PDF格式？</strong></summary>

支持中国移民局标准格式的出入境记录PDF文件。
</details>

<details>
<summary><strong>计算逻辑是什么？</strong></summary>

- **正常情况**: `(入境日期 - 出境日期) + 1天`
- **当天往返**: 算作1天
- **配对规则**: `travel_records.txt` 按 PDF 的最新到最旧顺序保存，统计时每条 `出境` 配对其后的最近一条 `入境`
- **日期参数**: `--from` 和 `--to` 只接受 8 位日期格式，例如 `20260101`
</details>

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**💡 提示**: 建议定期备份出入境记录，便于长期旅行模式分析。
