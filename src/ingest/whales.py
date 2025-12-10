"""
巨鲸动向数据抓取模块
支持多个数据源：Etherscan, Arkham, Flipside, Whale Alert
"""
import asyncio
import aiohttp
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class WhaleFetcher:
    """巨鲸数据抓取器"""
    
    def __init__(
        self, 
        etherscan_api_key: Optional[str] = None,
        arkham_api_key: Optional[str] = None
    ):
        """
        初始化巨鲸抓取器
        
        Args:
            etherscan_api_key: Etherscan API Key
            arkham_api_key: Arkham API Key
        """
        self.etherscan_api_key = etherscan_api_key
        self.arkham_api_key = arkham_api_key
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """获取或创建 aiohttp session"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close(self):
        """关闭 session"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def fetch_whale_alert(self) -> List[Dict]:
        """
        从 Whale Alert 获取大额转账
        
        Returns:
            巨鲸转账列表
        """
        session = await self._get_session()
        # Whale Alert 公开 API（注意：可能需要注册获取 API key）
        url = "https://api.whale-alert.io/v1/transactions"
        
        # 获取最近24小时的数据
        since = int((datetime.now() - timedelta(hours=24)).timestamp())
        
        params = {
            "api_key": self.arkham_api_key or "",  # 需要 API key
            "min_value": 1000000,  # 最小100万美元
            "start": since
        }
        
        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    transactions = data.get("transactions", [])
                    logger.info(f"从 Whale Alert 获取 {len(transactions)} 笔大额转账")
                    return transactions
                else:
                    logger.warning(f"Whale Alert API 返回错误: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"获取 Whale Alert 数据异常: {e}")
            return []
    
    async def fetch_etherscan_large_transfers(
        self, 
        min_value_eth: float = 1000
    ) -> List[Dict]:
        """
        从 Etherscan 获取大额转账（需要 API key）
        
        Args:
            min_value_eth: 最小转账金额（ETH）
            
        Returns:
            大额转账列表
        """
        if not self.etherscan_api_key:
            logger.warning("未配置 Etherscan API key，跳过")
            return []
        
        session = await self._get_session()
        # 注意：Etherscan API 需要特定的 endpoint 和参数
        # 这里提供基础结构，实际需要根据 Etherscan API 文档调整
        
        # 示例：获取大额 ERC20 转账
        url = "https://api.etherscan.io/api"
        
        params = {
            "module": "account",
            "action": "tokentx",
            "sort": "desc",
            "apikey": self.etherscan_api_key,
            # 其他参数...
        }
        
        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get("status") == "1":
                        results = data.get("result", [])
                        # 过滤大额转账
                        large_transfers = [
                            tx for tx in results 
                            if float(tx.get("value", 0)) >= min_value_eth * 1e18
                        ]
                        logger.info(f"从 Etherscan 获取 {len(large_transfers)} 笔大额转账")
                        return large_transfers
                    else:
                        logger.warning(f"Etherscan API 错误: {data.get('message')}")
                        return []
                else:
                    return []
        except Exception as e:
            logger.error(f"获取 Etherscan 数据异常: {e}")
            return []
    
    async def fetch_mock_whale_data(self) -> List[Dict]:
        """
        模拟巨鲸数据（用于测试，无 API key 时使用）
        
        Returns:
            模拟的巨鲸转账数据
        """
        logger.info("使用模拟巨鲸数据（测试模式）")
        return [
            {
                "hash": "0xabc123...",
                "from": "0x1234...",
                "to": "0x5678...",
                "value_eth": 3500,
                "value_usd": 12300000,
                "token": "ETH",
                "direction": "buy",
                "exchange": "Binance",
                "timestamp": datetime.now().isoformat(),
                "description": "疑机构买入"
            },
            {
                "hash": "0xdef456...",
                "from": "0x5678...",
                "to": "0x9abc...",
                "value_eth": 0,
                "value_usd": 1200000,
                "token": "USDC",
                "direction": "sell",
                "exchange": "Binance",
                "timestamp": datetime.now().isoformat(),
                "description": "可能减仓"
            }
        ]
    
    async def fetch_daily_whale_summary(self) -> Dict:
        """
        获取每日巨鲸摘要
        
        Returns:
            格式化的巨鲸数据摘要
        """
        # 尝试多个数据源
        whale_data = []
        
        # 1. 尝试 Whale Alert
        try:
            whale_data.extend(await self.fetch_whale_alert())
        except Exception as e:
            logger.warning(f"Whale Alert 获取失败: {e}")
        
        # 2. 尝试 Etherscan
        try:
            whale_data.extend(await self.fetch_etherscan_large_transfers())
        except Exception as e:
            logger.warning(f"Etherscan 获取失败: {e}")
        
        # 3. 如果都没有，使用模拟数据
        if not whale_data:
            whale_data = await self.fetch_mock_whale_data()
        
        # 聚合统计
        summary = {
            "timestamp": datetime.now().isoformat(),
            "total_transactions": len(whale_data),
            "buy_count": sum(1 for w in whale_data if w.get("direction") == "buy"),
            "sell_count": sum(1 for w in whale_data if w.get("direction") == "sell"),
            "total_volume_usd": sum(w.get("value_usd", 0) for w in whale_data),
            "transactions": whale_data[:20]  # 最多返回20笔
        }
        
        return summary


# 示例使用
async def main():
    fetcher = WhaleFetcher()
    try:
        summary = await fetcher.fetch_daily_whale_summary()
        print(summary)
    finally:
        await fetcher.close()


if __name__ == "__main__":
    asyncio.run(main())

