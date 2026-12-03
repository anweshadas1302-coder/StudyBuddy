import argparse
import json
import re
import time
from collections import Counter
from math import sqrt
from pathlib import Path

from core.embeddings import embed
from core.llm import chat
from finetune.common import DATA, RESULTS, SYSTEM, read_jsonl


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = sqrt(sum(x * x for x in a)), sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def f1(pred, ref):
    p, r = re.findall(r"\w+", pred.lower()), re.findall(r"\w+", ref.lower())
    same = sum((Counter(p) & Counter(r)).values())
    if not same:
        return 0.0
    prec, rec = same / len(p), same / len(r)
    return 2 * prec * rec / (prec + rec)


def generate(items, provider, model):
    rows, t0 = [], time.time()
    for i, it in enumerate(items, 1):
        try:
            ans = chat(provider, [{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": it["question"]}], model=model)
        except Exception as e:
            print("\nerror:", e)
            ans = ""
        rows.append({"question": it["question"], "reference": it["answer"], "answer": ans.strip()})
        print(f"{i}/{len(items)}", end="\r")
    return rows, (time.time() - t0) / max(1, len(items))


def score(rows):
    refs = embed([r["reference"] for r in rows], "document")
    preds = embed([r["answer"] or "-" for r in rows], "document")
    sims = sorted(cosine(a, b) for a, b in zip(refs, preds))
    f1s = [f1(r["answer"], r["reference"]) for r in rows]
    return {"n": len(rows), "embed_sim": round(mean(sims), 4),
            "embed_median": round(sims[len(sims) // 2], 4), "token_f1": round(mean(f1s), 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="ollama")
    ap.add_argument("--model")
    ap.add_argument("--answers", help="score an existing answers JSON (e.g. from Colab)")
    ap.add_argument("--name")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--test", default=str(DATA / "test.jsonl"))
    a = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)

    if a.answers:
        rows = json.loads(Path(a.answers).read_text(encoding="utf-8"))
        if a.limit:
            rows = rows[: a.limit]
        name, sec = a.name or Path(a.answers).stem, None
    else:
        items = read_jsonl(a.test)
        if not items:
            raise SystemExit("No test set found. Run: python -m finetune.curate")
        if a.limit:
            items = items[: a.limit]
        rows, sec = generate(items, a.provider, a.model)
        name = a.name or f"{a.provider}:{a.model or 'default'}"
        safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", name)
        (RESULTS / f"answers_{safe}.json").write_text(
            json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    stats = score(rows)
    stats["sec_per_answer"] = round(sec, 1) if sec else None
    path = RESULTS / "results.json"
    res = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    res[name] = stats
    path.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({name: stats}, indent=2))


if __name__ == "__main__":
    main()
