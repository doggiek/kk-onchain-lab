"""
DailyChain.AI 主程序
整合所有模块，生成每日链上日报
"""
import asyncio
import argparse
import logging
from datetime import datetime
from pathlib import Path
import sys

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/main_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# 导入模块
from src.ingest import PriceFetcher, WhaleFetcher, NewsFetcher
from src.ingest.tvl import TVLFetcher
from src.core import DataAggregator, PromptTemplate, MockLLMClient, ParallaxLLMClient
from src.renderer import MarkdownRenderer, ChartGenerator
from src.publish import TelegramPublisher, XPoster


class DailyReportGenerator:
    """日报生成器"""
    
    def __init__(
        self,
        output_dir: str = "data/reports",
        chart_dir: str = "data/charts",
        use_mock_llm: bool = False,
        parallax_model: str = "deepseek-r1:7b"
    ):
        """
        初始化日报生成器
        
        Args:
            output_dir: 报告输出目录
            chart_dir: 图表输出目录
            use_mock_llm: 是否使用 Mock LLM（用于测试）
            parallax_model: Parallax 模型名称
        """
        self.output_dir = Path(output_dir)
        self.chart_dir = Path(chart_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.chart_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化各个组件
        self.price_fetcher = PriceFetcher()
        self.whale_fetcher = WhaleFetcher()
        self.news_fetcher = NewsFetcher()
        self.tvl_fetcher = TVLFetcher()
        self.aggregator = DataAggregator()
        self.md_renderer = MarkdownRenderer(str(self.output_dir))
        self.chart_generator = ChartGenerator(str(self.chart_dir))
        
        # LLM 客户端
        if use_mock_llm:
            logger.info("使用 Mock LLM 客户端（测试模式）")
            self.llm_client = MockLLMClient()
        else:
            logger.info(f"使用 Parallax LLM: {parallax_model}")
            self.llm_client = ParallaxLLMClient(model_name=parallax_model)
    
    async def fetch_all_data(self):
        """抓取所有数据"""
        logger.info("开始抓取数据...")
        
        # 并发抓取所有数据
        price_task = self.price_fetcher.fetch_daily_price_summary()
        whale_task = self.whale_fetcher.fetch_daily_whale_summary()
        news_task = self.news_fetcher.fetch_daily_news_summary()
        tvl_task = self.tvl_fetcher.fetch_daily_tvl_summary()
        
        price_data, whale_data, news_data, tvl_data = await asyncio.gather(
            price_task,
            whale_task,
            news_task,
            tvl_task,
            return_exceptions=True
        )
        
        # 处理异常
        if isinstance(price_data, Exception):
            logger.error(f"价格数据抓取失败: {price_data}")
            price_data = {}
        if isinstance(whale_data, Exception):
            logger.error(f"巨鲸数据抓取失败: {whale_data}")
            whale_data = {}
        if isinstance(news_data, Exception):
            logger.error(f"新闻数据抓取失败: {news_data}")
            news_data = {}
        if isinstance(tvl_data, Exception):
            logger.error(f"TVL 数据抓取失败: {tvl_data}")
            tvl_data = {}
        
        # 添加到聚合器
        self.aggregator.add_price_data(price_data)
        self.aggregator.add_whale_data(whale_data)
        self.aggregator.add_news_data(news_data)
        self.aggregator.add_tvl_data(tvl_data)
        
        logger.info("数据抓取完成")
    
    async def generate_report(self) -> str:
        """生成日报"""
        logger.info("开始生成日报...")
        
        # 聚合数据
        aggregated = self.aggregator.aggregate()
        context = self.aggregator.to_prompt_context()
        
        # 生成 Prompt
        messages = PromptTemplate.get_full_messages(context)
        
        # 调用 LLM 生成报告
        report_content = await self.llm_client.generate_report(messages)
        
        logger.info("日报生成完成")
        return report_content
    
    def generate_charts(self) -> list:
        """生成图表"""
        logger.info("开始生成图表...")
        
        chart_paths = []
        
        try:
            # 价格图表
            price_data = self.aggregator.price_data
            if price_data:
                price_chart = self.chart_generator.generate_price_chart(
                    price_data.get("prices", {})
                )
                chart_paths.append(price_chart)
            
            # 巨鲸流向图表
            whale_data = self.aggregator.whale_data
            if whale_data:
                whale_chart = self.chart_generator.generate_whale_flow_chart(whale_data)
                chart_paths.append(whale_chart)
        except Exception as e:
            logger.warning(f"图表生成失败: {e}，继续执行...")
        
        logger.info(f"图表生成完成，共 {len(chart_paths)} 张")
        return chart_paths
    
    async def save_report(self, content: str) -> Path:
        """保存报告"""
        date = datetime.now().strftime("%Y-%m-%d")
        filepath = self.md_renderer.render_report(content, date=date)
        return filepath
    
    async def cleanup(self):
        """清理资源"""
        await self.price_fetcher.close()
        await self.whale_fetcher.close()
        await self.news_fetcher.close()
        await self.tvl_fetcher.close()
    
    async def run(self) -> tuple:
        """
        运行完整的日报生成流程
        
        Returns:
            (报告文件路径, 图表路径列表)
        """
        try:
            # 1. 抓取数据
            await self.fetch_all_data()
            
            # 2. 生成报告
            report_content = await self.generate_report()
            
            # 3. 生成图表
            chart_paths = self.generate_charts()
            
            # 4. 保存报告
            report_path = await self.save_report(report_content)
            
            logger.info(f"✅ 日报生成成功！")
            logger.info(f"报告文件: {report_path}")
            logger.info(f"图表文件: {len(chart_paths)} 张")
            
            return report_path, chart_paths
            
        finally:
            await self.cleanup()


async def main():
    """主函数"""
    # 先加载配置（以便从 .env 读取）
    from src.config import Config
    import sys
    
    parser = argparse.ArgumentParser(description="DailyChain.AI 日报生成器")
    parser.add_argument(
        "--output-dir",
        default=Config.OUTPUT_DIR,
        help="报告输出目录"
    )
    parser.add_argument(
        "--chart-dir",
        default=Config.CHART_DIR,
        help="图表输出目录"
    )
    parser.add_argument(
        "--use-mock-llm",
        action="store_true",
        help="使用 Mock LLM（测试模式）"
    )
    parser.add_argument(
        "--parallax-model",
        default=Config.PARALLAX_MODEL,
        help="Parallax 模型名称"
    )
    parser.add_argument(
        "--parallax-url",
        default=Config.PARALLAX_URL,
        help="Parallax API URL（如果通过 HTTP 调用）"
    )
    
    args = parser.parse_args()
    
    # 如果命令行没有显式传递 --use-mock-llm，则使用 .env 中的配置
    # action="store_true" 意味着如果没有传递，args.use_mock_llm 为 False
    # 所以我们检查是否在命令行中传递了这个参数
    use_mock_llm = args.use_mock_llm if '--use-mock-llm' in sys.argv else Config.USE_MOCK_LLM
    
    # 创建生成器
    generator = DailyReportGenerator(
        output_dir=args.output_dir,
        chart_dir=args.chart_dir,
        use_mock_llm=use_mock_llm,
        parallax_model=args.parallax_model
    )
    
    if args.parallax_url and not use_mock_llm:
        generator.llm_client.base_url = args.parallax_url
        generator.llm_client.use_http = True
    
    # 运行
    report_path, chart_paths = await generator.run()
    
    print(f"\n{'='*50}")
    print(f"✅ 日报生成完成！")
    print(f"📄 报告: {report_path}")
    print(f"📊 图表: {len(chart_paths)} 张")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    asyncio.run(main())

