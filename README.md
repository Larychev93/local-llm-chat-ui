# Local LLM Chat

A small chat app for talking to **free local models** (through [Ollama](https://ollama.com)) and **paid models** (OpenAI GPT and Anthropic Claude) from one browser page. Built with Python and [Gradio](https://www.gradio.app).

## Features

- One dropdown for all models, marked 🆓 Free or 💰 Paid
- Finds your downloaded Ollama models automatically
- Streams answers as they are generated
- Stop, retry, undo, copy and new chat controls
- Starts on a free model when one is available
- Switching models starts a new chat, so a local conversation is never sent to a paid API

## Quick start

You need Python 3.10+ (developed on 3.13) and [Ollama](#1-install-ollama-free-local-models). API keys are optional.

```bash
git clone https://github.com/Larychev93/local-llm-chat-ui.git
cd local-llm-chat-ui

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

ollama pull llama3.2:3b          # download a first free model
python main.py
```

The app opens in your browser, usually at http://127.0.0.1:7860. Only your computer can reach it.

## Setup

### 1. Install Ollama (free, local models)

| System | How to install |
|---|---|
| macOS | Download the app from https://ollama.com/download, or run `brew install ollama` |
| Windows | Download the installer from https://ollama.com/download |
| Linux | `curl -fsSL https://ollama.com/install.sh \| sh` |

Ollama must be running while you chat. Open the desktop app, or run this in a separate terminal:

```bash
ollama serve
```

Check that it responds:

```bash
ollama list
```

### 2. Download models

Models that work well as a first choice:

| Model | Download | Good for |
|---|---|---|
| `llama3.2:1b` | 1.3 GB | Older or low-memory computers |
| `llama3.2:3b` | 2.0 GB | Fast everyday chat |
| `gemma3:4b` | 3.3 GB | Better answers, still small |
| `qwen3:8b` | 5.2 GB | Stronger answers, needs about 8 GB of free memory |

```bash
ollama pull gemma3:4b     # download a model
ollama list               # show downloaded models
ollama rm gemma3:4b       # delete a model to free disk space
```

Browse more at https://ollama.com/library. After downloading a model, click **Refresh models** in the app.

> The app shows everything from `ollama list`. Embedding models such as `nomic-embed-text` appear too, but they cannot chat.

### 3. Add API keys (optional, paid models)

Without keys, the app shows only local models. Add one key or both.

| Provider | Create a key | Variable |
|---|---|---|
| OpenAI | https://platform.openai.com/api-keys | `OPENAI_API_KEY` |
| Anthropic | https://platform.claude.com/settings/keys | `ANTHROPIC_KEY` |

API usage is billed separately from ChatGPT and Claude subscriptions, so you may need to add credit first.

Create a file named `.env` in the project folder:

```dotenv
# Paid providers (optional)
OPENAI_API_KEY=your-openai-key
ANTHROPIC_KEY=your-anthropic-key

# Models shown in the dropdown, separated by commas (optional)
OPENAI_MODELS=gpt-6-luna,gpt-6.2-sol
ANTHROPIC_MODELS=claude-haiku-5-5,claude-sonnet-5-6,claude-opus-5-6
```

Restart the app after changing `.env`.

**Keep your keys safe**

- Never commit `.env`. It is already in `.gitignore`.
- Never paste keys into code, screenshots or chats.
- If a key leaks, delete it in the provider's console and create a new one.
- Set a spending limit in the provider's console.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | – | Turns on GPT models |
| `OPENAI_MODELS` | `gpt-6-luna` | GPT models to show |
| `ANTHROPIC_KEY` | – | Turns on Claude models |
| `ANTHROPIC_MODELS` | `claude-haiku-5-5` | Claude models to show |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Ollama address, if it is not the default |

## Privacy and cost

- **🆓 Free models** run through your Ollama, and messages stay on your computer. The exceptions are Ollama's cloud models and an `OLLAMA_HOST` that points to another machine.
- **💰 Paid models** send the whole current chat to OpenAI or Anthropic with every message, so long chats cost more. Click **New chat** to start fresh.
- Chats are not saved. Reloading the page clears the conversation.

## Project structure

```
main.py                      # entry point: loads .env, creates providers, starts the UI
chat_ui.py                   # ChatUI: Gradio layout and events
registry.py                  # ModelRegistry: merges model lists, routes messages
providers/
  base.py                    # LLMProvider, ModelInfo, Message, ProviderError
  ollama_provider.py         # local models
  openai_provider.py         # GPT
  anthropic_provider.py      # Claude
```

```
ChatUI → ModelRegistry → LLMProvider
                         ├── OllamaProvider
                         ├── OpenAIProvider
                         └── AnthropicProvider
```

### Add another provider

1. Create a class in `providers/` that extends `LLMProvider`.
2. Set `name` and `is_paid`.
3. Implement `model_names()` and `respond()`, which yields text chunks.
4. Convert the library's errors to `ProviderError`, so the UI can show them.
5. Add it to `build_providers()` in `main.py`.

## Troubleshooting

| Problem | Solution |
|---|---|
| "Ollama is not reachable" | Open the Ollama app or run `ollama serve`, then click **Refresh models** |
| No free models in the list | Run `ollama pull llama3.2:3b`, then click **Refresh models** |
| No paid models in the list | Check the variable names in `.env`, then restart the app |
| 401 or "invalid key" error | The key is wrong or deleted. Create a new one |
| Quota or credit error | Add credit in the provider's console |
| Model not found | Check the names in `OPENAI_MODELS` or `ANTHROPIC_MODELS` |
| Local answers are very slow | Try a smaller model, such as `llama3.2:1b` |
| Long Claude answer is cut off | Raise `max_tokens` in `anthropic_provider.py` (default 8192) |