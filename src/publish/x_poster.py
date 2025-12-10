"""
X (Twitter) 发布模块
支持通过 X API 发布日报（或生成可复制的文本）
"""
import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import tweepy
    HAS_TWEEPY = True
except ImportError:
    HAS_TWEEPY = False
    logger.warning("tweepy 未安装，X API 发布功能将不可用")


class XPoster:
    """X (Twitter) 发布器"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        access_token: Optional[str] = None,
        access_token_secret: Optional[str] = None,
        bearer_token: Optional[str] = None
    ):
        """
        初始化 X 发布器
        
        Args:
            api_key: X API Key
            api_secret: X API Secret
            access_token: Access Token
            access_token_secret: Access Token Secret
            bearer_token: Bearer Token (可选)
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.access_token = access_token
        self.access_token_secret = access_token_secret
        self.bearer_token = bearer_token
        
        self.client = None
        if all([api_key, api_secret, access_token, access_token_secret]):
            self._init_client()
    
    def _init_client(self):
        """初始化 Tweepy 客户端"""
        if not HAS_TWEEPY:
            logger.warning("tweepy 未安装，无法初始化 X 客户端")
            return
        
        try:
            auth = tweepy.OAuthHandler(self.api_key, self.api_secret)
            auth.set_access_token(self.access_token, self.access_token_secret)
            
            self.client = tweepy.API(auth, wait_on_rate_limit=True)
            logger.info("X 客户端初始化成功")
        except Exception as e:
            logger.error(f"X 客户端初始化失败: {e}")
            self.client = None
    
    def post_tweet(self, text: str) -> bool:
        """
        发布推文
        
        Args:
            text: 推文内容（限制 280 字符）
            
        Returns:
            是否成功
        """
        if not self.client:
            logger.error("X 客户端未初始化，无法发布推文")
            return False
        
        # X 限制 280 字符
        if len(text) > 280:
            text = text[:277] + "..."
            logger.warning("推文内容过长，已截断")
        
        try:
            self.client.update_status(text)
            logger.info("推文发布成功")
            return True
        except Exception as e:
            logger.error(f"发布推文失败: {e}")
            return False
    
    def post_thread(self, texts: list) -> bool:
        """
        发布推文线程
        
        Args:
            texts: 推文列表（每条最多 280 字符）
            
        Returns:
            是否成功
        """
        if not self.client:
            logger.error("X 客户端未初始化，无法发布线程")
            return False
        
        try:
            prev_tweet = None
            for i, text in enumerate(texts):
                if len(text) > 280:
                    text = text[:277] + "..."
                
                if i == 0:
                    prev_tweet = self.client.update_status(text)
                else:
                    prev_tweet = self.client.update_status(
                        text,
                        in_reply_to_status_id=prev_tweet.id,
                        auto_populate_reply_metadata=True
                    )
            
            logger.info(f"推文线程发布成功，共 {len(texts)} 条")
            return True
        except Exception as e:
            logger.error(f"发布推文线程失败: {e}")
            return False
    
    def format_report_for_x(self, report_content: str, max_length: int = 280) -> str:
        """
        格式化报告内容用于 X 发布
        
        Args:
            report_content: 原始报告内容
            max_length: 最大长度
            
        Returns:
            格式化后的文本
        """
        # 提取关键信息
        lines = report_content.split("\n")
        
        # 提取 TL;DR
        summary_lines = []
        in_tldr = False
        
        for line in lines:
            if "今日要点" in line or "TL;DR" in line:
                in_tldr = True
                continue
            if in_tldr:
                if line.startswith("##") or line.startswith("#"):
                    break
                if line.strip() and line.startswith("-"):
                    summary_lines.append(line.strip())
        
        formatted = "🔥 今日链上日报\n\n"
        formatted += "\n".join(summary_lines[:3])  # 只取前3条
        
        if len(formatted) > max_length:
            formatted = formatted[:max_length-3] + "..."
        
        return formatted
    
    def save_for_manual_post(self, content: str, filepath: str = "data/x_post.txt"):
        """
        保存内容到文件，供手动复制发布
        
        Args:
            content: 内容
            filepath: 保存路径
        """
        from pathlib import Path
        
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        formatted = self.format_report_for_x(content)
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(formatted)
            f.write("\n\n---\n")
            f.write("可以复制以上内容到 X (Twitter) 发布")
        
        logger.info(f"X 发布内容已保存到: {path}")
        return path


# 示例使用
if __name__ == "__main__":
    poster = XPoster()  # 不提供凭证时，只使用保存功能
    
    mock_report = """
    # DailyChain.AI — 2025-01-24
    
    ## 🔥 今日要点（TL;DR）
    - BTC ↓0.5%
    - ETH ↑2.3%
    """
    
    path = poster.save_for_manual_post(mock_report)
    print(f"内容已保存到: {path}")

