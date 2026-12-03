import json
from pathlib import Path

STATE = Path(__file__).resolve().parent.parent / "state"


def load(name, default):
    try:
        return json.loads((STATE / name).read_text(encoding="utf-8"))
    except Exception:
        return default


def save(name, data):
    STATE.mkdir(exist_ok=True)
    (STATE / name).write_text(json.dumps(data, indent=1), encoding="utf-8")
