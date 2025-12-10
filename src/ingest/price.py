"""
价格数据抓取模块
支持 CoinGecko API 获取主流代币价格数据
"""
import asyncio
import aiohttp
from datetime import datetime
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class PriceFetcher:
    """价格数据抓取器"""
    
    BASE_URL = "https://api.coingecko.com/api/v3"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化价格抓取器
        
        Args:
            api_key: CoinGecko API Key (可选，免费版无需)
        """
        self.api_key = api_key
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
    
    async def get_price(
        self, 
        coin_ids: List[str], 
        vs_currency: str = "usd"
    ) -> Dict:
        """
        获取指定代币的价格
        
        Args:
            coin_ids: 代币 ID 列表，如 ['bitcoin', 'ethereum']
            vs_currency: 计价货币，默认 'usd'
            
        Returns:
            价格数据字典
        """
        session = await self._get_session()
        ids = ",".join(coin_ids)
        url = f"{self.BASE_URL}/simple/price"
        
        params = {
            "ids": ids,
            "vs_currencies": vs_currency,
            "include_24hr_change": "true",
            "include_24hr_vol": "true",
            "include_market_cap": "true"
        }
        
        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"成功获取 {len(data)} 个代币价格")
                    return data
                else:
                    logger.error(f"获取价格失败: {response.status}")
                    return {}
        except Exception as e:
            logger.error(f"获取价格异常: {e}")
            return {}
    
    async def get_trending(self) -> Dict:
        """
        获取当前热门代币
        
        Returns:
            热门代币列表
        """
        session = await self._get_session()
        url = f"{self.BASE_URL}/search/trending"
        
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("coins", [])
                else:
                    logger.error(f"获取热门代币失败: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"获取热门代币异常: {e}")
            return []
    
    async def fetch_daily_price_summary(
        self, 
        coins: List[str] = None
    ) -> Dict:
        """
        获取每日价格摘要
        
        Args:
            coins: 代币列表，默认获取主流币
            
        Returns:
            格式化的价格摘要数据
        """
        if coins is None:
            coins = ["bitcoin", "ethereum", "solana", "binancecoin"]
        
        price_data = await self.get_price(coins)
        
        summary = {
            "timestamp": datetime.now().isoformat(),
            "prices": {}
        }
        
        for coin_id in coins:
            if coin_id in price_data:
                data = price_data[coin_id]
                summary["prices"][coin_id] = {
                    "price_usd": data.get("usd", 0),
                    "change_24h": data.get("usd_24h_change", 0),
                    "volume_24h": data.get("usd_24h_vol", 0),
                    "market_cap": data.get("usd_market_cap", 0)
                }
        
        return summary


# 示例使用
async def main():
    fetcher = PriceFetcher()
    try:
        summary = await fetcher.fetch_daily_price_summary()
        print(summary)
    finally:
        await fetcher.close()


if __name__ == "__main__":
    asyncio.run(main())

