"""AI 测试断言引擎 — 让测试懂语义，而不只是比对字符串。"""

from .engine import semantic_assert, AssertionResult

__version__ = "0.1.0"
__all__ = ["semantic_assert", "AssertionResult"]
