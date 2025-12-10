"""
配置文件管理
支持从环境变量和 .env 文件读取配置
"""
import os
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # 如果没有 python-dotenv，跳过


class Config:
    """配置类"""
    
    # 项目路径
    PROJECT_ROOT = Path(__file__).parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    LOGS_DIR = PROJECT_ROOT / "logs"
    
    # 数据源配置
    COINGECKO_API_KEY: Optional[str] = os.getenv("COINGECKO_API_KEY")
    ETHERSCAN_API_KEY: Optional[str] = os.getenv("ETHERSCAN_API_KEY")
    ARKHAM_API_KEY: Optional[str] = os.getenv("ARKHAM_API_KEY")
    WHALE_ALERT_API_KEY: Optional[str] = os.getenv("WHALE_ALERT_API_KEY")
    
    # LLM 配置
    PARALLAX_MODEL: str = os.getenv("PARALLAX_MODEL", "deepseek-r1:7b")
    PARALLAX_URL: Optional[str] = os.getenv("PARALLAX_URL", "http://localhost:11434")
    PARALLAX_PATH: Optional[str] = os.getenv("PARALLAX_PATH", "parallax")
    USE_MOCK_LLM: bool = os.getenv("USE_MOCK_LLM", "false").lower() == "true"
    
    # 发布配置
    TELEGRAM_BOT_TOKEN: Optional[str] = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID: Optional[str] = os.getenv("TELEGRAM_CHAT_ID")
    
    X_API_KEY: Optional[str] = os.getenv("X_API_KEY")
    X_API_SECRET: Optional[str] = os.getenv("X_API_SECRET")
    X_ACCESS_TOKEN: Optional[str] = os.getenv("X_ACCESS_TOKEN")
    X_ACCESS_TOKEN_SECRET: Optional[str] = os.getenv("X_ACCESS_TOKEN_SECRET")
    X_BEARER_TOKEN: Optional[str] = os.getenv("X_BEARER_TOKEN")
    
    # 输出配置
    OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "data/reports")
    CHART_DIR: str = os.getenv("CHART_DIR", "data/charts")
    
    # 调度配置
    CRON_HOUR: int = int(os.getenv("CRON_HOUR", "9"))  # 默认每天 9 点
    CRON_MINUTE: int = int(os.getenv("CRON_MINUTE", "0"))
    
    @classmethod
    def create_directories(cls):
        """创建必要的目录"""
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.LOGS_DIR.mkdir(exist_ok=True)
        (cls.DATA_DIR / "reports").mkdir(exist_ok=True)
        (cls.DATA_DIR / "charts").mkdir(exist_ok=True)
        (cls.DATA_DIR / "snapshots").mkdir(exist_ok=True)


# 初始化时创建目录
Config.create_directories()

