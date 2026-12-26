from collections.abc import Iterator
from typing import cast, Any

import gradio as gr

from providers.base import Message, ProviderError
from registry import ModelRegistry


def to_message(item: dict) -> Message:
    """Gradio 6 history content is a list of blocks; providers need plain text."""
    content = item["content"]
    if not isinstance(content, str):
        content = "".join(b["text"] for b in content if b.get("type") == "text")
    return {"role": item["role"], "content": content}


class ChatUI:
    def __init__(self, registry: ModelRegistry) -> None:
        self._registry = registry

    def _refresh(self, current: str | None = None):
        models, warnings = self._registry.list_models()
        for text in warnings:
            gr.Warning(text)
        keys = [m.key for m in models]
        free = [m.key for m in models if not m.is_paid]
        value = current if current in keys else next(iter(free), None)
        return gr.Dropdown(choices=[(m.label, m.key) for m in models], value=value)

    def _on_model_change(self, model_key: str | None):
        """Show whether the model costs money, and start a new chat."""
        if not model_key:
            status = "⚠️ No model selected."
        elif self._registry.is_paid(model_key):
            status = "💰 **Paid model:** your messages are sent to an external API."
        else:
            status = "🆓 **Free model:** runs through your Ollama."
        return status, []

    def _stream(self, history: list[dict], model_key: str | None) -> Iterator[list[dict]]:
        if not model_key:
            raise gr.Error("Choose a model first.")
        messages = [to_message(h) for h in history]
        answer = ""
        try:
            for chunk in self._registry.respond(model_key, messages):
                answer += chunk
                yield [*history, {"role": "assistant", "content": answer}]
        except ProviderError as e:
            raise gr.Error(str(e)) from e

    def _send(self, text: str, history: list[dict], model_key: str | None):
        if not text.strip():
            return
        history = [*history, {"role": "user", "content": text}]
        yield "", history  # show the question and empty the text box
        for updated in self._stream(history, model_key):
            yield gr.skip(), updated

    def _retry(self, history: list[dict], model_key: str | None, event: gr.RetryData):
        index = cast(int, event.index)  # position of the user's message
        yield from self._stream(history[: index + 1], model_key)

    def _undo(self, history: list[dict], event: gr.UndoData):
        index = cast(int, event.index)
        return history[:index], to_message(history[index])["content"]

    def build(self) -> gr.Blocks:
        with gr.Blocks(title="LLM Chat", fill_height=True) as demo:
            with gr.Row(equal_height=True):
                model = gr.Dropdown(label="Model", choices=[], interactive=True, scale=6)
                refresh = gr.Button("🔄 Refresh models", scale=1)
                new_chat = gr.Button("➕ New chat", scale=1)
            status = gr.Markdown()
            chatbot = gr.Chatbot(
                show_label=False,
                scale=1,
                buttons=["copy", "copy_all"],
                placeholder="Choose a model and send a message",
            )
            with gr.Row(equal_height=True):
                text = gr.Textbox(
                    show_label=False, placeholder="Type a message…", autofocus=True, scale=8
                )
                send = gr.Button("Send", variant="primary", scale=1)
                stop = gr.Button("Stop", variant="stop", scale=1)

            demo.load(self._refresh, inputs=model, outputs=model)
            refresh.click(self._refresh, inputs=model, outputs=model)

            sending = gr.on(
                [text.submit, send.click],
                self._send,
                inputs=[text, chatbot, model],
                outputs=[text, chatbot],
            )
            retrying = chatbot.retry(self._retry, inputs=[chatbot, model], outputs=chatbot)
            running: list[Any] = [sending, retrying]

            chatbot.undo(self._undo, inputs=chatbot, outputs=[chatbot, text], cancels=running)
            stop.click(None, cancels=running)
            gr.on([new_chat.click, chatbot.clear], lambda: [], outputs=chatbot, cancels=running)
            # New model = new chat, so local history never goes to a paid API
            model.change(
                self._on_model_change, inputs=model, outputs=[status, chatbot], cancels=running
            )
        return demo