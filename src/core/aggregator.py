"""
数据聚合器
整合所有抓取的数据，统一格式后传递给 LLM
"""
import json
from datetime import datetime
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class DataAggregator:
    """数据聚合器"""
    
    def __init__(self):
        """初始化聚合器"""
        self.price_data: Optional[Dict] = None
        self.whale_data: Optional[Dict] = None
        self.news_data: Optional[Dict] = None
        self.tvl_data: Optional[Dict] = None
    
    def add_price_data(self, data: Dict):
        """添加价格数据"""
        self.price_data = data
        logger.info("已添加价格数据")
    
    def add_whale_data(self, data: Dict):
        """添加巨鲸数据"""
        self.whale_data = data
        logger.info("已添加巨鲸数据")
    
    def add_news_data(self, data: Dict):
        """添加新闻数据"""
        self.news_data = data
        logger.info("已添加新闻数据")
    
    def add_tvl_data(self, data: Dict):
        """添加 TVL 数据"""
        self.tvl_data = data
        logger.info("已添加 TVL 数据")
    
    def aggregate(self) -> Dict:
        """
        聚合所有数据
        
        Returns:
            统一的聚合数据字典
        """
        aggregated = {
            "report_date": datetime.now().strftime("%Y-%m-%d"),
            "generated_at": datetime.now().isoformat(),
            "data_sources": {
                "prices": self.price_data is not None,
                "whales": self.whale_data is not None,
                "news": self.news_data is not None,
                "tvl": self.tvl_data is not None
            },
            "market_summary": self._format_market_summary(),
            "whale_summary": self._format_whale_summary(),
            "news_summary": self._format_news_summary(),
            "tvl_summary": self._format_tvl_summary(),
        }
        
        logger.info(f"数据聚合完成，日期: {aggregated['report_date']}")
        return aggregated
    
    def _format_market_summary(self) -> Dict:
        """格式化市场摘要"""
        if not self.price_data:
            return {"status": "no_data"}
        
        prices = self.price_data.get("prices", {})
        summary = {
            "coins": []
        }
        
        for coin_id, price_info in prices.items():
            summary["coins"].append({
                "symbol": coin_id.upper(),
                "price": price_info.get("price_usd", 0),
                "change_24h": price_info.get("change_24h", 0),
                "volume_24h": price_info.get("volume_24h", 0)
            })
        
        return summary
    
    def _format_whale_summary(self) -> Dict:
        """格式化巨鲸摘要"""
        if not self.whale_data:
            return {"status": "no_data"}
        
        return {
            "total_transactions": self.whale_data.get("total_transactions", 0),
            "buy_count": self.whale_data.get("buy_count", 0),
            "sell_count": self.whale_data.get("sell_count", 0),
            "total_volume_usd": self.whale_data.get("total_volume_usd", 0),
            "top_transactions": self.whale_data.get("transactions", [])[:10]
        }
    
    def _format_news_summary(self) -> Dict:
        """格式化新闻摘要"""
        if not self.news_data:
            return {"status": "no_data"}
        
        articles = self.news_data.get("articles", [])
        return {
            "total_articles": len(articles),
            "top_articles": articles[:10]
        }
    
    def _format_tvl_summary(self) -> Dict:
        """格式化 TVL 摘要"""
        if not self.tvl_data:
            return {"status": "no_data"}
        
        # 返回格式化的 TVL 数据
        chains = self.tvl_data.get("chains", {})
        return {
            "chains": {
                chain: {
                    "tvl": data.get("tvl", 0),
                    "change_24h": data.get("change_24h", 0)
                }
                for chain, data in chains.items()
            }
        }
    
    def to_json(self) -> str:
        """转换为 JSON 字符串"""
        aggregated = self.aggregate()
        return json.dumps(aggregated, ensure_ascii=False, indent=2)
    
    def to_prompt_context(self) -> str:
        """
        转换为 LLM Prompt 上下文格式
        
        Returns:
            格式化的字符串，用于传递给 LLM
        """
        aggregated = self.aggregate()
        
        context_parts = [
            f"# 链上日报数据 - {aggregated['report_date']}\n",
            f"生成时间: {aggregated['generated_at']}\n",
            "\n## 一、市场行情\n"
        ]
        
        # 市场行情
        market = aggregated.get("market_summary", {})
        if market.get("status") != "no_data":
            for coin in market.get("coins", []):
                symbol = coin["symbol"]
                price = coin["price"]
                change = coin["change_24h"]
                direction = "↑" if change > 0 else "↓"
                context_parts.append(
                    f"- {symbol}: ${price:,.2f} ({direction}{abs(change):.2f}%)"
                )
        else:
            context_parts.append("- 暂无价格数据")
        
        # 巨鲸动向
        context_parts.append("\n## 二、巨鲸动向\n")
        whale = aggregated.get("whale_summary", {})
        if whale.get("status") != "no_data":
            context_parts.append(f"- 总交易数: {whale.get('total_transactions', 0)}")
            context_parts.append(f"- 买入: {whale.get('buy_count', 0)} 笔")
            context_parts.append(f"- 卖出: {whale.get('sell_count', 0)} 笔")
            context_parts.append(f"- 总交易额: ${whale.get('total_volume_usd', 0):,.0f}")
            context_parts.append("\n主要交易:")
            for tx in whale.get("top_transactions", [])[:5]:
                context_parts.append(f"  - {tx.get('description', 'N/A')}: {tx.get('value_usd', 0):,.0f} USD")
        else:
            context_parts.append("- 暂无巨鲸数据")
        
        # TVL 摘要
        context_parts.append("\n## 三、TVL 变化\n")
        tvl = aggregated.get("tvl_summary", {})
        if tvl.get("status") != "no_data":
            chains = tvl.get("chains", {})
            for chain, chain_data in chains.items():
                tvl_value = chain_data.get("tvl", 0)
                change = chain_data.get("change_24h", 0)
                direction = "↑" if change > 0 else "↓"
                context_parts.append(
                    f"- {chain}: ${tvl_value/1e9:.2f}B ({direction}{abs(change):.2f}%)"
                )
        else:
            context_parts.append("- 暂无 TVL 数据")
        
        # 新闻摘要
        context_parts.append("\n## 四、今日要闻\n")
        news = aggregated.get("news_summary", {})
        if news.get("status") != "no_data":
            for article in news.get("top_articles", [])[:5]:
                context_parts.append(
                    f"- [{article.get('source', 'Unknown')}] {article.get('title', 'N/A')}"
                )
        else:
            context_parts.append("- 暂无新闻数据")
        
        return "\n".join(context_parts)


# 示例使用
if __name__ == "__main__":
    aggregator = DataAggregator()
    
    # 模拟数据
    aggregator.add_price_data({
        "prices": {
            "bitcoin": {"price_usd": 45000, "change_24h": -0.5},
            "ethereum": {"price_usd": 2800, "change_24h": 2.3}
        }
    })
    
    print(aggregator.to_prompt_context())

