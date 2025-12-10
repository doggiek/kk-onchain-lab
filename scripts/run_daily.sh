#!/bin/bash

# 每日日报生成脚本
# 使用方法: ./scripts/run_daily.sh

set -e  # 遇到错误立即退出

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# 进入项目根目录
cd "$PROJECT_ROOT"

# 激活虚拟环境（如果存在）
if [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "✅ 已激活虚拟环境"
fi

# 设置 Python 路径
export PYTHONPATH="${PROJECT_ROOT}:${PYTHONPATH}"

# 创建必要的目录
mkdir -p data/reports
mkdir -p data/charts
mkdir -p logs

# 日志文件
LOG_FILE="logs/daily_$(date +%Y%m%d_%H%M%S).log"

echo "=========================================="
echo "DailyChain.AI 日报生成开始"
echo "时间: $(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

# 运行 Python 主程序
# 注意：如果 .env 中设置了 USE_MOCK_LLM=true，程序会自动使用 Mock LLM
python3 -m src.main \
    --output-dir data/reports \
    --chart-dir data/charts \
    2>&1 | tee "$LOG_FILE"

EXIT_CODE=${PIPESTATUS[0]}

if [ $EXIT_CODE -eq 0 ]; then
    echo "=========================================="
    echo "✅ 日报生成成功！"
    echo "日志文件: $LOG_FILE"
    echo "=========================================="
else
    echo "=========================================="
    echo "❌ 日报生成失败，退出码: $EXIT_CODE"
    echo "请查看日志: $LOG_FILE"
    echo "=========================================="
    exit $EXIT_CODE
fi

