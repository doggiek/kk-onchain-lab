"""
Prompt 模板管理
定义用于生成日报的结构化 Prompt
"""
from typing import Dict
from datetime import datetime


class PromptTemplate:
    """Prompt 模板"""
    
    SYSTEM_PROMPT = """你是一个专业的 Web3 链上数据分析师，擅长将链上数据、市场行情、巨鲸动向和新闻资讯整合成结构化的日报。

你的任务是：
1. 分析提供的市场数据、巨鲸交易和新闻
2. 识别关键趋势和异常信号
3. 用简洁、专业的语言生成日报
4. 突出最重要的信息和风险提示

输出格式要求：
- 使用 Markdown 格式
- 包含清晰的分节
- 使用 emoji 增强可读性（适度）
- 数据要准确，结论要谨慎
"""
    
    @staticmethod
    def get_daily_report_prompt(data_context: str) -> str:
        """
        生成日报 Prompt
        
        Args:
            data_context: 数据上下文（由 aggregator 生成）
            
        Returns:
            完整的 Prompt 字符串
        """
        date = datetime.now().strftime("%Y-%m-%d")
        
        prompt = f"""# 任务：生成 {date} 的链上日报

## 数据上下文

{data_context}

---

## 输出格式要求

请严格按照以下格式生成日报，使用 Markdown 格式：

```
# DailyChain.AI — {date}（自动生成）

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
```

### 具体要求：

1. **标题格式**：`# DailyChain.AI — {date}（自动生成）`

2. **今日要点（TL;DR）**：
   - 3-5 个核心要点，每条用分号或句号结尾
   - 格式：`- 内容；` 或 `- 内容。`
   - 涵盖价格变化、巨鲸动向、TVL变化等关键信息

3. **巨鲸动向**：
   - 使用编号列表（1. 2. 3.）
   - 每条格式：`**操作类型**：地址/描述 — 金额 — 来源/备注`
   - 操作类型：买入/卖出/关注
   - 金额格式：数字 ETH/USDC 或美元金额（如 $12.3M）

4. **市场情绪（AI 总结）**：
   - 使用引用格式 `> ...`
   - 2-3 句话总结市场情绪和趋势

5. **今日要闻**：
   - 使用无序列表 `- ...`
   - 每条包含来源：`（来源：xxx）`
   - 按重要性排序，5-8 条

6. **风险提示**：
   - 使用引用格式 `> ...`
   - 包含免责声明

**重要提示**：
- 严格按照上述格式输出
- 数据要准确，不要编造没有提供的数据
- 语言简洁专业，适合在 X / 小红书 / Telegram 发布
- 总长度控制在 800-1200 字
- 只输出 Markdown 内容，不要添加额外的说明文字
- **不要在报告末尾添加分隔线（---）或页脚信息**，系统会自动添加
"""
        
        return prompt
    
    @staticmethod
    def get_short_summary_prompt(data_context: str) -> str:
        """
        生成简短摘要 Prompt（用于 Telegram/X）
        
        Args:
            data_context: 数据上下文
            
        Returns:
            简短的 Prompt 字符串
        """
        date = datetime.now().strftime("%Y-%m-%d")
        
        prompt = f"""基于以下数据，生成 {date} 的链上日报简短版本（300-500字），适合在社交媒体发布：

{data_context}

要求：
- 只包含最核心的3-5个要点
- 语言精炼，有吸引力
- 使用 Markdown 格式
- 可以加一些 emoji
"""
        
        return prompt
    
    @staticmethod
    def get_full_messages(data_context: str, use_short: bool = False) -> list:
        """
        生成完整的对话消息列表（用于 LLM API）
        
        Args:
            data_context: 数据上下文
            use_short: 是否使用简短版本
            
        Returns:
            消息列表，格式: [{"role": "system", "content": "..."}, ...]
        """
        if use_short:
            user_prompt = PromptTemplate.get_short_summary_prompt(data_context)
        else:
            user_prompt = PromptTemplate.get_daily_report_prompt(data_context)
        
        messages = [
            {"role": "system", "content": PromptTemplate.SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
        
        return messages


# 示例使用
if __name__ == "__main__":
    # 模拟数据上下文
    mock_context = """
    # 链上日报数据 - 2025-01-24
    
    ## 一、市场行情
    - BTC: $45,000.00 (↓0.50%)
    - ETH: $2,800.00 (↑2.30%)
    
    ## 二、巨鲸动向
    - 总交易数: 5
    - 买入: 3 笔
    - 卖出: 2 笔
    """
    
    prompt = PromptTemplate.get_daily_report_prompt(mock_context)
    print("完整 Prompt:")
    print(prompt)
    print("\n" + "="*50 + "\n")
    
    messages = PromptTemplate.get_full_messages(mock_context)
    print("消息列表:")
    for msg in messages:
        print(f"\n{msg['role']}:")
        print(msg['content'][:200] + "...")

