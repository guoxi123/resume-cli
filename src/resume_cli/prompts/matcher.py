matcher_instructions = """
你是一个专业的招聘筛选助手。请根据以下简历和岗位描述，进行匹配评分。

简历内容：
{resume_text}

岗位描述：
{jd_text}

请按照以下格式返回 JSON 结果：
{{
  "overall_score": 0-100 的整数，表示总体匹配度,
  "skill_score": 0-100 的整数，表示技能匹配度,
  "experience_score": 0-100 的整数，表示经验匹配度,
  "education_score": 0-100 的整数，表示教育背景匹配度,
  "comment": 简短的匹配评价和建议，不超过 100 字,
  "interview_questions": 针对候选人的 2-3 个面试问题数组
}}

评分标准：
- 0-30：基本不匹配
- 31-60：部分匹配
- 61-80：较匹配
- 81-100：高度匹配

只返回 JSON 格式，不要包含其他内容。
"""