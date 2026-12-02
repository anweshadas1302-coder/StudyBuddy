import re
from datetime import datetime
from pathlib import Path

NOTES_DIR = Path(__file__).resolve().parent.parent / "notes"


def save_note(content: str, title: str = "note") -> Path:
    NOTES_DIR.mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40] or "note"
    path = NOTES_DIR / f"{datetime.now():%Y%m%d-%H%M%S}-{slug}.md"
    path.write_text(content, encoding="utf-8")
    return path


def list_notes() -> list[Path]:
    if not NOTES_DIR.exists():
        return []
    return sorted(NOTES_DIR.glob("*.md"), reverse=True)


def read_note(name: str):
    """Find a note by exact file name or partial match. Returns text or None."""
    name = Path(name).name
    for p in list_notes():
        if p.name == name or name.lower() in p.name.lower():
            return p.read_text(encoding="utf-8", errors="ignore")
    return None


def search_notes(query: str, max_results: int = 3) -> list[dict]:
    """Simple keyword search. Phase 3 replaces this with embeddings (RAG)."""
    words = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 2]
    results = []
    for p in list_notes():
        text = p.read_text(encoding="utf-8", errors="ignore")
        low = text.lower()
        score = sum(low.count(w) for w in words)
        if score:
            idx = min(low.find(w) for w in words if w in low)
            snippet = text[max(0, idx - 80): idx + 200].replace("\n", " ")
            results.append({"note": p.name, "score": score, "snippet": snippet})
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:max_results]
