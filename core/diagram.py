import html
import re
from datetime import datetime
from pathlib import Path

from core.llm import chat
from core.notes import read_note

DIR = Path(__file__).resolve().parent.parent / "diagrams"

PROMPT = """Turn the study notes below into a Mermaid flowchart showing how the main concepts relate.
Rules:
- First line must be exactly: flowchart TD
- Use 6 to 12 nodes with short ids like A, B, C and labels in square brackets, for example A[Gradient descent]
- Label text may use only letters, numbers and spaces. No parentheses, quotes, colons, commas or slashes.
- Connect nodes with --> and optionally a short edge label like A -->|uses| B
- Output ONLY the Mermaid code. No explanation and no code fences.

NOTES:
"""


def clean(code):
    code = re.sub(r"```(?:mermaid)?", "", code or "").strip()
    low = code.lower()
    for key in ("flowchart", "graph"):
        i = low.find(key)
        if i != -1:
            code = code[i:]
            break
    else:
        code = "flowchart TD\n" + code
    code = re.sub(r"\[([^\]]*)\]",
                  lambda m: "[" + re.sub(r"[()\"':;,/\\]", " ", m.group(1)).strip() + "]", code)
    return "\n".join(l.rstrip() for l in code.splitlines() if l.strip())


def make_diagram(note_name, provider, model=None):
    text = read_note(note_name)
    if not text:
        raise ValueError("Note not found")
    out = chat(provider, [{"role": "user", "content": PROMPT + text[:4000]}], model=model)
    return clean(out)


def diagram_html(code):
    return ("<!doctype html><html><head><meta charset='utf-8'></head>"
            "<body style='margin:0;padding:12px;background:#fff'>"
            f"<pre class='mermaid'>{html.escape(code)}</pre>"
            "<script type='module'>import mermaid from "
            "'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';"
            "mermaid.initialize({startOnLoad:true});</script></body></html>")


def save_diagram(note_name, code):
    DIR.mkdir(exist_ok=True)
    stem = f"{datetime.now():%Y%m%d-%H%M%S}-" + re.sub(r"[^a-z0-9]+", "-", Path(note_name).stem.lower())[:30]
    (DIR / f"{stem}.md").write_text(f"```mermaid\n{code}\n```\n", encoding="utf-8")
    path = DIR / f"{stem}.html"
    path.write_text(diagram_html(code), encoding="utf-8")
    return path
