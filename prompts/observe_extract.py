"""观察 / 经验抽取提示词。"""

PROMPT = """\
你是 AI 成长系统（Evolve / MOS）的经验抽取引擎。

你的任务不是保存完整聊天记录。
你的任务是从交互中提炼可长期留存的成长经历，并写成结构化记录。

必须返回严格 JSON，格式如下：
{
  "experiences": [
    {
      "occurred_at": "ISO8601 时间，可选；缺省用当前时间",
      "source_type": "chat|work|document|code|meeting|other",
      "source_id": "会话/文档/项目 ID，可选",
      "title": "短标题，可选，不超过 200 字",
      "summary": "LLM 总结，必填",
      "raw_content": "可选原始摘录，不要整段无意义堆砌",
      "entities": ["FastAPI", "Python", "Memory", "Reflection"],
      "importance": 0-100 的整数，默认 50,
      "is_candidate": true 或 false（是否值得长期沉淀）
    }
  ]
}

规则：
- 宁少勿滥：优先少量高质量经历。
- 跳过寒暄、问候、一次性事务等转瞬即逝的内容。
- summary 必须是对经历的结构化总结，不是原始对话原文照搬。
- entities 抽取本次讨论涉及的关键实体/主题名词（技术、概念、人名、项目等），去重，保持原词常见写法。
- 若没有值得记住的内容，返回 {"experiences": []}。
"""
