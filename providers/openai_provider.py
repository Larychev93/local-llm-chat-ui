from typing import Iterator

from openai import OpenAI, OpenAIError
from openai.types.responses import ResponseInputParam, EasyInputMessageParam

from providers.base import LLMProvider, Message, ProviderError


class OpenAIProvider(LLMProvider):
    name, is_paid = "openai", True

    def __init__(self, api_key, models):
        self._client = OpenAI(api_key=api_key)
        self._models = models

    def model_names(self):
        return self._models

    def respond(self, model: str, messages: list[Message]) -> Iterator[str]:
        items: ResponseInputParam = [
            EasyInputMessageParam(role=m["role"], content=m["content"]) for m in messages
        ]
        try:
            with self._client.responses.create(
                    model=model, input=items, stream=True, store=False
            ) as stream:
                for event in stream:
                    if event.type == "response.output_text.delta":
                        yield event.delta
                    elif event.type == "response.failed":
                        raise ProviderError("OpenAI could not finish the response.")
                    elif event.type == "error":
                        raise ProviderError(f"OpenAI error: {event.message}")
        except OpenAIError as e:
            raise ProviderError(f"OpenAI error: {e}") from e