import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Keep Gradio's temp files on D instead of C
os.environ.setdefault("GRADIO_TEMP_DIR", str(ROOT / "tmp"))
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

from app.ui import demo
from core.tts import AUDIO_DIR

if __name__ == "__main__":
    AUDIO_DIR.mkdir(exist_ok=True)
    demo.launch(inbrowser=True, allowed_paths=[str(AUDIO_DIR)])
