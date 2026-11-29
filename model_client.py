import json
import os
from collections.abc import Callable
from typing import Any, Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ModelClient(Protocol):
    def generate(self, messages: list[dict[str, str]], output_schema: dict) -> Any:
        """Generate a model response from chat messages."""


class LlamaCppClient:
    """Client for a local llama-server OpenAI-compatible endpoint."""

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout_seconds: int = 120,
    ):
        self.base_url = (base_url or os.getenv(
            "LLAMA_SERVER_URL", "http://127.0.0.1:8080"
        )).rstrip("/")
        self.model = model or os.getenv("LLAMA_MODEL", "lfm2.5-1.2b")
        self.timeout_seconds = timeout_seconds

    def generate(self, messages: list[dict[str, str]], output_schema: dict) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.1,
            "max_tokens": 256,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "tool_call",
                    "schema": output_schema,
                },
            },
        }

        request = Request(
            f"{self.base_url}/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                result = json.load(response)
        except HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"llama-server returned HTTP {error.code}: {details}"
            ) from error
        except URLError as error:
            raise RuntimeError(
                f"Could not connect to llama-server at {self.base_url}: {error.reason}"
            ) from error

        try:
            return result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError(
                f"Unexpected llama-server response: {result}"
            ) from error


def as_generator(model_client: ModelClient, output_schema: dict) -> Callable:
    """Adapt a model client to the callback expected by the agent loop."""
    return lambda messages: model_client.generate(messages, output_schema)
