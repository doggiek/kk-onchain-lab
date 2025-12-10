# 故障排除指南

## ❌ 错误：`FileNotFoundError: [Errno 2] No such file or directory: 'parallax'`

### 问题原因
程序尝试调用 Parallax LLM，但系统找不到 `parallax` 命令。

### 解决方案

**方案一：使用 Mock LLM（推荐，用于测试）**

1. 确保 `.env` 文件中设置了：
   ```env
   USE_MOCK_LLM=true
   ```

2. 或者运行命令时添加参数：
   ```bash
   python3 -m src.main --use-mock-llm
   ```

**方案二：安装并配置 Parallax**

如果你有 Parallax 环境，可以：

1. 安装 Parallax（如果还没安装）
2. 启动 Parallax 服务：
   ```bash
   parallax serve
   ```
3. 确保 Parallax 在系统 PATH 中，或配置 `.env`：
   ```env
   PARALLAX_PATH=/path/to/parallax
   USE_MOCK_LLM=false
   ```

---

## ✅ 快速修复步骤

1. **检查 `.env` 配置**
   ```bash
   cat .env | grep USE_MOCK_LLM
   ```
   应该显示：`USE_MOCK_LLM=true`

2. **如果没有 `.env` 文件，创建一个**
   ```bash
   cp env.example .env
   # 编辑 .env，设置 USE_MOCK_LLM=true
   ```

3. **使用 Mock LLM 运行**
   ```bash
   source .venv/bin/activate
   python3 -m src.main --use-mock-llm
   ```

---

## 🔍 验证配置是否正确读取

运行以下命令检查配置：

```bash
source .venv/bin/activate
python3 -c "from src.config import Config; print(f'USE_MOCK_LLM: {Config.USE_MOCK_LLM}')"
```

如果显示 `USE_MOCK_LLM: True`，说明配置正确。

---

## 📝 常见问题

### Q: 为什么设置了 `.env` 还是不工作？

A: 确保：
1. `.env` 文件在项目根目录
2. 文件格式正确（`KEY=value`，没有空格）
3. 如果修改了 `.env`，重新运行程序

### Q: 如何强制使用 Mock LLM？

A: 在命令行添加 `--use-mock-llm` 参数：
```bash
python3 -m src.main --use-mock-llm
```

### Q: Mock LLM 和真实 Parallax 有什么区别？

A:
- **Mock LLM**: 使用预设模板生成报告，无需真实 LLM，用于测试
- **Parallax LLM**: 使用真实的 AI 模型生成报告，需要安装 Parallax

---

## 🚀 当前推荐配置

对于测试和快速开始，建议使用：

```env
# .env 文件
USE_MOCK_LLM=true
PARALLAX_MODEL=deepseek-r1:7b
```

这样程序会：
- ✅ 使用 Mock LLM（无需安装 Parallax）
- ✅ 抓取真实数据（价格、新闻等）
- ✅ 生成模拟报告

运行：
```bash
source .venv/bin/activate
python3 -m src.main
```

