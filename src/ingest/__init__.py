"""数据抓取模块"""
from .price import PriceFetcher
from .whales import WhaleFetcher
from .news_rss import NewsFetcher
from .tvl import TVLFetcher

__all__ = ["PriceFetcher", "WhaleFetcher", "NewsFetcher", "TVLFetcher"]

