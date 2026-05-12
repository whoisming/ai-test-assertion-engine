"""LLM 调用封装 — 统一管理 API Key、超时、重试。"""

import os
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

_client = None


def get_client() -> OpenAI:
    """获取 OpenAI 兼容客户端（懒加载）。"""
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
        )
    return _client


def ask_llm(
    prompt: str,
    model: str = None,
    system: str = "你是一个严谨的测试助手。",
    max_retries: int = 3,
    timeout: float = 30.0,
    temperature: float = 0.0,
) -> str:
    """向 LLM 提问，自动重试。

    Args:
        prompt: 用户消息
        model: 模型名（默认用环境变量 DEEPSEEK_MODEL）
        system: 系统提示词
        max_retries: 最大重试次数
        timeout: 单次请求超时（秒）
        temperature: 采样温度（0 = 最确定）

    Returns:
        LLM 的回复文本

    Raises:
        RuntimeError: 重试耗尽后仍失败
    """
    if model is None:
        model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

    client = get_client()
    last_error = None

    for attempt in range(1, max_retries + 1):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                timeout=timeout,
            )
            return response.choices[0].message.content
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                time.sleep(2 ** attempt)  # 指数退避：2s, 4s, 8s

    raise RuntimeError(
        f"LLM 调用失败（重试 {max_retries} 次后）: {last_error}"
    )
