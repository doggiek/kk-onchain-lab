"""
TVL 数据抓取模块
支持 DefiLlama API 获取各链 TVL 数据
"""
import asyncio
import aiohttp
from datetime import datetime
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class TVLFetcher:
    """TVL 数据抓取器"""
    
    BASE_URL = "https://api.llama.fi"
    
    def __init__(self):
        """初始化 TVL 抓取器"""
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
    
    async def get_chain_tvl(self, chain: str) -> Dict:
        """
        获取指定链的 TVL
        
        Args:
            chain: 链名称，如 'Ethereum', 'Solana', 'BSC'
            
        Returns:
            TVL 数据字典
        """
        session = await self._get_session()
        url = f"{self.BASE_URL}/v2/historicalChainTvl/{chain}"
        
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    # 返回最近的数据点
                    if data and len(data) > 0:
                        latest = data[-1]
                        return {
                            "chain": chain,
                            "tvl": latest.get("totalLiquidityUSD", 0),
                            "date": latest.get("date", ""),
                            "timestamp": latest.get("timestamp", 0)
                        }
                    return {}
                else:
                    logger.warning(f"获取 {chain} TVL 失败: {response.status}")
                    return {}
        except Exception as e:
            logger.error(f"获取 {chain} TVL 异常: {e}")
            return {}
    
    async def get_all_chains_tvl(self, chains: List[str] = None) -> Dict:
        """
        获取所有链的 TVL
        
        Args:
            chains: 链列表，默认获取主流链
            
        Returns:
            所有链的 TVL 数据
        """
        if chains is None:
            chains = ["Ethereum", "Solana", "BSC", "Polygon", "Arbitrum", "Optimism"]
        
        # 并发获取所有链的数据
        tasks = [self.get_chain_tvl(chain) for chain in chains]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        tvl_data = {}
        for i, result in enumerate(results):
            chain = chains[i]
            if isinstance(result, dict) and result:
                tvl_data[chain] = result
            elif isinstance(result, Exception):
                logger.error(f"获取 {chain} TVL 失败: {result}")
        
        return tvl_data
    
    async def fetch_daily_tvl_summary(self) -> Dict:
        """
        获取每日 TVL 摘要
        
        Returns:
            格式化的 TVL 摘要数据
        """
        chains = ["Ethereum", "Solana", "BSC", "Polygon", "Arbitrum", "Optimism"]
        tvl_data = await self.get_all_chains_tvl(chains)
        
        summary = {
            "timestamp": datetime.now().isoformat(),
            "chains": {}
        }
        
        # 计算变化（需要对比历史数据，这里简化处理）
        for chain, data in tvl_data.items():
            summary["chains"][chain] = {
                "tvl": data.get("tvl", 0),
                "change_24h": 0,  # TODO: 需要对比历史数据计算
                "timestamp": data.get("timestamp", 0)
            }
        
        return summary


# 示例使用
async def main():
    fetcher = TVLFetcher()
    try:
        summary = await fetcher.fetch_daily_tvl_summary()
        print(summary)
    finally:
        await fetcher.close()


if __name__ == "__main__":
    asyncio.run(main())

