"""
Concrete LLM provider implementation using the Anthropic Messages API.

This is the ONLY file in the codebase that knows about the specific
LLM vendor/API shape. Everything above it (ai_service.py) talks only
to the LLMClient interface.
"""

import httpx

from app.core.config import settings
from app.core.exceptions import LLMProviderError
from app.integrations.llm.llm_client import LLMClient

_ANTHROPIC_API_VERSION = "2023-06-01"
_REQUEST_TIMEOUT_SECONDS = 30.0


class AnthropicLLMClient(LLMClient):
    def __init__(self) -> None:
        self._api_key = settings.llm_api_key
        self._base_url = settings.llm_api_base_url.rstrip("/")
        self._model = settings.llm_model_name

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        if not self._api_key:
            raise LLMProviderError("LLM API key is not configured.")

        headers = {
            "x-api-key": self._api_key,
            "anthropic-version": _ANTHROPIC_API_VERSION,
            "content-type": "application/json",
        }
        payload = {
            "model": self._model,
            "max_tokens": 1024,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }

        try:
            response = httpx.post(
                f"{self._base_url}/v1/messages",
                headers=headers,
                json=payload,
                timeout=_REQUEST_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise LLMProviderError("The AI assistant timed out. Please try again.") from exc
        except httpx.HTTPStatusError as exc:
            raise LLMProviderError(
                f"The AI provider returned an error (status {exc.response.status_code})."
            ) from exc
        except httpx.RequestError as exc:
            raise LLMProviderError("Could not reach the AI provider.") from exc

        data = response.json()
        content_blocks = data.get("content", [])
        text_parts = [block["text"] for block in content_blocks if block.get("type") == "text"]

        if not text_parts:
            raise LLMProviderError("The AI provider returned an empty response.")

        return "".join(text_parts).strip()
