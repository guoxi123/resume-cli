from openai import OpenAI, APIError, RateLimitError, InternalServerError, APIConnectionError, APITimeoutError, AuthenticationError, PermissionDeniedError, BadRequestError, NotFoundError
from loguru import logger
import os
import json
from resume_cli.utils.exceptions import LLMRateLimitError, LLMServerError, LLMNetworkError, LLMAuthError, LLMBadRequestError, LLMUnexpectedError

def _translate_openai_error(exc: APIError) -> Exception:
    """将 OpenAI SDK 异常转换为 Agent 异常分类.

    映射规则：
      - 429 → LLMRateLimitError (Transient)
      - 5xx → LLMServerError (Transient)
      - 网络/超时 → LLMNetworkError (Transient)
      - 401 → LLMAuthError (Permanent)
      - 400/404 → LLMBadRequestError (Permanent)
      - 403 → LLMBadRequestError (Permanent)
    """
    # status_code 是 OpenAI SDK 异常的 property，部分子类（如 APIConnectionError）
    # 没有 response 属性，status_code 访问可能失败，需要安全读取
    try:
        status_code = exc.status_code
    except Exception:
        status_code = None

    if isinstance(exc, RateLimitError) or status_code == 429:
        return LLMRateLimitError(str(exc))
    if isinstance(exc, InternalServerError) or (status_code and status_code >= 500):
        return LLMServerError(str(exc))
    if isinstance(exc, (APIConnectionError, APITimeoutError)):
        return LLMNetworkError(str(exc))
    if isinstance(exc, AuthenticationError) or status_code == 401:
        return LLMAuthError(str(exc))
    if isinstance(exc, PermissionDeniedError) or status_code == 403:
        return LLMBadRequestError(str(exc))
    if isinstance(exc, (BadRequestError, NotFoundError)) or status_code in (400, 404):
        return LLMBadRequestError(str(exc))

    # 未知 APIError — 保守归类为永久错误
    return LLMUnexpectedError(
        f"Unclassified OpenAI error (HTTP {status_code}): {exc}"
    )



class OpenAICompatibleLLM:

    def __init__(self, model_id="", mock=False):
        self.model_id = model_id
        self.mock = mock
        if not mock:
            api_key = os.getenv("APP_TOKEN")
            base_url=os.getenv("LLM_BASE_URL")
            if not api_key:
                raise Exception("未设置 APP_TOKEN 环境变量")
            self.client = OpenAI(
                api_key=api_key,
                base_url=base_url,
            )

    def generate_response(self, query):
        logger.debug(f"本次访问LLM模型为：{self.model_id}")

        try:
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=[
                    {"role": "system", "content": "你是一个专业的简历匹配助手."},
                    {
                        "role": "user",
                        "content": query
                    }
                ],
            )
        except APIError as e:
            raise _translate_openai_error(e) from e

        content = response.choices[0].message.content.strip()
        if not content:
            raise LLMUnexpectedError("LLM 返回空内容")

        return content