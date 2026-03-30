# Immigration Tracker

一个精简后的单文件工具，用来从移民局出入境 PDF 或标准化记录文件中统计出境天数。

核心工具文件只有：

- `immigration_tracker.py`

历史上的旧脚本已经从当前版本移除，但仍保留在 Git 历史中，需要时可以通过 Git 恢复。

## 安装环境

项目提供了一个环境配置文件：

- `environment.yml`

推荐直接执行：

```bash
conda env create -f environment.yml
conda activate immigration-tracker
```

如果你不使用 Conda，当前工具实际只依赖一个三方包，也可以手动安装：

```bash
python3 -m pip install "PyPDF2>=3.0.0,<4.0.0"
```

## 用法

### 直接分析 PDF

```bash
python3 immigration_tracker.py 你的PDF文件名.pdf
```

### 当前目录只有一个 PDF 时自动探测

```bash
python3 immigration_tracker.py
```

### 指定统计时间边界

```bash
python3 immigration_tracker.py 你的PDF文件名.pdf --from 20260101
python3 immigration_tracker.py 你的PDF文件名.pdf --to 20251231
python3 immigration_tracker.py 你的PDF文件名.pdf --from 20251101 --to 20251231
```

### 导出标准化记录

```bash
python3 immigration_tracker.py 你的PDF文件名.pdf --save-records travel_records.txt
```

## 规则

- 每条 `出境` 与它之后最近的一条 `入境` 配对。
- 出境当天和入境当天都计入总出境天数。
- 不能正确配对的异常记录不会计入总统计，但会在输出中单独列出。
- `--from` 和 `--to` 只接受 `YYYYMMDD` 格式。
- 跨统计边界的有效区间会按边界裁剪后再计入总天数。

## 输出内容

程序会输出：

- 输入文件
- 文件记录区间
- 实际统计区间
- 总出境天数
- 每个有效出境区间的起止日期和天数
- 未计入统计的异常记录

## 当前仓库保留内容

- `immigration_tracker.py`：唯一工具入口
- `environment.yml`：环境配置
- `README.md`：使用说明

用户自己的 PDF 和 `travel_records.txt` 属于输入数据，不属于工具代码。
