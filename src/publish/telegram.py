"""
Telegram 发布模块
支持通过 Telegram Bot 发布日报
"""
import aiohttp
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class TelegramPublisher:
    """Telegram 发布器"""
    
    BASE_URL = "https://api.telegram.org/bot"
    
    def __init__(self, bot_token: str, chat_id: str):
        """
        初始化 Telegram 发布器
        
        Args:
            bot_token: Telegram Bot Token
            chat_id: 目标 Chat ID（频道或群组）
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"{self.BASE_URL}{bot_token}"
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
    
    async def send_message(
        self, 
        text: str, 
        parse_mode: str = "Markdown",
        disable_preview: bool = False
    ) -> bool:
        """
        发送文本消息
        
        Args:
            text: 消息内容
            parse_mode: 解析模式（Markdown 或 HTML）
            disable_preview: 是否禁用链接预览
            
        Returns:
            是否成功
        """
        session = await self._get_session()
        url = f"{self.api_url}/sendMessage"
        
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": disable_preview
        }
        
        try:
            async with session.post(url, json=payload) as response:
                if response.status == 200:
                    logger.info("Telegram 消息发送成功")
                    return True
                else:
                    error_text = await response.text()
                    logger.error(f"Telegram 消息发送失败: {response.status} - {error_text}")
                    return False
        except Exception as e:
            logger.error(f"发送 Telegram 消息异常: {e}")
            return False
    
    async def send_photo(
        self, 
        photo_path: str,
        caption: Optional[str] = None
    ) -> bool:
        """
        发送图片
        
        Args:
            photo_path: 图片路径
            caption: 图片说明
            
        Returns:
            是否成功
        """
        session = await self._get_session()
        url = f"{self.api_url}/sendPhoto"
        
        try:
            with open(photo_path, "rb") as photo_file:
                form_data = aiohttp.FormData()
                form_data.add_field("chat_id", self.chat_id)
                form_data.add_field("photo", photo_file)
                if caption:
                    form_data.add_field("caption", caption)
                
                async with session.post(url, data=form_data) as response:
                    if response.status == 200:
                        logger.info("Telegram 图片发送成功")
                        return True
                    else:
                        error_text = await response.text()
                        logger.error(f"Telegram 图片发送失败: {response.status} - {error_text}")
                        return False
        except Exception as e:
            logger.error(f"发送 Telegram 图片异常: {e}")
            return False
    
    async def send_report(
        self,
        report_content: str,
        chart_paths: Optional[list] = None
    ) -> bool:
        """
        发送完整日报
        
        Args:
            report_content: 报告内容（Markdown）
            chart_paths: 图表路径列表
            
        Returns:
            是否成功
        """
        # 发送文本报告
        success = await self.send_message(report_content)
        
        # 发送图表
        if chart_paths:
            for chart_path in chart_paths:
                await self.send_photo(chart_path)
        
        return success
    
    def send_report_sync(
        self,
        report_content: str,
        chart_paths: Optional[list] = None
    ) -> bool:
        """
        同步发送日报
        
        Args:
            report_content: 报告内容
            chart_paths: 图表路径列表
            
        Returns:
            是否成功
        """
        import asyncio
        return asyncio.run(self.send_report(report_content, chart_paths))


# 示例使用
async def main():
    # 注意：需要实际的 bot_token 和 chat_id
    publisher = TelegramPublisher(
        bot_token="YOUR_BOT_TOKEN",
        chat_id="YOUR_CHAT_ID"
    )
    
    try:
        test_message = """
        # DailyChain.AI 测试
        
        这是一条测试消息。
        """
        await publisher.send_message(test_message)
    finally:
        await publisher.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())

