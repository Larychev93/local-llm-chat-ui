import os
from dotenv import load_dotenv
from providers.anthropic_provider import AnthropicProvider
from providers.base import LLMProvider
from providers.ollama_provider import OllamaProvider
from providers.openai_provider import OpenAIProvider
from chat_ui import ChatUI
from registry import ModelRegistry


def env_list(name: str, default: str) -> list[str]:
    return [v.strip() for v in os.getenv(name, default).split(",") if v.strip()]

def build_providers() -> list[LLMProvider]:
    providers: list[LLMProvider] = [OllamaProvider()]

    if key := os.getenv("OPENAI_API_KEY"):
        providers.append(OpenAIProvider(key, env_list("OPENAI_MODELS", "gpt-6-luna")))
    if key := os.getenv("ANTHROPIC_KEY"):
        providers.append(AnthropicProvider(key, env_list("ANTHROPIC_MODELS", "claude-haiku-5-5")))
    return providers

if __name__ == "__main__":
    load_dotenv()

    ChatUI(ModelRegistry(build_providers())).build().launch(inbrowser=True)