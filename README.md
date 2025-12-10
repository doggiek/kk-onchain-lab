# DailyChain.AI - AI驱动的链上日报系统

本地 AI 驱动的链上日报：自动抓取巨鲸动向、链上资金流、市场情绪与新闻，使用本地 Parallax 模型做自然语言总结，一键产出适合 X / 小红书 / Telegram 的日报稿件。

## 🎯 项目简介

这是一个自动化 Web3 链上数据分析工具，能够：

- 📊 **自动抓取数据**：价格、巨鲸动向、TVL、新闻 RSS
- 🤖 **AI 生成报告**：使用本地 Parallax 模型（DeepSeek/Qwen）生成结构化日报
- 📈 **可视化图表**：自动生成价格、TVL、巨鲸流向图表
- 📱 **多渠道发布**：支持 Telegram、X (Twitter)、本地文件

## 📁 项目结构

```
kk-onchain-lab/
├── data/                      # 数据目录
│   ├── reports/               # 生成的日报（Markdown）
│   ├── charts/                # 生成的图表（PNG）
│   ├── snapshots/             # 数据快照
│   └── templates/             # 模板文件
│       └── daily_report_template.md
│
├── src/                       # 源代码
│   ├── ingest/                # 数据抓取模块
│   │   ├── price.py          # 价格数据（CoinGecko）
│   │   ├── whales.py         # 巨鲸数据（Etherscan/Arkham/Whale Alert）
│   │   └── news_rss.py       # 新闻 RSS（CoinDesk/The Block）
│   │
│   ├── core/                  # 核心模块
│   │   ├── aggregator.py     # 数据聚合器
│   │   ├── prompt.py         # Prompt 模板
│   │   └── llm_client.py     # LLM 客户端（Parallax）
│   │
│   ├── renderer/              # 渲染器模块
│   │   ├── md_renderer.py    # Markdown 渲染
│   │   └── chart.py          # 图表生成（matplotlib/plotly）
│   │
│   ├── publish/               # 发布模块
│   │   ├── telegram.py       # Telegram Bot
│   │   └── x_poster.py       # X (Twitter) 发布
│   │
│   ├── config.py              # 配置管理
│   └── main.py                # 主程序入口
│
├── scripts/                   # 脚本
│   └── run_daily.sh          # 每日运行脚本
│
├── logs/                      # 日志目录
│
├── requirements.txt           # Python 依赖
├── .env.example              # 环境变量示例
└── README.md                 # 项目说明
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.11+
- Parallax 已安装并配置（用于本地 LLM 推理）
- （可选）各种 API Keys（CoinGecko, Etherscan, Telegram, X 等）

### 2. 安装依赖

**推荐方式：使用安装脚本**

```bash
./install.sh
```

**或者手动安装：**

```bash
# 创建并激活虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

> **注意**：Python 3.11+ 需要虚拟环境。脚本 `run_daily.sh` 会自动激活虚拟环境。

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并填入你的配置：

```bash
cp .env.example .env
# 编辑 .env 文件
```

关键配置项：

```env
# LLM 配置
PARALLAX_MODEL=deepseek-r1:7b
PARALLAX_URL=http://localhost:11434

# 数据源 API（可选）
COINGECKO_API_KEY=
ETHERSCAN_API_KEY=
ARKHAM_API_KEY=

# 发布配置（可选）
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
X_API_KEY=
```

### 4. 运行测试（使用 Mock LLM）

```bash
python3 -m src.main --use-mock-llm
```

### 5. 运行实际生成（使用 Parallax）

确保 Parallax 正在运行，然后执行：

```bash
python3 -m src.main
```

或使用脚本：

```bash
./scripts/run_daily.sh
```

## 📝 日报模板

生成的日报格式如下（参考 `data/templates/daily_report_template.md`）：

```markdown
# DailyChain.AI — YYYY-MM-DD（自动生成）

## 🔥 今日要点（TL;DR）
- BTC ↓0.5% ，ETH ↑2.3%；
- 巨鲸：0xabc 三笔净买入 3500 ETH（$12.3M）；  
- TVL：Solana +3.1%，Ethereum -1.2%。

## 🐳 巨鲸动向
1. **买入**：0xabc — 3500 ETH（$12.3M） — 来源：Binance（疑机构）
...

## 📈 市场情绪（AI 总结）
> 市场短期情绪偏热...

## 📰 今日要闻
- ETH ETF 资金流入创下新高（来源：CoinDesk）
...

## ⚠️ 风险提示
> 本报告为信息汇总，不构成投资建议。
```

## 🔧 技术栈

### 后端
- **Python 3.11**：核心语言
- **FastAPI / Click**：HTTP/CLI 框架（未来扩展）
- **aiohttp / requests**：异步/同步 HTTP 客户端
- **feedparser**：RSS 解析
- **pandas**：数据处理（可选）

### LLM
- **Parallax**：本地 LLM 运行环境
- **DeepSeek / Qwen**：推荐的模型

### 数据存储
- **SQLite**：MVP 阶段（可扩展到 Postgres）
- **文件系统**：报告和图表存储

### 可视化
- **matplotlib**：基础图表
- **plotly**：交互式图表（可选）

### 调度
- **cron**：系统级调度
- **APScheduler**：程序内调度（可选）

## 📦 模块说明

### 数据抓取 (`src/ingest/`)

- **price.py**：从 CoinGecko 获取价格数据
- **whales.py**：从多个源获取巨鲸转账数据
- **news_rss.py**：抓取多个新闻源的 RSS

### 核心处理 (`src/core/`)

- **aggregator.py**：聚合所有数据源，统一格式
- **prompt.py**：生成结构化 Prompt，确保输出格式一致
- **llm_client.py**：调用本地 Parallax 模型生成报告

### 渲染与发布 (`src/renderer/`, `src/publish/`)

- **md_renderer.py**：渲染 Markdown 格式的报告
- **chart.py**：生成价格、TVL、巨鲸流向图表
- **telegram.py**：通过 Telegram Bot 发布
- **x_poster.py**：发布到 X 或生成可复制文本

## 🔄 自动化调度

### 使用 cron（推荐）

编辑 crontab：

```bash
crontab -e
```

添加每日 9 点执行：

```cron
0 9 * * * cd /path/to/kk-onchain-lab && ./scripts/run_daily.sh >> logs/cron.log 2>&1
```

### 使用 APScheduler（程序内）

TODO: 未来可以添加程序内调度功能

## 📊 输出文件

运行后会生成：

- `data/reports/dailyReport-YYYY-MM-DD.md`：日报文件
- `data/charts/price-chart-YYYY-MM-DD.png`：价格图表
- `data/charts/whale-flow-YYYY-MM-DD.png`：巨鲸流向图
- `logs/main_YYYYMMDD.log`：运行日志

## 🎯 使用场景

1. **个人工具**：每日自动生成链上日报，快速了解市场动态
2. **自媒体账号**：自动生成内容，节省时间
3. **项目展示**：作为作品展示给面试官/比赛评委
4. **数据分析**：积累历史数据，进行趋势分析

## 🚧 未来计划

- [ ] 添加 TVL 数据抓取（DefiLlama）
- [ ] 添加情绪分析（社交媒体/恐慌指数）
- [ ] 支持更多数据源（Dune, Flipside, Nansen）
- [ ] Web Dashboard（Next.js）
- [ ] 数据库持久化（Postgres）
- [ ] 历史数据查询和对比
- [ ] 更多发布渠道（小红书、Discord）

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**注意**：本项目仅用于信息汇总，不构成任何投资建议。使用前请确保遵守相关 API 的使用条款。
