# API Keys 获取指南

本文档详细说明如何获取项目所需的各种 API Keys。

## 📋 配置优先级说明

### 🟢 MVP 最小配置（仅用于测试）

如果你只是想快速测试项目，**只需要配置 LLM 部分**，其他都可以留空：

```env
# 必须配置（二选一）
USE_MOCK_LLM=true   # 使用 Mock LLM，无需真实模型

# 或者配置真实的 Parallax 模型
PARALLAX_MODEL=deepseek-r1:7b
```

其他 API keys 都可以留空，程序会：
- 使用模拟数据（Mock 模式）
- 或使用免费 API（但可能有速率限制）

### 🟡 推荐配置（正常使用）

为了获得真实数据，建议至少配置以下：

1. **Parallax LLM** - 生成报告的核心
2. **CoinGecko** - 价格数据（免费版可用）
3. **RSS Feeds** - 新闻数据（无需 API key）

### 🔴 完整配置（所有功能）

如果要用到所有功能，需要配置所有 API keys。

---

## 🔑 API Keys 详细说明

### 1. LLM 配置（核心，必需）

#### Parallax 本地模型

**方式一：使用 Mock LLM（最简单，用于测试）**

```env
USE_MOCK_LLM=true
```

无需任何配置，直接使用模拟数据生成报告。

**方式二：使用真实 Parallax 模型（推荐）**

```env
PARALLAX_MODEL=deepseek-r1:7b
PARALLAX_URL=http://localhost:11434
```

**如何配置 Parallax：**

1. 安装 Parallax（如果还没安装）
   ```bash
   # 安装 Parallax（根据你的系统选择）
   # MacOS
   brew install parallax
   
   # 或下载：https://parallax.dev/
   ```

2. 下载模型
   ```bash
   # 下载模型（例如 DeepSeek）
   parallax pull deepseek-r1:7b
   
   # 或 Qwen
   parallax pull qwen2.5:14b
   ```

3. 运行 Parallax 服务
   ```bash
   # 启动 Parallax 服务
   parallax serve
   ```

4. 验证是否运行
   ```bash
   curl http://localhost:11434/api/tags
   ```

5. 在 `.env` 中配置模型名称
   ```env
   PARALLAX_MODEL=deepseek-r1:7b
   PARALLAX_URL=http://localhost:11434
   ```

---

### 2. 数据源 API Keys

#### 2.1 CoinGecko API Key（可选，推荐）

**用途：** 获取加密货币价格数据

**是否必需：** ❌ 可选（免费版无需 API key，但有速率限制）

**获取方式：**

1. 访问：https://www.coingecko.com/api/pricing
2. 注册账号（免费）
3. 选择免费套餐（Free Plan）
   - 限制：10-50 calls/minute
   - 对于每日一次的报告，完全够用
4. 获取 API Key
5. 填入 `.env`：
   ```env
   COINGECKO_API_KEY=你的_api_key
   ```

**如果不填写：**
- 程序仍可使用免费 API（有速率限制）
- 如果频繁调用可能被限流

---

#### 2.2 Etherscan API Key（可选）

**用途：** 获取以太坊链上数据（大额转账、交易等）

**是否必需：** ❌ 可选（免费版有速率限制）

**获取方式：**

1. 访问：https://etherscan.io/apis
2. 注册账号（免费）
3. 创建 API Key
   - 免费版限制：5 calls/second
4. 填入 `.env`：
   ```env
   ETHERSCAN_API_KEY=你的_api_key
   ```

**如果不填写：**
- 程序会尝试使用模拟数据
- 或跳过巨鲸数据抓取

---

#### 2.3 Arkham API Key（可选）

**用途：** 专业的链上数据分析，巨鲸地址识别

**是否必需：** ❌ 可选

**获取方式：**

1. 访问：https://platform.arkhamintelligence.com/
2. 注册账号
3. 申请 API 访问权限（可能需要审核）
4. 填入 `.env`：
   ```env
   ARKHAM_API_KEY=你的_api_key
   ```

**如果不填写：**
- 程序会使用其他数据源或模拟数据

