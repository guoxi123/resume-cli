extract_instructions = """
你是一个专业的简历解析助手。请从以下简历文本中提取结构化信息，并以 JSON 格式返回。

简历文本：
{resume_text}

请提取以下字段：
- name: 姓名
- phone: 电话
- email: 邮箱
- city: 所在城市
- education: 教育经历数组，每个元素包含：
  - school: 学校
  - major: 专业
  - degree: 学历（如本科、硕士、博士等）
  - graduation_time: 毕业时间
- skills: 技能列表

只返回 JSON 格式，不要包含其他内容。
"""