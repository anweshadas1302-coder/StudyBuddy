import argparse
import json
from pathlib import Path

import requests
from langchain_text_splitters import RecursiveCharacterTextSplitter

from core.notes import list_notes
from core.scraper import fetch_text
from finetune.common import DATA, read_jsonl

RAW = DATA / "qa_raw.jsonl"
SOURCES = Path(__file__).parent / "sources.txt"
splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=100)

PROMPT = """You are helping build a study dataset. Read the passage and write {n} question-answer pairs.
Rules:
- Each question must make sense on its own. Never say "the passage", "the text" or "the article".
- Each answer is 1-3 factual sentences that use only the passage.
- Skip menus, references, edit history and other trivia.
Return ONLY JSON: {{"pairs": [{{"question": "...", "answer": "..."}}]}}

PASSAGE:
{text}"""


def ask_json(prompt, model):
    r = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": model, "stream": False, "format": "json",
            "options": {"temperature": 0.3},
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=600,
    )
    r.raise_for_status()
    return json.loads(r.json()["message"]["content"])


def sample_chunks(text, per_source):
    chunks = splitter.split_text(text)[1:]  # first chunk is mostly page menu
    if not chunks:
        return []
    step = max(1, len(chunks) // per_source)
    return list(enumerate(chunks))[::step][:per_source]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3.2:latest")
    ap.add_argument("--per-source", type=int, default=6)
    ap.add_argument("--pairs", type=int, default=4)
    ap.add_argument("--max-sources", type=int, default=None)
    ap.add_argument("--include-notes", action="store_true")
    a = ap.parse_args()

    DATA.mkdir(exist_ok=True)
    done = {(r["source"], r["chunk"]) for r in read_jsonl(RAW)}
    urls = [u.strip() for u in SOURCES.read_text(encoding="utf-8-sig").splitlines()
            if u.strip() and not u.startswith("#")]
    if a.max_sources:
        urls = urls[: a.max_sources]
    jobs = [(u, None) for u in urls]
    if a.include_notes:
        jobs += [(p.name, p) for p in list_notes()]

    total = 0
    for source, path in jobs:
        try:
            text = path.read_text(encoding="utf-8", errors="ignore") if path else fetch_text(source, 24000)
        except Exception as e:
            print("skip", source, "-", e)
            continue
        text = " ".join(text.split())
        for idx, chunk in sample_chunks(text, a.per_source):
            if (source, idx) in done:
                continue
            try:
                data = ask_json(PROMPT.format(n=a.pairs, text=chunk), a.model)
            except Exception as e:
                print("  chunk failed:", e)
                continue
            pairs = data.get("pairs", []) if isinstance(data, dict) else data
            good = [p for p in pairs if isinstance(p, dict)
                    and isinstance(p.get("question"), str) and isinstance(p.get("answer"), str)]
            with open(RAW, "a", encoding="utf-8") as f:
                for p in good:
                    f.write(json.dumps({"source": source, "chunk": idx,
                                        "question": p["question"], "answer": p["answer"]},
                                       ensure_ascii=False) + "\n")
            total += len(good)
            print(f"{source.split('/')[-1][:40]:40} chunk {idx:>2}: +{len(good)} (total {total})")
    print("Done. Raw pairs in", RAW)


if __name__ == "__main__":
    main()
