"""异常分类体系.

将 LLM 调用的异常分为两类：
  - TransientError: 可恢复的瞬时错误，应重试
  - PermanentError: 不可恢复的永久错误，应快速失败

Usage:
    from utils.exceptions import TransientError, PermanentError, ...

    try:
        response = llm.generate_response(prompt)
    except TransientError:
        logger.warning("瞬时错误，重试中...")
        # retry
    except PermanentError:
        logger.error("永久错误，放弃")
        raise
"""

from __future__ import annotations


# ═══════════════════════════════════════════════════════════════════════
# 基类
# ═══════════════════════════════════════════════════════════════════════

class TransientError(Exception):
    """可恢复的瞬时错误 — 调用方应重试.

    包括：网络超时、服务端 5xx、速率限制 429、连接中断.
    """


class PermanentError(Exception):
    """不可恢复的永久错误 — 调用方不应重试.

    包括：认证失败 401、权限不足 403、参数错误 400、资源不存在 404.
    """


# ═══════════════════════════════════════════════════════════════════════
# LLM 调用异常
# ═══════════════════════════════════════════════════════════════════════

class LLMError(Exception):
    """LLM 调用异常基类."""


class LLMRateLimitError(LLMError, TransientError):
    """LLM API 速率限制 (429)."""


class LLMServerError(LLMError, TransientError):
    """LLM 服务端错误 (5xx)."""


class LLMNetworkError(LLMError, TransientError):
    """LLM 网络超时 / 连接中断."""


class LLMAuthError(LLMError, PermanentError):
    """LLM API 认证失败 (401)."""


class LLMBadRequestError(LLMError, PermanentError):
    """LLM API 参数错误 (400) / 模型不存在 (404)."""


class LLMUnexpectedError(LLMError, PermanentError):
    """LLM 返回不符合预期的响应（如空内容、格式错误）."""


# ═══════════════════════════════════════════════════════════════════════
# 工具函数
# ═══════════════════════════════════════════════════════════════════════

def is_transient(exc: BaseException) -> bool:
    """判断异常是否为可恢复的瞬时错误."""
    if isinstance(exc, TransientError):
        return True
    # 兼容原生异常
    if isinstance(exc, (ConnectionError, TimeoutError)):
        return True
    return False


def is_permanent(exc: BaseException) -> bool:
    """判断异常是否为不可恢复的永久错误."""
    if isinstance(exc, PermanentError):
        return True
    return False
