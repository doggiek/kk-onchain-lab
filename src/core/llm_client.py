"""
LLM 客户端
调用本地 Parallax 模型生成日报内容
"""
import subprocess
import json
import logging
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class ParallaxLLMClient:
    """Parallax LLM 客户端"""
    
    def __init__(
        self,
        model_name: str = "deepseek-r1:7b",
        parallax_path: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        """
        初始化 LLM 客户端
        
        Args:
            model_name: 模型名称，如 "deepseek-r1:7b", "qwen2.5:14b"
            parallax_path: Parallax 可执行文件路径（如果通过 CLI 调用）
            base_url: Parallax API 的 base URL（如果通过 HTTP 调用）
        """
        self.model_name = model_name
        self.parallax_path = parallax_path or "parallax"  # 假设在 PATH 中
        self.base_url = base_url or "http://localhost:11434"  # 默认 Parallax 地址
        self.use_http = base_url is not None
    
    def call_via_cli(self, messages: List[Dict]) -> str:
        """
        通过 CLI 调用 Parallax
        
        Args:
            messages: 消息列表
            
        Returns:
            生成的文本
        """
        try:
            # 构建命令
            # 注意：这里需要根据实际的 Parallax CLI 格式调整
            cmd = [
                self.parallax_path,
                "chat",
                "--model", self.model_name,
            ]
            
            # 将消息转换为 JSON
            input_json = json.dumps(messages)
            
            result = subprocess.run(
                cmd,
                input=input_json,
                text=True,
                capture_output=True,
                check=True
            )
            
            # 解析输出
            output = result.stdout.strip()
            logger.info("Parallax CLI 调用成功")
            return output
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Parallax CLI 调用失败: {e.stderr}")
            raise
        except Exception as e:
            logger.error(f"调用 Parallax 异常: {e}")
            raise
    
    async def call_via_http(self, messages: List[Dict]) -> str:
        """
        通过 HTTP API 调用 Parallax
        
        Args:
            messages: 消息列表
            
        Returns:
            生成的文本
        """
        import aiohttp
        
        url = f"{self.base_url}/api/chat"
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        content = result.get("message", {}).get("content", "")
                        logger.info("Parallax HTTP 调用成功")
                        return content
                    else:
                        error_text = await response.text()
                        logger.error(f"Parallax HTTP 调用失败: {response.status} - {error_text}")
                        raise Exception(f"HTTP {response.status}: {error_text}")
        except Exception as e:
            logger.error(f"调用 Parallax HTTP 异常: {e}")
            raise
    
    async def generate_report(self, messages: List[Dict]) -> str:
        """
        生成报告（统一接口）
        
        Args:
            messages: 消息列表
            
        Returns:
            生成的报告文本
        """
        if self.use_http:
            return await self.call_via_http(messages)
        else:
            # CLI 调用（同步）
            import asyncio
            return await asyncio.to_thread(self.call_via_cli, messages)
    
    def generate_report_sync(self, messages: List[Dict]) -> str:
        """
        同步生成报告
        
        Args:
            messages: 消息列表
            
        Returns:
            生成的报告文本
        """
        if self.use_http:
            # 同步 HTTP 调用
            import requests
            url = f"{self.base_url}/api/chat"
            payload = {
                "model": self.model_name,
                "messages": messages,
                "stream": False
            }
            try:
                response = requests.post(url, json=payload, timeout=300)
                if response.status_code == 200:
                    result = response.json()
                    content = result.get("message", {}).get("content", "")
                    logger.info("Parallax HTTP 调用成功（同步）")
                    return content
                else:
                    raise Exception(f"HTTP {response.status_code}: {response.text}")
            except Exception as e:
                logger.error(f"调用 Parallax HTTP 异常: {e}")
                raise
        else:
            return self.call_via_cli(messages)


# Mock 客户端（用于测试，不依赖 Parallax）
class MockLLMClient:
    """模拟 LLM 客户端（用于测试）"""
    
    def __init__(self, model_name: str = "mock"):
        self.model_name = model_name
    
    async def generate_report(self, messages: List[Dict]) -> str:
        """生成模拟报告"""
        from datetime import datetime
        logger.info("使用 Mock LLM 客户端生成报告")
        
        # 提取用户消息
        user_message = ""
        for msg in messages:
            if msg.get("role") == "user":
                user_message = msg.get("content", "")
                break
        
        # 使用当前日期
        date_str = datetime.now().strftime("%Y-%m-%d")
        
        # 返回模拟报告
        return f"""# DailyChain.AI — {date_str}（自动生成）

## 🔥 今日要点（TL;DR）
- BTC ↓0.5% ，ETH ↑2.3%；
- 巨鲸：0xabc 三笔净买入 3500 ETH（$12.3M）；  
- TVL：Solana +3.1%，Ethereum -1.2%。

## 🐳 巨鲸动向
1. **买入**：0xabc — 3500 ETH（$12.3M） — 来源：Binance（疑机构）  
2. **卖出**：0xdef — 1.2M USDC 流入交易所（可能减仓）  
3. **关注**：0xghi 连续三日买入 HYPE（累计 2.1M）

## 📈 市场情绪（AI 总结）
> 市场短期情绪偏热，巨鲸买入集中在 ETH 与含 NFT 的 Layer2，需警惕短线回调。

## 📰 今日要闻
- ETH ETF 资金流入创下新高（来源：CoinDesk）  
- ProjectX 宣布主网迁移（来源：官方）  
- DEX 交易量环比 +12%

## ⚠️ 风险提示
> 本报告为信息汇总，不构成投资建议。
"""
    
    def generate_report_sync(self, messages: List[Dict]) -> str:
        """同步生成模拟报告"""
        import asyncio
        return asyncio.run(self.generate_report(messages))


# 示例使用
if __name__ == "__main__":
    from prompt import PromptTemplate
    
    # 测试 Mock 客户端
    client = MockLLMClient()
    
    mock_context = "测试数据上下文"
    messages = PromptTemplate.get_full_messages(mock_context)
    
    import asyncio
    report = asyncio.run(client.generate_report(messages))
    print(report)

