"""
图表生成器
使用 matplotlib/plotly 生成价格、TVL、巨鲸流向等图表
"""
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

try:
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    logger.warning("matplotlib 未安装，图表功能将不可用")

try:
    import plotly.graph_objects as go
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False
    logger.warning("plotly 未安装，交互式图表功能将不可用")


class ChartGenerator:
    """图表生成器"""
    
    def __init__(self, output_dir: str = "data/charts"):
        """
        初始化图表生成器
        
        Args:
            output_dir: 图表输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_price_chart(
        self,
        price_data: Dict,
        filename: Optional[str] = None,
        format: str = "png"
    ) -> Path:
        """
        生成价格变化图表
        
        Args:
            price_data: 价格数据字典 {coin: {price, change_24h}}
            filename: 文件名，默认自动生成
            format: 图片格式 ('png', 'svg', 'jpg')
            
        Returns:
            保存的图表文件路径
        """
        if not HAS_MATPLOTLIB:
            logger.error("matplotlib 未安装，无法生成图表")
            raise ImportError("请安装 matplotlib: pip install matplotlib")
        
        if filename is None:
            date = datetime.now().strftime("%Y-%m-%d")
            filename = f"price-chart-{date}.{format}"
        
        filepath = self.output_dir / filename
        
        # 准备数据
        coins = list(price_data.keys())
        prices = [price_data[c].get("price_usd", 0) for c in coins]
        changes = [price_data[c].get("change_24h", 0) for c in coins]
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = ['green' if c > 0 else 'red' for c in changes]
        bars = ax.bar(coins, prices, color=colors, alpha=0.7)
        
        # 添加变化百分比标签
        for i, (bar, change) in enumerate(zip(bars, changes)):
            height = bar.get_height()
            label = f"{change:+.2f}%"
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   label, ha='center', va='bottom', fontsize=9)
        
        ax.set_xlabel('代币', fontsize=12)
        ax.set_ylabel('价格 (USD)', fontsize=12)
        ax.set_title(f'主流代币价格 - {datetime.now().strftime("%Y-%m-%d")}', fontsize=14)
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"价格图表已保存: {filepath}")
        return filepath
    
    def generate_whale_flow_chart(
        self,
        whale_data: Dict,
        filename: Optional[str] = None,
        format: str = "png"
    ) -> Path:
        """
        生成巨鲸流向图表
        
        Args:
            whale_data: 巨鲸数据字典
            filename: 文件名
            format: 图片格式
            
        Returns:
            保存的图表文件路径
        """
        if not HAS_MATPLOTLIB:
            logger.error("matplotlib 未安装，无法生成图表")
            raise ImportError("请安装 matplotlib: pip install matplotlib")
        
        if filename is None:
            date = datetime.now().strftime("%Y-%m-%d")
            filename = f"whale-flow-{date}.{format}"
        
        filepath = self.output_dir / filename
        
        # 准备数据
        buy_count = whale_data.get("buy_count", 0)
        sell_count = whale_data.get("sell_count", 0)
        buy_volume = sum(
            tx.get("value_usd", 0) 
            for tx in whale_data.get("transactions", [])
            if tx.get("direction") == "buy"
        )
        sell_volume = sum(
            tx.get("value_usd", 0)
            for tx in whale_data.get("transactions", [])
            if tx.get("direction") == "sell"
        )
        
        # 创建饼图
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # 交易数量分布
        ax1.pie([buy_count, sell_count], 
                labels=['买入', '卖出'],
                autopct='%1.1f%%',
                colors=['green', 'red'],
                startangle=90)
        ax1.set_title('巨鲸交易数量分布')
        
        # 交易金额分布
        ax2.pie([buy_volume, sell_volume],
                labels=[f'买入\n${buy_volume/1e6:.1f}M', f'卖出\n${sell_volume/1e6:.1f}M'],
                autopct='%1.1f%%',
                colors=['lightgreen', 'lightcoral'],
                startangle=90)
        ax2.set_title('巨鲸交易金额分布')
        
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"巨鲸流向图表已保存: {filepath}")
        return filepath
    
    def generate_tvl_chart(
        self,
        tvl_data: Dict,
        filename: Optional[str] = None,
        format: str = "png"
    ) -> Path:
        """
        生成 TVL 变化图表
        
        Args:
            tvl_data: TVL 数据字典 {chain: {tvl, change_24h}}
            filename: 文件名
            format: 图片格式
            
        Returns:
            保存的图表文件路径
        """
        if not HAS_MATPLOTLIB:
            logger.error("matplotlib 未安装，无法生成图表")
            raise ImportError("请安装 matplotlib: pip install matplotlib")
        
        if filename is None:
            date = datetime.now().strftime("%Y-%m-%d")
            filename = f"tvl-chart-{date}.{format}"
        
        filepath = self.output_dir / filename
        
        # 准备数据
        chains = list(tvl_data.keys())
        tvls = [tvl_data[c].get("tvl", 0) for c in chains]
        changes = [tvl_data[c].get("change_24h", 0) for c in chains]
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = ['green' if c > 0 else 'red' for c in changes]
        bars = ax.bar(chains, tvls, color=colors, alpha=0.7)
        
        # 添加变化百分比标签
        for i, (bar, change) in enumerate(zip(bars, changes)):
            height = bar.get_height()
            label = f"{change:+.2f}%"
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   label, ha='center', va='bottom', fontsize=9)
        
        ax.set_xlabel('链', fontsize=12)
        ax.set_ylabel('TVL (USD)', fontsize=12)
        ax.set_title(f'各链 TVL 变化 - {datetime.now().strftime("%Y-%m-%d")}', fontsize=14)
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"TVL 图表已保存: {filepath}")
        return filepath


# 示例使用
if __name__ == "__main__":
    generator = ChartGenerator()
    
    # 测试价格图表
    mock_price_data = {
        "bitcoin": {"price_usd": 45000, "change_24h": -0.5},
        "ethereum": {"price_usd": 2800, "change_24h": 2.3},
        "solana": {"price_usd": 100, "change_24h": 1.5}
    }
    
    try:
        chart_path = generator.generate_price_chart(mock_price_data)
        print(f"图表已生成: {chart_path}")
    except ImportError as e:
        print(f"无法生成图表: {e}")

