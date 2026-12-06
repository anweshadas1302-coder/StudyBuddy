import json
import re


def extract_json(text):
    """Pull the first valid JSON object or list out of a model reply."""
    text = re.sub(r"```(?:json)?", "", text or "")
    starts = [(text.find(o), o, c) for o, c in (("{", "}"), ("[", "]")) if text.find(o) != -1]
    for s, _, c in sorted(starts):
        e = text.rfind(c)
        if e > s:
            try:
                return json.loads(text[s:e + 1])
            except json.JSONDecodeError:
                continue
    return None


def ask_json(prompt, provider, model=None, tries=2):
    from core.llm import chat
    for _ in range(tries):
        out = chat(provider, [{"role": "user", "content": prompt}], model=model)
        data = extract_json(out)
        if data is not None:
            return data
    return None
