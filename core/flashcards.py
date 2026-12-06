import json
import random
import uuid
from datetime import date, timedelta
from pathlib import Path

from core.jsonutil import ask_json
from core.notes import read_note

FILE = Path(__file__).resolve().parent.parent / "state" / "cards.json"

PROMPT = """Write {n} study flashcards based only on the notes below.
Return ONLY JSON in exactly this shape:
{"cards": [{"front": "a short question or term", "back": "a 1-2 sentence answer"}]}

NOTES:
{notes}"""


def _load():
    try:
        return json.loads(FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def _save(cards):
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(cards, indent=1, ensure_ascii=False), encoding="utf-8")


def make_cards(note_name, n, provider, model=None):
    text = read_note(note_name)
    if not text:
        return 0
    data = ask_json(PROMPT.replace("{n}", str(n)).replace("{notes}", text[:5000]), provider, model)
    items = data.get("cards", []) if isinstance(data, dict) else (data or [])
    cards = _load()
    have = {c["front"].lower() for c in cards if c["note"] == note_name}
    added = 0
    for it in items:
        if not isinstance(it, dict):
            continue
        front, back = str(it.get("front", "")).strip(), str(it.get("back", "")).strip()
        if not front or not back or front.lower() in have:
            continue
        cards.append({"id": uuid.uuid4().hex[:8], "note": note_name, "front": front, "back": back,
                      "due": date.today().isoformat(), "interval": 0, "ease": 2.5})
        have.add(front.lower())
        added += 1
    _save(cards)
    return added


def get(card_id):
    return next((c for c in _load() if c["id"] == card_id), None)


def next_due():
    today = date.today().isoformat()
    due = [c for c in _load() if c["due"] <= today]
    if not due:
        return None
    due.sort(key=lambda c: (c["due"], random.random()))
    return due[0]


def stats():
    cards = _load()
    today = date.today().isoformat()
    return {"total": len(cards), "due": sum(1 for c in cards if c["due"] <= today)}


def grade(card_id, g):
    """Simple spaced repetition: again = see it today, good = longer gap, easy = much longer gap."""
    cards = _load()
    for c in cards:
        if c["id"] != card_id:
            continue
        if g == "again":
            c["interval"], c["ease"] = 0, max(1.3, c["ease"] - 0.2)
        elif g == "good":
            c["interval"] = 1 if c["interval"] == 0 else max(c["interval"] + 1, round(c["interval"] * c["ease"]))
        else:
            c["interval"] = 3 if c["interval"] == 0 else round(c["interval"] * c["ease"] * 1.5)
            c["ease"] += 0.1
        c["due"] = (date.today() + timedelta(days=c["interval"])).isoformat()
    _save(cards)
