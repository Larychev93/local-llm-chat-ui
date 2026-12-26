from collections.abc import Iterator
from typing import cast

from anthropic import Anthropic, AnthropicError

from providers.base import LLMProvider, Message, ProviderError
from anthropic.types import MessageParam


class AnthropicProvider(LLMProvider):
    name = "anthropic"
    is_paid = True

    def __init__(self, api_key: str, models: list[str], max_tokens: int = 8192) -> None:
        self._client = Anthropic(api_key=api_key)
        self._models = models
        self._max_tokens = max_tokens

    def model_names(self) -> list[str]:
        return self._models

    def respond(self, model: str, messages: list[Message]) -> Iterator[str]:
        messages = cast(list[MessageParam], messages)

        try:
            with self._client.messages.stream(
                model=model, messages=messages, max_tokens=self._max_tokens
            ) as stream:
                yield from stream.text_stream
        except AnthropicError as e:
            raise ProviderError(f"Claude error: {e}") from e