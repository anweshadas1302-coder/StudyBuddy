import json

from finetune.common import RESULTS, ROOT


def main():
    data = json.loads((RESULTS / "results.json").read_text(encoding="utf-8"))
    rows = sorted(data.items(), key=lambda kv: kv[1]["embed_sim"], reverse=True)
    lines = ["# Results", "",
             "Closed-book Q&A on a held-out test set (passages never seen in training).", "",
             "| Model | Test Qs | Embedding sim | Token F1 | Sec/answer |", "|---|---|---|---|---|"]
    for name, r in rows:
        lines.append(f'| {name} | {r["n"]} | {r["embed_sim"]:.3f} | {r["token_f1"]:.3f} | '
                     f'{r.get("sec_per_answer") or "-"} |')
    lines += ["", "Embedding sim = cosine similarity (nomic-embed-text) between answer and reference.",
              "Token F1 = word overlap with the reference. Both are crude proxies for quality."]
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
