from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import requests

from .config import LLMConfig


class LLMCallError(RuntimeError):
    pass


@dataclass
class ChatMessage:
    role: str
    content: str


class OpenAICompatibleClient:
    """Minimal OpenAI-compatible Chat Completions client.

    Expected endpoint:
        {api_base}/chat/completions

    Environment variables are loaded in config.py:
        MIMO_API_KEY, MIMO_API_BASE, MIMO_MODEL

    The variable names use MIMO_* because this repo is intended to be easily
    adapted to MiMo or other OpenAI-compatible gateways. Actual endpoint and
    model name should be filled according to the provider's official console.
    """

    def __init__(self, config: LLMConfig):
        self.config = config

    def chat(self, messages: list[ChatMessage], temperature: float = 0.2) -> str:
        if not self.config.enabled:
            raise LLMCallError("LLM config is incomplete. Please set API key, base URL, and model.")

        url = f"{self.config.api_base}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.config.model,
            "messages": [m.__dict__ for m in messages],
            "temperature": temperature,
        }

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=self.config.timeout_seconds,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        except Exception as exc:
            raise LLMCallError(f"LLM request failed: {exc}") from exc


def summarize_with_llm(client: OpenAICompatibleClient, document_text: str) -> str:
    clipped = document_text[:12000]
    messages = [
        ChatMessage(
            role="system",
            content=(
                "You are a precise research assistant. Extract algorithmic structure, "
                "variables, assumptions, experiment settings, and reproducibility notes."
            ),
        ),
        ChatMessage(
            role="user",
            content=(
                "请用中文总结下面的技术文档，输出：\n"
                "1. 研究问题\n2. 核心方法\n3. 输入输出\n4. 关键变量\n"
                "5. 实验设置\n6. 可复现步骤\n7. 潜在风险\n\n"
                f"文档内容：\n{clipped}"
            ),
        ),
    ]
    return client.chat(messages)
