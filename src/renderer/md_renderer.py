"""
Markdown 渲染器
处理日报的 Markdown 格式化、保存等
"""
from datetime import datetime
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class MarkdownRenderer:
    """Markdown 渲染器"""
    
    def __init__(self, output_dir: str = "data/reports"):
        """
        初始化渲染器
        
        Args:
            output_dir: 输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def render_report(
        self, 
        content: str, 
        date: Optional[str] = None,
        suffix: str = ""
    ) -> Path:
        """
        渲染并保存报告
        
        Args:
            content: Markdown 内容
            date: 日期（YYYY-MM-DD），默认今天
            suffix: 文件名后缀
            
        Returns:
            保存的文件路径
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        filename = f"dailyReport-{date}"
        if suffix:
            filename += f"-{suffix}"
        filename += ".md"
        
        filepath = self.output_dir / filename
        
        # 确保内容格式正确
        formatted_content = self._format_content(content, date)
        
        # 写入文件
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(formatted_content)
        
        logger.info(f"报告已保存: {filepath}")
        return filepath
    
    def _format_content(self, content: str, date: str) -> str:
        """
        格式化内容
        
        Args:
            content: 原始内容
            date: 日期
            
        Returns:
            格式化后的内容
        """
        # 确保标题正确
        if not content.startswith("#"):
            content = f"# DailyChain.AI — {date}\n\n{content}"
        
        # 清理内容末尾的空白
        content = content.rstrip()
        
        # 移除末尾可能存在的重复页脚内容（如果 LLM 生成了）
        # 检查并移除从分隔线开始的页脚部分
        lines = content.split('\n')
        cleaned_lines = []
        
        # 从后往前查找，移除重复的页脚
        i = len(lines) - 1
        while i >= 0:
            line = lines[i].strip()
            # 如果遇到分隔线，检查是否是页脚开始
            if line == '---':
                # 检查前面几行是否包含页脚关键词
                lookahead = '\n'.join(lines[max(0, i-3):i+1]).lower()
                if '本报告由' in lookahead or '数据来源' in lookahead or '自动生成' in lookahead:
                    # 这是重复的页脚，跳过
                    break
            cleaned_lines.insert(0, lines[i])
            i -= 1
        
        content = '\n'.join(cleaned_lines).rstrip()
        
        # 添加简洁的页脚（不包含分隔线和重复的风险提示）
        footer = f"""

*本报告由 AI 自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*  
*数据来源：CoinGecko, Whale Alert, RSS Feeds, DefiLlama*
"""
        
        content = content + footer
        
        return content
    
    def render_summary(self, content: str, max_length: int = 500) -> str:
        """
        渲染简短摘要（用于社交媒体）
        
        Args:
            content: 完整内容
            max_length: 最大长度
            
        Returns:
            简短摘要
        """
        # 提取 TL;DR 部分
        lines = content.split("\n")
        summary_lines = []
        in_tldr = False
        
        for line in lines:
            if "今日要点" in line or "TL;DR" in line:
                in_tldr = True
                continue
            if in_tldr:
                if line.startswith("##") or line.startswith("#"):
                    break
                if line.strip():
                    summary_lines.append(line)
                    if len("\n".join(summary_lines)) > max_length:
                        break
        
        summary = "\n".join(summary_lines)
        if len(summary) > max_length:
            summary = summary[:max_length] + "..."
        
        return summary


# 示例使用
if __name__ == "__main__":
    renderer = MarkdownRenderer()
    
    mock_report = """# DailyChain.AI — 2025-01-24

## 🔥 今日要点（TL;DR）
- BTC ↓0.5%
- ETH ↑2.3%
"""
    
    filepath = renderer.render_report(mock_report)
    print(f"报告已保存到: {filepath}")

