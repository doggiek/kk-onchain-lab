# 项目结构说明

## 📁 目录结构

```
kk-onchain-lab/
├── data/                          # 数据目录
│   ├── reports/                   # 生成的日报（Markdown）
│   │   └── dailyReport-YYYY-MM-DD.md
│   ├── charts/                    # 生成的图表（PNG/SVG）
│   │   ├── price-chart-YYYY-MM-DD.png
│   │   └── whale-flow-YYYY-MM-DD.png
│   ├── snapshots/                 # 数据快照（用于历史对比）
│   └── templates/                 # 模板文件
│       └── daily_report_template.md
│
├── src/                           # 源代码
│   ├── ingest/                    # 数据抓取模块
│   │   ├── __init__.py
│   │   ├── price.py              # CoinGecko 价格数据
│   │   ├── whales.py             # 巨鲸转账数据（多源）
│   │   ├── news_rss.py           # RSS 新闻抓取
│   │   └── tvl.py                # DefiLlama TVL 数据
│   │
│   ├── core/                      # 核心处理模块
│   │   ├── __init__.py
│   │   ├── aggregator.py         # 数据聚合与格式化
│   │   ├── prompt.py             # LLM Prompt 模板
│   │   └── llm_client.py         # Parallax LLM 客户端
│   │
│   ├── renderer/                  # 渲染模块
│   │   ├── __init__.py
│   │   ├── md_renderer.py        # Markdown 渲染与保存
│   │   └── chart.py              # 图表生成（matplotlib/plotly）
│   │
│   ├── publish/                   # 发布模块
│   │   ├── __init__.py
│   │   ├── telegram.py           # Telegram Bot 发布
│   │   └── x_poster.py           # X (Twitter) 发布
│   │
│   ├── config.py                  # 配置管理
│   ├── main.py                    # 主程序入口
│   └── __init__.py
│
├── scripts/                       # 脚本
│   └── run_daily.sh              # 每日运行脚本
│
├── logs/                          # 日志目录
│   └── main_YYYYMMDD.log
│
├── .gitignore                     # Git 忽略文件
├── .env.example                   # 环境变量示例
├── requirements.txt               # Python 依赖
├── README.md                      # 项目说明
└── PROJECT_STRUCTURE.md           # 本文件
```

## 🔄 数据流程

```
1. 数据抓取 (ingest/)
   ├── price.py → CoinGecko API
   ├── whales.py → Etherscan/Arkham/Whale Alert
   ├── news_rss.py → RSS Feeds
   └── tvl.py → DefiLlama API
         ↓
2. 数据聚合 (core/aggregator.py)
   └── 统一格式，生成 Prompt 上下文
         ↓
3. LLM 生成 (core/llm_client.py)
   └── 调用 Parallax 生成日报内容
         ↓
4. 渲染输出 (renderer/)
   ├── md_renderer.py → 保存 Markdown
   └── chart.py → 生成图表
         ↓
5. 发布 (publish/)
   ├── telegram.py → Telegram
   └── x_poster.py → X (Twitter)
```

## 📝 主要文件说明

### 入口文件
- `src/main.py`: 主程序，整合所有模块，执行完整流程

### 配置
- `src/config.py`: 配置管理，从环境变量读取
- `.env.example`: 环境变量模板

### 数据抓取
- `src/ingest/price.py`: 价格数据（CoinGecko）
- `src/ingest/whales.py`: 巨鲸数据（多数据源）
- `src/ingest/news_rss.py`: 新闻 RSS
- `src/ingest/tvl.py`: TVL 数据（DefiLlama）

### 核心处理
- `src/core/aggregator.py`: 数据聚合与格式化
- `src/core/prompt.py`: Prompt 模板，确保输出格式一致
- `src/core/llm_client.py`: LLM 客户端（支持 Parallax CLI/HTTP）

### 渲染与发布
- `src/renderer/md_renderer.py`: Markdown 渲染与保存
- `src/renderer/chart.py`: 图表生成
- `src/publish/telegram.py`: Telegram 发布
- `src/publish/x_poster.py`: X 发布

## 🎯 使用方式

### 开发环境
```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env

# 测试运行（使用 Mock LLM）
python3 -m src.main --use-mock-llm
```

### 生产环境
```bash
# 使用脚本运行
./scripts/run_daily.sh

# 或直接运行
python3 -m src.main
```

### 自动化调度
```bash
# 添加到 crontab
0 9 * * * cd /path/to/kk-onchain-lab && ./scripts/run_daily.sh
```

## 📊 输出示例

运行后会在 `data/reports/` 生成类似以下格式的日报：

```markdown
# DailyChain.AI — 2025-01-24（自动生成）

## 🔥 今日要点（TL;DR）
- BTC ↓0.5% ，ETH ↑2.3%；
- 巨鲸：0xabc 三笔净买入 3500 ETH（$12.3M）；

## 🐳 巨鲸动向
1. **买入**：0xabc — 3500 ETH（$12.3M） — 来源：Binance
...

## 📈 市场情绪（AI 总结）
> 市场短期情绪偏热...

## 📰 今日要闻
- ETH ETF 资金流入创下新高（来源：CoinDesk）
...

## ⚠️ 风险提示
> 本报告为信息汇总，不构成投资建议。
```

## 🔧 扩展建议

1. **添加更多数据源**：在 `src/ingest/` 添加新的抓取模块
2. **自定义 Prompt**：修改 `src/core/prompt.py`
3. **新的发布渠道**：在 `src/publish/` 添加新模块
4. **数据持久化**：添加数据库模块（SQLite/Postgres）
5. **Web Dashboard**：使用 Next.js 创建前端界面

