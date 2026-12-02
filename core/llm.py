import os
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

def chat(provider: str, messages: list[dict], stream: bool = False):
    cfg = PROVIDERS[provider]
    client = get_client(provider)
    resp = client.chat.completions.create(
        model=cfg["model"], messages=messages, stream=stream
    )
    if not stream:
        return resp.choices[0].message.content
    return (chunk.choices[0].delta.content or "" for chunk in resp if chunk.choices)
