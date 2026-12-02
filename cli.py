import argparse
from core.scraper import fetch_text
from core.summarizer import summarize

parser = argparse.ArgumentParser()
parser.add_argument("url")
parser.add_argument("--provider", default="ollama", choices=["ollama", "openai", "claude", "gemini"])
args = parser.parse_args()

text = fetch_text(args.url)
for piece in summarize(text, args.provider, stream=True):
    print(piece, end="", flush=True)
print()
