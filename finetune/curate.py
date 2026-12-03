import random
import re

from finetune.common import DATA, read_jsonl, write_jsonl

BAD = ("the text", "the passage", "the article", "according to", "this passage", "the author")


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def ok(r):
    q, a = r["question"].strip(), r["answer"].strip()
    if not (15 <= len(q) <= 220 and q.endswith("?")):
        return False
    if not (30 <= len(a) <= 600):
        return False
    low = (q + " " + a).lower()
    return not any(b in low for b in BAD)


def main():
    rows = read_jsonl(DATA / "qa_raw.jsonl")
    seen, clean = set(), []
    for r in rows:
        if not ok(r):
            continue
        k = norm(r["question"])
        if k in seen:
            continue
        seen.add(k)
        clean.append({"question": r["question"].strip(), "answer": r["answer"].strip(),
                      "source": r["source"], "chunk": r["chunk"]})

    # Split by chunk so test questions come from passages the model never trained on
    groups = sorted({f'{r["source"]}#{r["chunk"]}' for r in clean})
    random.Random(42).shuffle(groups)
    k = max(1, len(groups) // 10)
    test_g, val_g = set(groups[:k]), set(groups[k:2 * k])
    split = {"train": [], "val": [], "test": []}
    for r in clean:
        g = f'{r["source"]}#{r["chunk"]}'
        split["test" if g in test_g else "val" if g in val_g else "train"].append(r)

    for name, items in split.items():
        write_jsonl(DATA / f"{name}.jsonl", items)
    print(f"raw {len(rows)} -> kept {len(clean)} | train {len(split['train'])}, "
          f"val {len(split['val'])}, test {len(split['test'])}")
    if len(split["train"]) < 100:
        print("Warning: fewer than 100 training pairs. Run make_dataset again for more.")


if __name__ == "__main__":
    main()
