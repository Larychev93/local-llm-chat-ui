from typing import Iterator

import httpx
import ollama
from providers.base import LLMProvider, Message, ProviderError


class OllamaProvider(LLMProvider):
    name, is_paid = "ollama", False

    def __init__(self):
        self._client = ollama.Client()

    def model_names(self):     # same as `ollama list`
        return [m.model for m in self._client.list().models if m.model]

    def respond(self, model: str, messages: list[Message]) -> Iterator[str]:
        try:
            for part in self._client.chat(model=model, messages=messages, stream=True):
                if part.message.content:
                    yield part.message.content
        except (ConnectionError, httpx.HTTPError, ollama.ResponseError) as e:
            raise ProviderError(f"Ollama error: {e}") from e
