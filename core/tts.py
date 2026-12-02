import re
import time
from pathlib import Path

AUDIO_DIR = Path(__file__).resolve().parent.parent / "audio"


def clean_for_speech(text: str) -> str:
    text = re.sub(r"[#*_`>]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def text_to_speech(text: str, max_chars: int = 1500):
    """Offline TTS using Windows voices. Returns a .wav path, or None on failure."""
    try:
        try:
            import pythoncom
            pythoncom.CoInitialize()
        except Exception:
            pass
        import pyttsx3

        AUDIO_DIR.mkdir(exist_ok=True)
        path = AUDIO_DIR / f"summary-{int(time.time())}.wav"
        engine = pyttsx3.init()
        engine.save_to_file(clean_for_speech(text)[:max_chars], str(path))
        engine.runAndWait()
        engine.stop()
        return str(path)
    except Exception as e:
        print("TTS failed:", e)
        return None
