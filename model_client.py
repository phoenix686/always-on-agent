from collections.abc import Callable
from typing import Any, Protocol


class ModelClient(Protocol):
    def generate(self, messages: list[dict[str, str]], output_schema: dict) -> Any:
        """Generate a model response from chat messages."""


def as_generator(model_client: ModelClient, output_schema: dict) -> Callable:
    """Adapt a model client to the callback expected by the agent loop."""
    return lambda messages: model_client.generate(messages, output_schema)
