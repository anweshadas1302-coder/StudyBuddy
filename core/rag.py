from pathlib import Path

import chromadb
from chromadb.config import Settings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from core.embeddings import embed
from core.llm import chat
from core.notes import list_notes, search_notes

DB_DIR = Path(__file__).resolve().parent.parent / "chroma_db"
_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
_client = None

RAG_SYSTEM = (
    "You are StudyBuddy. Answer the question using ONLY the numbered context passages from the "
    "user's notes. Cite passages like [1] or [2]. If the answer is not in the context, say you "
    "could not find it in the notes. Be concise."
)


def get_collection():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=str(DB_DIR), settings=Settings(anonymized_telemetry=False)
        )
    return _client.get_or_create_collection(
        "notes", embedding_function=None, metadata={"hnsw:space": "cosine"}
    )


def is_indexed(name: str) -> bool:
    return bool(get_collection().get(where={"note": name}, limit=1)["ids"])


def index_note(path) -> int:
    """Chunk one note, embed it, and store it. Replaces any older version."""
    path = Path(path)
    text = path.read_text(encoding="utf-8", errors="ignore").strip()
    col = get_collection()
    col.delete(where={"note": path.name})
    if not text:
        return 0
    chunks = _splitter.split_text(text)
    col.add(
        ids=[f"{path.name}::{i}" for i in range(len(chunks))],
        documents=chunks,
        embeddings=embed(chunks, "document"),
        metadatas=[{"note": path.name, "chunk": i} for i in range(len(chunks))],
    )
    return len(chunks)


def index_all(force: bool = False):
    """Index new notes (or all, if force). Also drops chunks of deleted notes."""
    col = get_collection()
    files = list_notes()
    names = {p.name for p in files}
    stored = {m["note"] for m in (col.get(include=["metadatas"])["metadatas"] or [])}
    for gone in stored - names:
        col.delete(where={"note": gone})
    notes = chunks = 0
    for p in files:
        if force or not is_indexed(p.name):
            chunks += index_note(p)
            notes += 1
    return notes, chunks


def retrieve_vector(query: str, k: int = 4) -> list[dict]:
    col = get_collection()
    total = col.count()
    if total == 0:
        return []
    res = col.query(
        query_embeddings=embed([query], "query"),
        n_results=min(k, total),
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"text": d, "note": m["note"], "distance": dist}
        for d, m, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
    ]


def smart_search(query: str) -> list[dict]:
    """Semantic search for the chat tool; falls back to keyword search if RAG fails."""
    try:
        hits = retrieve(query, 3)
        if hits:
            return [
                {
                    "note": h["note"],
                    "score": round(1 - h["distance"], 3),
                    "snippet": h["text"][:250].replace("\n", " "),
                }
                for h in hits
            ]
    except Exception as e:
        print("Semantic search failed, using keyword search:", e)
    return search_notes(query)


def _clean(content: str) -> str:
    return content.split("\n\n---")[0][:1200]


def rewrite_question(history: list[dict], question: str, provider: str, model: str = None) -> str:
    """Turn a follow-up like 'and its limits?' into a standalone search query."""
    turns = [
        f'{h["role"]}: {_clean(h["content"])}'
        for h in history[-6:]
        if isinstance(h.get("content"), str)
    ]
    if not turns:
        return question
    prompt = (
        "Rewrite the follow-up question as a standalone question using the conversation for context. "
        "Reply with ONLY the rewritten question.\n\nCONVERSATION:\n" + "\n".join(turns) +
        f"\n\nFOLLOW-UP: {question}"
    )
    try:
        out = chat(provider, [{"role": "user", "content": prompt}], model=model).strip().strip('"')
        return out if 0 < len(out) < 300 else question
    except Exception:
        return question


def rag_answer(question: str, history: list[dict], provider: str, model: str = None, k: int = 4):
    standalone = rewrite_question(history, question, provider, model)
    hits = retrieve(standalone, k)
    if not hits:
        yield "I have no indexed notes yet. Summarize an article first, then click **Index notes**."
        return

    context = "\n\n".join(f"[{i + 1}] (from {h['note']})\n{h['text']}" for i, h in enumerate(hits))
    messages = [{"role": "system", "content": RAG_SYSTEM}]
    for h in history[-6:]:
        if isinstance(h.get("content"), str):
            messages.append({"role": h["role"], "content": _clean(h["content"])})
    messages.append({"role": "user", "content": f"CONTEXT:\n{context}\n\nQUESTION: {question}"})

    out = ""
    for piece in chat(provider, messages, stream=True, model=model):
        out += piece
        yield out
    sources = ", ".join(sorted({h["note"] for h in hits}))
    yield out + f"\n\n---\n**Sources:** {sources}\n\n*Searched for: {standalone}*"

MODE = "vector"   # "vector" or "hybrid"


def retrieve(query: str, k: int = 4) -> list[dict]:
    if MODE == "hybrid":
        from core.hybrid import hybrid_retrieve
        return hybrid_retrieve(query, k)
    return retrieve_vector(query, k)