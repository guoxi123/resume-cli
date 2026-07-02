import pytest
from resume_cli.resume_matcher import ResumeMatcher


def test_match_mock():
    matcher = ResumeMatcher(mock=True)
    resume_text = "张三的简历"
    jd_text = "全栈开发工程师岗位"
    result = matcher.match(resume_text, jd_text)
    
    assert "overall_score" in result
    assert "skill_score" in result
    assert "experience_score" in result
    assert "education_score" in result
    assert "comment" in result
    assert "interview_questions" in result
    
    assert 0 <= result["overall_score"] <= 100
    assert 0 <= result["skill_score"] <= 100
    assert 0 <= result["experience_score"] <= 100
    assert 0 <= result["education_score"] <= 100
    
    assert isinstance(result["comment"], str)
    assert isinstance(result["interview_questions"], list)