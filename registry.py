from collections.abc import Iterator

from providers.base import LLMProvider, Message, ModelInfo, ProviderError


class ModelRegistry:
    def __init__(self, providers: list[LLMProvider]) -> None:
        self._providers = {p.name: p for p in providers}

    def is_paid(self, key: str) -> bool:
        return self._providers[key.partition(":")[0]].is_paid

    def list_models(self) -> tuple[list[ModelInfo], list[str]]:
        """Return all available models, plus warnings for providers that failed."""
        models: list[ModelInfo] = []
        warnings: list[str] = []
        for provider in self._providers.values():
            try:
                models += provider.list_models()
            except ProviderError as e:
                warnings.append(str(e))
        return models, warnings

    def respond(self, key: str, messages: list[Message]) -> Iterator[str]:
        provider, _, model = key.partition(":")  # "ollama:llama3.2:3b"
        return self._providers[provider].respond(model, messages)