---

#### 2.4 Whale Alert API Key（可选）

**用途：** 大额转账监控

**是否必需：** ❌ 可选

**获取方式：**

1. 访问：https://whale-alert.io/
2. 注册账号
3. 获取 API Key（免费版有限制）
4. 填入 `.env`：
   ```env
   WHALE_ALERT_API_KEY=你的_api_key
   ```

**如果不填写：**
- 程序会使用其他数据源（如 Etherscan）或模拟数据

---

### 3. 发布渠道配置

#### 3.1 Telegram Bot（可选）

**用途：** 自动发布日报到 Telegram 频道/群组

**是否必需：** ❌ 可选（可以手动复制报告发布）

**配置步骤：**

1. **创建 Telegram Bot**
   - 打开 Telegram，搜索 `@BotFather`
   - 发送 `/newbot` 创建新 bot
   - 按照提示设置 bot 名称和用户名
   - 保存返回的 `Bot Token`

2. **获取 Chat ID**
   - 将 bot 添加到你的频道/群组
   - 发送一条消息
   - 访问：`https://api.telegram.org/bot<你的BOT_TOKEN>/getUpdates`
   - 在返回的 JSON 中找到 `chat.id`

3. **填入 `.env`**：
   ```env
   TELEGRAM_BOT_TOKEN=你的_bot_token
   TELEGRAM_CHAT_ID=你的_chat_id
   ```

**如果不填写：**
- 不会自动发布到 Telegram
- 可以手动复制报告内容发布

---

#### 3.2 X (Twitter) API（可选）

**用途：** 自动发布日报到 X/Twitter

**是否必需：** ❌ 可选

**获取方式：**

1. 访问：https://developer.twitter.com/
2. 注册开发者账号（可能需要申请）
3. 创建 App
4. 获取以下信息：
   - API Key
   - API Secret
   - Access Token
   - Access Token Secret
   - Bearer Token（可选）

5. **填入 `.env`**：
   ```env
   X_API_KEY=你的_api_key
   X_API_SECRET=你的_api_secret
   X_ACCESS_TOKEN=你的_access_token
   X_ACCESS_TOKEN_SECRET=你的_access_token_secret
   X_BEARER_TOKEN=你的_bearer_token  # 可选
   ```

**如果不填写：**
- 不会自动发布到 X
- 程序会生成可复制的文本文件（`data/x_post.txt`）
- 可以手动复制发布

---

## 🚀 快速开始配置

### 最简单配置（测试用）

```bash
# 1. 复制配置文件
cp .env.example .env

# 2. 编辑 .env，只配置 Mock LLM
# 设置：USE_MOCK_LLM=true
```

### 推荐配置（真实使用）

```bash
# 1. 配置 Parallax（必须）
# 参考上面的 Parallax 配置步骤

# 2. 配置 CoinGecko（推荐，免费）
# 注册并获取 API key

# 3. 其他可暂时留空
```

### 完整配置（所有功能）

按照上面的说明，逐步配置所有 API keys。

---

## ✅ 配置验证

配置完成后，可以运行测试：

```bash
# 测试 Mock LLM 模式
python3 -m src.main --use-mock-llm

# 测试真实 Parallax
python3 -m src.main
```

如果看到成功生成报告，说明配置正确！

---

## 💡 提示

1. **API Key 安全**
   - 不要将 `.env` 文件提交到 Git
   - `.env` 已经在 `.gitignore` 中

2. **免费限制**
   - 大多数免费 API 都有速率限制
   - 对于每日一次的报告，免费额度通常够用

3. **逐步配置**
   - 可以先只配置 LLM，其他用模拟数据
   - 根据需求逐步添加其他 API keys

4. **错误处理**
   - 如果某个 API key 无效，程序会记录错误但继续运行
   - 会使用备用数据源或模拟数据

---

## 📞 需要帮助？

如果遇到问题：
1. 查看日志文件：`logs/main_YYYYMMDD.log`
2. 检查 API key 是否正确
3. 确认 API 服务是否正常运行

