import pytest
from resume_cli.ai_extractor import AIExtractor


def test_extract_info_mock():
    extractor = AIExtractor(mock=True)
    resume_text = "张三 13800138000 zhangsan@example.com"
    result = extractor.extract_info(resume_text)
    
    assert "name" in result
    assert "phone" in result
    assert "email" in result
    assert "city" in result
    assert "education" in result
    assert "skills" in result
    assert isinstance(result["education"], list)
    assert isinstance(result["skills"], list)