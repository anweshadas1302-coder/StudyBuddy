import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from core import rag
from core.hybrid import hybrid_retrieve

QUESTIONS = [
    ("What is the learning rate in gradient descent?", "gradient"),
    ("How does backpropagation compute gradients?", "backprop"),
    ("What does the encoder do in an autoencoder?", "autoencoder"),
    ("What is BERT pre-trained on?", "bert"),
    ("What is self-attention?", "attention"),
    ("How does the transformer use multi-head attention?", "transformer"),
    ("What is masked language modeling?", "bert"),
    ("What is the chain rule used for in training neural networks?", "backprop"),
]


def score(fn):
    h1 = h3 = 0
    for q, key in QUESTIONS:
        notes = [h["note"].lower() for h in fn(q, 3)]
        h1 += bool(notes) and key in notes[0]
        h3 += any(key in n for n in notes)
    return h1, h3


n = len(QUESTIONS)
rows = [("vector", score(rag.retrieve_vector)), ("hybrid", score(hybrid_retrieve))]
lines = ["# Retrieval comparison", "", f"{n} questions. Hit = the right note appears in the top results.", "",
         "| Method | Hit@1 | Hit@3 |", "|---|---|---|"]
lines += [f"| {m} | {a}/{n} | {b}/{n} |" for m, (a, b) in rows]
Path("docs").mkdir(exist_ok=True)
Path("docs/RETRIEVAL.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
