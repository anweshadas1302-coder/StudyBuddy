import os
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

PROVIDERS = {
    "ollama": {"base_url": "http://localhost:11434/v1", "key_env": None, "model": "llama3.2:1b"},
    "openai": {"base_url": None, "key_env": "OPENAI_API_KEY", "model": "gpt-4o-mini"},
    "claude": {"base_url": "https://api.anthropic.com/v1/", "key_env": "ANTHROPIC_API_KEY", "model": "claude-haiku-5-5"},
    "gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai/", "key_env": "GOOGLE_API_KEY", "model": "gemini-2.0-flash"},
}


def get_client(provider: str) -> OpenAI:
    cfg = PROVIDERS[provider]
    api_key = os.getenv(cfg["key_env"]) if cfg["key_env"] else "ollama"
    return OpenAI(api_key=api_key, base_url=cfg["base_url"])


def ollama_models() -> list[str]:
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=2)
        return [m["name"] for m in r.json().get("models", []) if "embed" not in m["name"]]
    except Exception:
        return []


def available_models() -> list[str]:
    """Returns 'provider:model' strings for the dropdown."""
    models = [f"ollama:{name}" for name in ollama_models()]
    for provider, cfg in PROVIDERS.items():
        if cfg["key_env"] and os.getenv(cfg["key_env"]):
            models.append(f"{provider}:{cfg['model']}")
    return models or ["ollama:llama3.2:1b"]


def parse_model(choice: str):
    provider, model = choice.split(":", 1)
    return provider, model


def chat(provider: str, messages: list[dict], stream: bool = False, model: str = None):
    cfg = PROVIDERS[provider]
    client = get_client(provider)
    resp = client.chat.completions.create(
        model=model or cfg["model"], messages=messages, stream=stream
    )
    if not stream:
        return resp.choices[0].message.content
    return (chunk.choices[0].delta.content or "" for chunk in resp if chunk.choices)


def chat_message(provider: str, messages: list[dict], model: str = None, tools: list = None):
    """Non-streaming call that returns the full message object (needed for tool calls)."""
    cfg = PROVIDERS[provider]
    client = get_client(provider)
    kwargs = {"model": model or cfg["model"], "messages": messages}
    if tools:
        kwargs["tools"] = tools
    return client.chat.completions.create(**kwargs).choices[0].message
