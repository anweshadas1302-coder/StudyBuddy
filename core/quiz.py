import random

from core.jsonutil import ask_json
from core.notes import read_note

PROMPT = """Write {n} multiple-choice questions based only on the study notes below.
Return ONLY JSON in exactly this shape:
{"questions": [{"question": "...", "options": ["...", "...", "...", "..."], "answer": 0, "explanation": "..."}]}
Rules: exactly 4 options per question; "answer" is the index (0-3) of the correct option; the explanation is one sentence.

NOTES:
{notes}"""


def build_quiz(note_name, n, provider, model=None):
    text = read_note(note_name)
    if not text:
        return []
    prompt = PROMPT.replace("{n}", str(n)).replace("{notes}", text[:5000])
    data = ask_json(prompt, provider, model)
    items = data.get("questions", []) if isinstance(data, dict) else (data or [])
    quiz = []
    for it in items:
        try:
            opts = [str(o).strip() for o in it["options"]]
            ans = int(it["answer"])
            q = str(it["question"]).strip()
            if len(opts) != 4 or not 0 <= ans < 4 or not q:
                continue
            pairs = list(enumerate(opts))
            random.shuffle(pairs)  # small models love putting the answer first
            quiz.append({
                "question": q,
                "options": [o for _, o in pairs],
                "answer": [i for i, (old, _) in enumerate(pairs) if old == ans][0],
                "explanation": str(it.get("explanation", "")).strip(),
            })
        except Exception:
            continue
    return quiz[:n]
