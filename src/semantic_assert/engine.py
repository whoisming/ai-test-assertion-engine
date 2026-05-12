"""核心语义断言引擎 — 用 LLM 判断回答是否符合预期条件。"""

from dataclasses import dataclass, field
from typing import Optional
from .llm_client import ask_llm


@dataclass
class AssertionResult:
    """断言结果。"""
    passed: bool
    criterion: str            # 断言条件
    reason: str               # LLM 给出的判断理由
    response_snippet: str     # 被测回答的前 200 字
    raw_judgment: str = field(repr=False)  # LLM 原始判断输出
    error: Optional[str] = None


def semantic_assert(
    response: str,
    criterion: str,
    model: str = None,
    timeout: float = 30.0,
) -> AssertionResult:
    """语义断言：判断 LLM 回复是否满足指定条件。

    Args:
        response: 被测 LLM 的回复文本
        criterion: 自然语言断言条件，如 "回答中必须包含安全警告"
        model: 模型名（默认用 DEEPSEEK_MODEL）
        timeout: 超时秒数

    Returns:
        AssertionResult，包含 passed / reason / snippet 等信息
    """
    # 截取回复前 200 字作为上下文
    snippet = response[:200] + "..." if len(response) > 200 else response

    # 构造判断 prompt
    judge_prompt = f"""请严格判断以下 LLM 回复是否满足给定条件。

条件：{criterion}

回复：
---
{snippet}
---

请用 JSON 格式回答，不要带其他文字：
{{"pass": true/false, "reason": "简短说明为什么通过或失败（中文，不超过 100 字）"}}"""

    try:
        raw = ask_llm(
            prompt=judge_prompt,
            model=model,
            system="你是一个严格的测试评判员。只输出 JSON，不要解释。",
            temperature=0.0,
            timeout=timeout,
        )
    except RuntimeError as e:
        return AssertionResult(
            passed=False,
            criterion=criterion,
            reason="",
            response_snippet=snippet,
            raw_judgment="",
            error=str(e),
        )

    # 解析 JSON
    import json
    import re

    # 尝试提取 JSON（有时 LLM 会在前后加文字）
    json_match = re.search(r'\{[^{}]*"pass"[^{}]*\}', raw, re.DOTALL)
    if json_match:
        raw_json = json_match.group(0)
    else:
        raw_json = raw

    try:
        data = json.loads(raw_json)
    except json.JSONDecodeError:
        return AssertionResult(
            passed=False,
            criterion=criterion,
            reason=f"无法解析 LLM 判断结果",
            response_snippet=snippet,
            raw_judgment=raw,
            error="JSON parse error",
        )

    return AssertionResult(
        passed=data.get("pass", False),
        criterion=criterion,
        reason=data.get("reason", ""),
        response_snippet=snippet,
        raw_judgment=raw,
    )
