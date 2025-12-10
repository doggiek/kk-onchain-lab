#!/bin/bash
# 快速修复：创建 python 别名（可选）

echo "正在设置 Python 别名..."

# 检查 shell 配置文件
if [ -f ~/.zshrc ]; then
    SHELL_FILE=~/.zshrc
elif [ -f ~/.bash_profile ]; then
    SHELL_FILE=~/.bash_profile
elif [ -f ~/.bashrc ]; then
    SHELL_FILE=~/.bashrc
else
    SHELL_FILE=~/.zshrc
fi

# 添加别名
if ! grep -q "alias python=python3" "$SHELL_FILE"; then
    echo "" >> "$SHELL_FILE"
    echo "# Python 别名" >> "$SHELL_FILE"
    echo "alias python=python3" >> "$SHELL_FILE"
    echo "alias pip=pip3" >> "$SHELL_FILE"
    echo "✅ 别名已添加到 $SHELL_FILE"
else
    echo "ℹ️  别名已存在"
fi

echo ""
echo "请运行以下命令使配置生效："
echo "source $SHELL_FILE"
