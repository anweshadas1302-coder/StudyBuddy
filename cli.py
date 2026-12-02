import argparse
from core.scraper import fetch_text
from core.summarizer import summarize
from core.notes import save_note

parser = argparse.ArgumentParser()
parser.add_argument("url")
parser.add_argument("--provider", default="ollama", choices=["ollama", "openai", "claude", "gemini"])
args = parser.parse_args()

text = fetch_text(args.url)
out = ""
for piece in summarize(text, args.provider, stream=True):
    out += piece
    print(piece, end="", flush=True)
print()

path = save_note(out, args.url.rstrip("/").split("/")[-1])
print(f"Saved to {path}")
