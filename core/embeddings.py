import requests

OLLAMA_URL = "http://localhost:11434/api/embed"
EMBED_MODEL = "nomic-embed-text"


def embed(texts: list[str], kind: str = "document") -> list[list[float]]:
    """Embed texts with Ollama. nomic-embed-text works best with task prefixes."""
    prefix = "search_query: " if kind == "query" else "search_document: "
    out = []
    for i in range(0, len(texts), 16):
        batch = [prefix + t for t in texts[i:i + 16]]
        try:
            r = requests.post(OLLAMA_URL, json={"model": EMBED_MODEL, "input": batch}, timeout=300)
        except requests.ConnectionError:
            raise RuntimeError("Cannot reach Ollama. Open it from the Start menu and try again.")
        if r.status_code == 404:
            raise RuntimeError(f"Embedding model missing. Run: ollama pull {EMBED_MODEL}")
        r.raise_for_status()
        out.extend(r.json()["embeddings"])
    return out
