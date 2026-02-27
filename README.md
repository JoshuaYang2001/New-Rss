# AI Daily Digest - 每日 AI 资讯日报生成器

> 自动抓取全球 AI 领域 RSS 源，通过 Claude 生成中文日报摘要

## 系统架构

```
┌─────────────────────────────────────────────────┐
│                   run.sh / cron                  │
│              (入口 & 定时调度)                     │
└──────────────────────┬──────────────────────────┘
                       │
                       ▼
              ┌────────────────┐
              │    main.py     │
              │  (主控流程)     │
              └───┬────────┬───┘
                  │        │
         ┌────────┘        └────────┐
         ▼                          ▼
┌────────────────┐        ┌────────────────┐
│  fetcher.py    │        │ summarizer.py  │
│  RSS 抓取模块   │        │ Claude AI 摘要  │
└───────┬────────┘        └───────┬────────┘
        │                         │
        ▼                         ▼
┌────────────────┐        ┌────────────────┐
│  RSS Sources   │        │ Anthropic API  │
│  (14 个源)      │        │ (Claude Sonnet)│
└────────────────┘        └────────────────┘
        │                         │
        └────────────┬────────────┘
                     ▼
            ┌────────────────┐
            │  output/*.md   │
            │  Markdown 日报  │
            └────────────────┘
```

**工作流程：** RSS 抓取 → 按分类整理 → Claude 生成中文摘要 → 输出 Markdown 日报

## 项目结构

```
ai-daily-digest/
├── main.py            # 主入口，串联抓取→摘要→保存流程
├── fetcher.py         # RSS 抓取模块，解析 feedparser 数据
├── summarizer.py      # Claude API 调用，生成中文日报摘要
├── feeds.json         # RSS 源配置（14 个源，5 个分类）
├── run.sh             # 运行脚本，自动管理 venv 和环境变量
├── setup-cron.sh      # cron 定时任务安装脚本（每天 7:00）
├── requirements.txt   # Python 依赖
├── .env.example       # 环境变量模板
├── .gitignore         # Git 忽略规则
├── output/            # 生成的日报输出目录
└── logs/              # 运行日志目录
```

## 完整安装/运行流程

### 1. 克隆项目

```bash
git clone git@github.com:JoshuaYang2001/New-Rss.git
cd New-Rss
```

### 2. 创建虚拟环境并安装依赖

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入你的 Anthropic API Key
```

### 4. 运行

```bash
# 方式一：直接运行
chmod +x run.sh
./run.sh

# 方式二：手动运行
source venv/bin/activate
export ANTHROPIC_API_KEY=your-key
python3 main.py
```

### 5. 设置定时任务（可选）

```bash
chmod +x setup-cron.sh
./setup-cron.sh
# 每天早上 7:00 自动生成日报
```

生成的日报保存在 `output/ai-digest-YYYY-MM-DD.md`。

## RSS 源覆盖

| 分类 | 源 |
|------|-----|
| 行业媒体 | TechCrunch AI, The Verge AI, MIT Tech Review, Ars Technica |
| AI 实验室 | OpenAI Blog, Google AI Blog, Hugging Face Blog |
| 学术研究 | arXiv CS.AI, arXiv CS.CL, Papers With Code |
| 社区讨论 | Hacker News, Reddit r/MachineLearning |
| 中文媒体 | 机器之心, 量子位 |

## 踩坑总结

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| feedparser 解析失败 | 部分 RSS 源返回非标准格式 | 用 httpx 先获取原始内容再交给 feedparser |
| 日期解析报错 | 各源日期格式不统一 | 用 python-dateutil 自动识别，遍历多个字段 |
| 文章数量过多导致 token 超限 | 14 个源 × 10 篇 = 140 篇 | 设置 max_articles_total=50，按比例裁剪 |
| cron 环境变量丢失 | cron 不加载 shell profile | run.sh 中主动读取 .env 文件 |
| 部分 RSS 源超时 | 网络不稳定或源服务器慢 | httpx 设置 15s 超时，失败跳过不阻塞 |
