# 快速开始指南

## 📝 第一步：复制配置文件

```bash
# 复制配置示例文件
cp env.example .env
```

## 🔧 第二步：配置 .env 文件

### 最简单的配置（用于测试）

如果你只是想快速测试项目，只需要设置：

```env
USE_MOCK_LLM=true
```

这样就不需要配置任何 API keys，程序会使用模拟数据生成报告。

### 推荐配置（真实使用）

#### 1. 配置 Parallax LLM（必需）

选择以下两种方式之一：

**方式 A：使用 Mock LLM（测试）**
```env
USE_MOCK_LLM=true
```

**方式 B：使用真实 Parallax 模型**

```env
USE_MOCK_LLM=false
PARALLAX_MODEL=deepseek-r1:7b
PARALLAX_URL=http://localhost:11434
```

**如何启动 Parallax：**
```bash
# 1. 启动 Parallax 服务
parallax serve

# 2. 验证是否运行
curl http://localhost:11434/api/tags
```

#### 2. 配置 CoinGecko（推荐，免费）

```env
COINGECKO_API_KEY=你的_api_key
```

**获取方式：**
- 访问：https://www.coingecko.com/api/pricing
- 注册免费账号
- 获取 API Key

#### 3. 其他配置（可选）

其他 API keys 可以先留空，程序会使用模拟数据或跳过相关功能。

---

## ✅ 第三步：测试运行

```bash
# 使用 Mock LLM 测试
python3 -m src.main --use-mock-llm

# 或使用真实 Parallax
python3 -m src.main
```

如果看到生成报告，说明配置成功！

---

## 📋 配置检查清单

### 最小配置（测试用）
- [ ] 设置 `USE_MOCK_LLM=true`

### 推荐配置（真实使用）
- [ ] 配置 Parallax 模型名称
- [ ] 启动 Parallax 服务
- [ ] 配置 CoinGecko API Key（可选，推荐）

### 完整配置（所有功能）
- [ ] Parallax LLM
- [ ] CoinGecko API Key
- [ ] Etherscan API Key（可选）
- [ ] Telegram Bot（可选，用于自动发布）
- [ ] X API（可选，用于自动发布）

---

## 💡 常见问题

### Q: 不配置 API keys 能运行吗？
A: 可以！设置 `USE_MOCK_LLM=true` 就能运行，只是数据是模拟的。

### Q: 哪些 API key 是必需的？
A: 只有 LLM 配置是必需的（可以用 Mock）。其他都是可选的。

### Q: 如何获取 API keys？
A: 详细说明请查看 `API_KEYS_GUIDE.md`

### Q: 配置出错怎么办？
A: 查看日志文件：`logs/main_YYYYMMDD.log`

---

## 🚀 下一步

配置完成后，可以：
1. 运行一次测试生成报告
2. 查看生成的报告：`data/reports/dailyReport-YYYY-MM-DD.md`
3. 设置自动调度（cron）
4. 配置发布渠道（Telegram/X）

详细信息请查看 `README.md` 和 `API_KEYS_GUIDE.md`

