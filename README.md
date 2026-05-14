# 中国药物临床试验登记与公示平台 爬虫系统

本项目旨在自动爬取 [中国药物临床试验登记与公示平台](https://www.chinadrugtrials.org.cn/) 的数据，并整理成 SQLite 数据库，同时支持每日新增研究的日报汇总。

## 功能特点

- **绕过反爬**: 针对网站的瑞数（Reshu）反爬系统，采用 Playwright 模拟真实浏览器行为及注入屏蔽脚本。
- **详尽字段**: 爬取超过 50 个核心字段，包括：
  - 登记号、试验状态、首次公示日期
  - 申请人及联系人详细信息（姓名、电话、邮箱、地址等）
  - 试验方案、分期、设计类型、受试者标准、试验分组
  - 主要研究者及研究机构信息
  - 入组人数统计及试验关键日期
- **自动分类**: 根据适应症关键词自动将研究分类为“肿瘤”或“慢病”。
- **每日更新**: 支持增量爬取，自动识别新登记项目并记录状态变更。
- **日报汇总**: 自动生成 Markdown 格式的日报，汇总当日新增公示项目。

## 安装要求

1. Python 3.8+
2. 安装依赖:
   ```bash
   pip install playwright beautifulsoup4
   playwright install chromium
   ```

## 使用说明

### 1. 初始化数据库
首次运行前需初始化数据库结构：
```bash
python init_db.py
```

### 2. 运行爬取与生成报表
运行完整的爬取流程：
```bash
# 默认爬取第一页并生成日报
python run_pipeline.py

# 指定爬取前 10 页（适用于首次建立数据库）
python run_pipeline.py --pages 10
```

### 3. 查看数据
- **数据库**: 数据存储在 `clinical_trials.db` 中，可以使用 SQLite 浏览器查看。
- **日报**: 日报以 `report_YYYY-MM-DD.md` 格式保存在当前目录。

## 文件说明
- `init_db.py`: 数据库初始化脚本。
- `parser.py`: HTML 详情页解析逻辑。
- `scraper.py`: 页面导航、反爬处理及详情页获取逻辑。
- `reporter.py`: 日报生成及增量标志位处理。
- `run_pipeline.py`: 系统的统一执行入口。
