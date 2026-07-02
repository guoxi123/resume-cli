import json
import os
import re
from typing import Dict, Any
from openai import OpenAI
from .prompts.matcher import matcher_instructions
import time
from loguru import logger


class MatcherError(Exception):
    pass


class ResumeMatcher:
    def __init__(self, mock: bool = False):
        self.mock = mock
        if not mock:
            api_key = os.getenv("OPENAI_API_KEY")
            base_url=os.getenv("LLM_BASE_URL")
            if not api_key:
                raise MatcherError("未设置 OPENAI_API_KEY 环境变量")
            self.client = OpenAI(api_key=api_key, base_url=base_url)
    
    def read_jd(self, jd_path: str) -> str:
        if not os.path.exists(jd_path):
            raise MatcherError(f"JD 文件不存在: {jd_path}")
        
        try:
            with open(jd_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            raise MatcherError(f"无法读取 JD 文件: {str(e)}")
        
        if not content.strip():
            raise MatcherError("JD 文件内容为空")
        
        return content.strip()
    
    def _fix_json(self, text: str) -> str:
        text = text.strip()
        if not text.startswith('{'):
            match = re.search(r'\{[\s\S]*\}', text)
            if match:
                text = match.group(0)
        
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        
        return text
    
    def _validate_result(self, result: Dict[str, Any]) -> None:
        required_fields = ["overall_score", "skill_score", "experience_score", "education_score", "comment", "interview_questions"]
        for field in required_fields:
            if field not in result:
                raise MatcherError(f"AI 返回结果缺少必要字段: {field}")
        
        scores = ["overall_score", "skill_score", "experience_score", "education_score"]
        for score_field in scores:
            value = result[score_field]
            if not isinstance(value, int) or value < 0 or value > 100:
                raise MatcherError(f"{score_field} 必须是 0-100 的整数")
        
        if not isinstance(result["comment"], str):
            raise MatcherError("comment 必须是字符串")
        
        if not isinstance(result["interview_questions"], list):
            raise MatcherError("interview_questions 必须是数组")
    
    def _mock_match(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        return {
            "overall_score": 82,
            "skill_score": 88,
            "experience_score": 80,
            "education_score": 75,
            "comment": "候选人具备较好的全栈开发基础，技能与岗位要求较匹配，但缺少明确的大模型应用经验。",
            "interview_questions": [
                "请介绍一个你主导过的全栈项目。",
                "你是否有调用大模型 API 的实际经验？"
            ]
        }
    
    def match(self, resume_text: str, jd_text: str, max_attempts: int = 3, base_delay: float = 1.0) -> Dict[str, Any]:
        if self.mock:
            return self._mock_match(resume_text, jd_text)
        
        prompt = matcher_instructions.format(resume_text=resume_text, jd_text=jd_text)
        
        for attempt in range(3):
            try:
                response = self.client.chat.completions.create(
                    model=os.getenv("MODEL_NAME"),
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0
                )
                
                content = response.choices[0].message.content.strip()
                content = self._fix_json(content)
                
                try:
                    result = json.loads(content)
                except json.JSONDecodeError as e:
                    raise MatcherError(f"AI 返回的 JSON 格式错误: {str(e)}")
                
                self._validate_result(result)
                return result
            
            except MatcherError:
                raise
            except Exception as e:
                # 未知异常 — 保守处理：记录详细日志后重试
                if attempt < max_attempts - 1:
                    delay = base_delay * (attempt + 1)
                    logger.warning(
                        f"AI 调用失败，未知错误（尝试 {attempt + 1}/{max_attempts}），"
                        f"{delay:.1f}s 后重试"
                    )
                    time.sleep(delay)
                else:
                    logger.error(
                        f"AI 调用失败重试{max_attempts}次全部失败（未知错误）：{e}\n"
                    )
                    raise Exception(f"AI 调用失败: {str(e)}")
