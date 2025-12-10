"""
新闻 RSS 抓取模块
支持多个新闻源：CoinDesk, The Block, 项目官方 RSS
"""
import asyncio
import aiohttp
import feedparser
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class NewsFetcher:
    """新闻 RSS 抓取器"""
    
    # 默认 RSS 源
    DEFAULT_FEEDS = {
        "coindesk": "https://www.coindesk.com/arc/outboundfeeds/rss/",
        "theblock": "https://www.theblock.co/rss.xml",
        "decrypt": "https://decrypt.co/feed",
    }
    
    def __init__(self, custom_feeds: Optional[Dict[str, str]] = None):
        """
        初始化新闻抓取器
        
        Args:
            custom_feeds: 自定义 RSS 源字典
        """
        self.feeds = {**self.DEFAULT_FEEDS, **(custom_feeds or {})}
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
    
    async def fetch_rss_feed(self, feed_name: str, feed_url: str) -> List[Dict]:
        """
        抓取单个 RSS feed
        
        Args:
            feed_name: Feed 名称
            feed_url: Feed URL
            
        Returns:
            新闻条目列表
        """
        session = await self._get_session()
        
        try:
            async with session.get(feed_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    content = await response.text()
                    feed = feedparser.parse(content)
                    
                    articles = []
                    for entry in feed.entries[:10]:  # 每个源最多10条
                        # 解析发布时间
                        published_time = None
                        if hasattr(entry, 'published_parsed') and entry.published_parsed:
                            published_time = datetime(*entry.published_parsed[:6])
                        
                        # 只取最近24小时的新闻
                        if published_time:
                            hours_ago = (datetime.now() - published_time.replace(tzinfo=None)).total_seconds() / 3600
                            if hours_ago > 24:
                                continue
                        
                        article = {
                            "title": entry.get("title", ""),
                            "link": entry.get("link", ""),
                            "summary": entry.get("summary", "")[:200],  # 截取前200字符
                            "published": published_time.isoformat() if published_time else datetime.now().isoformat(),
                            "source": feed_name,
                            "author": entry.get("author", "")
                        }
                        articles.append(article)
                    
                    logger.info(f"从 {feed_name} 获取 {len(articles)} 条新闻")
                    return articles
                else:
                    logger.warning(f"{feed_name} RSS 返回错误: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"获取 {feed_name} RSS 异常: {e}")
            return []
    
    async def fetch_all_feeds(self) -> List[Dict]:
        """
        抓取所有配置的 RSS feeds
        
        Returns:
            所有新闻条目列表
        """
        all_articles = []
        
        tasks = [
            self.fetch_rss_feed(name, url) 
            for name, url in self.feeds.items()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, list):
                all_articles.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"抓取 feed 异常: {result}")
        
        # 按发布时间排序
        all_articles.sort(
            key=lambda x: x.get("published", ""), 
            reverse=True
        )
        
        return all_articles
    
    async def fetch_daily_news_summary(self) -> Dict:
        """
        获取每日新闻摘要
        
        Returns:
            格式化的新闻摘要数据
        """
        articles = await self.fetch_all_feeds()
        
        summary = {
            "timestamp": datetime.now().isoformat(),
            "total_articles": len(articles),
            "articles_by_source": {},
            "articles": articles[:20]  # 最多返回20条
        }
        
        # 按来源统计
        for article in articles:
            source = article.get("source", "unknown")
            summary["articles_by_source"][source] = summary["articles_by_source"].get(source, 0) + 1
        
        return summary


# 示例使用
async def main():
    fetcher = NewsFetcher()
    try:
        summary = await fetcher.fetch_daily_news_summary()
        print(f"总共获取 {summary['total_articles']} 条新闻")
        for article in summary["articles"][:5]:
            print(f"- [{article['source']}] {article['title']}")
    finally:
        await fetcher.close()


if __name__ == "__main__":
    asyncio.run(main())

