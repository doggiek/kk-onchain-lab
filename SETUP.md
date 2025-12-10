# 环境设置指南

## ✅ Python 环境检查

### 检查 Python 版本

```bash
python3 --version
```

应该显示 Python 3.11 或更高版本（你当前是 Python 3.13.0 ✅）

### 如果提示找不到 python3

**macOS / Linux:**
```bash
# 使用 Homebrew 安装
brew install python3
```

**或者创建别名（推荐）:**
```bash
# 添加到 ~/.zshrc 或 ~/.bashrc
echo 'alias python=python3' >> ~/.zshrc
source ~/.zshrc
```

## 📦 安装依赖

### 方法一：使用安装脚本（推荐）

```bash
# 运行安装脚本（会自动创建/激活虚拟环境并安装依赖）
./install.sh
```

### 方法二：手动安装

```bash
# 1. 创建虚拟环境
python3 -m venv .venv

# 2. 激活虚拟环境
source .venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt
```

**注意**：Python 3.11+ 需要虚拟环境，不能直接在系统 Python 中安装包。

## 🔧 配置环境变量

```bash
# 复制配置示例
cp env.example .env

# 编辑配置文件
# 使用你喜欢的编辑器，例如：
# nano .env
# 或
# code .env
```

## ✅ 验证安装

```bash
# 测试 Python 环境
python3 --version

# 测试依赖是否安装
python3 -c "import aiohttp; print('依赖安装成功！')"

# 测试 Mock LLM 模式
python3 -m src.main --use-mock-llm
```

## 💡 常见问题

### Q: 命令提示 "python: command not found"
**A:** 在 macOS/Linux 上，请使用 `python3` 而不是 `python`

### Q: 如何创建 python 别名？
```bash
# 添加到 ~/.zshrc
echo 'alias python=python3' >> ~/.zshrc
echo 'alias pip=pip3' >> ~/.zshrc
source ~/.zshrc
```

### Q: 如何创建虚拟环境？
```bash
# 创建虚拟环境（推荐）
python3 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

## 🚀 快速开始

配置完成后，运行：

```bash
# 使用 Mock LLM 测试
python3 -m src.main --use-mock-llm

# 查看生成的报告
cat data/reports/dailyReport-*.md
```

