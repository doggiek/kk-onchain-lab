# 报告生成流程说明

## 📋 生成流程（代码执行顺序）

```
1. src/main.py
   └─> generate_report()
       └─> llm_client.generate_report(messages)
           ↓
2. src/core/llm_client.py
   └─> MockLLMClient.generate_report() 或 ParallaxLLMClient.generate_report()
       ↓ 生成报告内容（纯文本）
       ↓
3. src/main.py
   └─> save_report(content)
       └─> md_renderer.render_report(content)
           ↓
4. src/renderer/md_renderer.py
   └─> render_report()
       └─> _format_content()
           ↓ 添加页脚
           ↓ 保存到 .md 文件
```

## 🔧 各文件职责

### 1. `src/core/llm_client.py` (MockLLMClient)
**职责**：生成报告的**主体内容**
- 包含：标题、今日要点、巨鲸动向、市场情绪、今日要闻、风险提示
- **不包含**：页脚、分隔线

### 2. `src/core/prompt.py` (PromptTemplate)
**职责**：生成给 LLM 的 Prompt，告诉它要生成什么格式
- 只是格式参考，不直接写入文件

### 3. `src/renderer/md_renderer.py` (MarkdownRenderer)
**职责**：格式化并保存最终报告
- 接收 LLM 生成的报告内容
- 添加简洁的页脚（生成时间、数据来源）
- **不添加**：分隔线、重复的风险提示

## 📝 最终报告格式

```markdown
## ⚠️ 风险提示
> 本报告为信息汇总，不构成投资建议。

*本报告由 AI 自动生成于 YYYY-MM-DD HH:MM:SS*  
*数据来源：CoinGecko, Whale Alert, RSS Feeds, DefiLlama*
```

**不包含**：
- ❌ 分隔线 `---`
- ❌ 重复的风险提示
