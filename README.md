# Immigration Tracker

🛂 一个单文件的 Python 工具，直接从移民局 PDF 或标准化记录文件中统计出境天数并生成报告。

## ✨ 功能特点

- 📄 **自动提取** - 直接从 PDF 中提取出入境记录
- 📊 **智能计算** - 自动计算每个有效出境区间的天数
- 📈 **统计分析** - 生成总天数、逐段区间和异常记录报告
- 🚀 **单文件运行** - 用户只需一个 `.py` 文件和一条命令

## 🚀 快速开始

### 1️⃣ 安装依赖
```bash
pip install -r requirements.txt
```

### 2️⃣ 获取数据
在微信小程序搜索 **"移民局"**，下载出入境记录PDF文件到项目目录。

### 3️⃣ 运行分析
```bash
# 直接分析 PDF
python3 immigration_tracker.py 你的PDF文件名.pdf

# 当前目录只有一个 PDF 时，可以省略输入文件
python3 immigration_tracker.py

# 只统计指定起始日期之后的出境天数
python3 immigration_tracker.py 你的PDF文件名.pdf --from 20260101

# 只统计指定结束日期之前的出境天数
python3 immigration_tracker.py 你的PDF文件名.pdf --to 20251231

# 统计自定义区间内的出境天数
python3 immigration_tracker.py 你的PDF文件名.pdf --from 20251101 --to 20251231

# 如需导出标准化记录文件
python3 immigration_tracker.py 你的PDF文件名.pdf --save-records travel_records.txt
```

## 📊 输出示例

```
出入境记录统计：
============================================================
输入文件: 你的PDF文件名.pdf
文件记录区间: 2025/08/27 - 2026/03/22
统计区间: 2025/11/01 - 2025/12/31
总出境天数: 52 天
有效出境区间数: 9
============================================================
有效出境区间：
 1. 2025/12/25 - 2025/12/27 (3天)
 ...
```

## 📁 项目结构

```
immigration-tracker/
├── 📄 immigration_tracker.py # 单文件工具入口
├── 📄 extract_records.py     # 旧版 PDF 提取脚本
├── 📊 analyze_stays.py       # 旧版统计脚本
├── 📋 travel_records.txt    # 出入境数据文件
├── 📦 requirements.txt      # 项目依赖
└── 📖 README.md            # 使用说明
```

## ⚙️ 技术要求

- **Python** 3.6+
- **PyPDF2** 3.0.0+

## 🛠️ 工作原理

### 数据提取
- 使用PyPDF2解析PDF文件
- 正则表达式匹配出入境记录
- 支持将标准化日期格式保存为文本文件

### 出境统计
- 支持直接读取 PDF 或标准化数据文件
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
