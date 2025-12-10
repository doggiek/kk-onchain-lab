# 快速修复指南

## ✅ 问题：`error: externally-managed-environment`

这是 Python 3.11+ 的新特性，系统 Python 环境不允许直接安装包。

### 解决方案：使用虚拟环境

**你已经完成了！** 🎉

依赖已经在虚拟环境中安装好了。现在有两种使用方式：

### 方式一：手动激活虚拟环境（开发时）

```bash
# 激活虚拟环境
source .venv/bin/activate

# 现在可以直接使用 python 和 pip
python -m src.main --use-mock-llm
pip install 某个包

# 退出虚拟环境
deactivate
```

### 方式二：使用脚本（推荐，自动处理）

```bash
# 运行脚本会自动激活虚拟环境
./scripts/run_daily.sh
```

或者直接运行：

```bash
# 先激活虚拟环境，然后运行
source .venv/bin/activate
python3 -m src.main --use-mock-llm
```

## ✅ 验证安装

```bash
# 激活虚拟环境
source .venv/bin/activate

# 检查依赖
python -c "import aiohttp, feedparser, matplotlib; print('✅ 所有依赖已安装')"

# 测试运行
python -m src.main --use-mock-llm
```

## 💡 提示

- 虚拟环境已创建在 `.venv/` 目录
- 每次新开终端需要重新激活：`source .venv/bin/activate`
- 或者直接使用脚本，脚本会自动处理

## 🚀 下一步

1. 配置 `.env` 文件：
   ```bash
   cp env.example .env
   # 编辑 .env，设置 USE_MOCK_LLM=true
   ```

2. 测试运行：
   ```bash
   source .venv/bin/activate
   python3 -m src.main --use-mock-llm
   ```

3. 查看生成的报告：
   ```bash
   cat data/reports/dailyReport-*.md
   ```

