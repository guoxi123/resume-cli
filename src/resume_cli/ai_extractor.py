import json
import re
from typing import Dict, Any
from openai import OpenAI
import os
from loguru import logger
from .prompts.extract import extract_instructions
import time
from .llm.llm import OpenAICompatibleLLM

class AIError(Exception):
    pass


class AIExtractor:
    def __init__(self, mock: bool = False):
        self.mock = mock
        self.llm = OpenAICompatibleLLM(model_id=os.getenv("MODEL_NAME"), mock=mock)
    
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
        required_fields = ["name", "phone", "email", "city", "education", "skills"]
        for field in required_fields:
            if field not in result:
                raise AIError(f"AI 返回结果缺少必要字段: {field}")
        
        if not isinstance(result["education"], list):
            raise AIError("education 字段必须是数组")
        
        for edu in result["education"]:
            if not isinstance(edu, dict):
                raise AIError("education 数组元素必须是对象")
            edu_required = ["school", "major", "degree", "graduation_time"]
            for field in edu_required:
                if field not in edu:
                    raise AIError(f"education 对象缺少必要字段: {field}")
        
        if not isinstance(result["skills"], list):
            raise AIError("skills 字段必须是数组")
    
    def _mock_extract(self, resume_text: str) -> Dict[str, Any]:
        return {
            "name": "张三",
            "phone": "13800138000",
            "email": "zhangsan@example.com",
            "city": "北京",
            "education": [
                {
                    "school": "北京大学",
                    "major": "计算机科学与技术",
                    "degree": "本科",
                    "graduation_time": "2020-06"
                }
            ],
            "skills": ["Python", "Java", "JavaScript", "SQL"]
        }
    
    def extract_info(self, resume_text: str, max_attempts: int = 3, base_delay: float = 2.0)-> Dict[str, Any]:
        if self.mock:
            return self._mock_extract(resume_text)
        
        prompt = extract_instructions.format(resume_text=resume_text)   
        logger.info(f"发送请求: {prompt}")
        
        for attempt in range(3):
            try:
                
                content = self.llm.generate_response(prompt)
                content = self._fix_json(content)
                
                try:
                    result = json.loads(content)
                except json.JSONDecodeError as e:
                    raise AIError(f"AI 返回的 JSON 格式错误: {str(e)}")
                
                self._validate_result(result)
                return result
            
            except AIError:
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