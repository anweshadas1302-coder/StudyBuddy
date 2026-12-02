import requests
from bs4 import BeautifulSoup

def fetch_text(url: str, max_chars: int = 8000) -> str:
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()
    return soup.get_text("\n", strip=True)[:max_chars]
