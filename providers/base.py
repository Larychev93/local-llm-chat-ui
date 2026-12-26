from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterator

from typing import Literal, TypedDict

class Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str

class ProviderError(Exception):
    """An error that is safe to show in the UI."""

@dataclass(frozen=True)
class ModelInfo:
    provider: str
    name: str
    is_paid: bool

    @property
    def key(self) -> str:      # "ollama:llama3.2:3b"
        return f"{self.provider}:{self.name}"

    @property
    def label(self) -> str:    # shown in the dropdown
        return f"{'💰 Paid' if self.is_paid else '🆓 Free'} · {self.name}"


class LLMProvider(ABC):
    name: str
    is_paid: bool

    @abstractmethod
    def model_names(self) -> list[str]: ...

    @abstractmethod
    def respond(self, model: str, messages: list[Message]) -> Iterator[str]:
        """Yield text chunks as they arrive."""

    def list_models(self) -> list[ModelInfo]:
        return [ModelInfo(self.name, m, self.is_paid) for m in self.model_names()]