import re

from agents.base import Agent
from agents.config import INTERESTS
from core.llm import chat


class RankerAgent(Agent):
    name = "ranker"

    def __init__(self, log=print, provider="ollama", model=None):
        super().__init__(log)
        self.provider, self.model = provider, model

    def keyword_score(self, it):
        text = (it["title"] + " " + it["text"]).lower()
        return sum(text.count(w.lower()) for w in INTERESTS)

    def llm_score(self, it):
        prompt = (f"Interests: {', '.join(INTERESTS)}\n\nPaper title: {it['title']}\n"
                  f"Abstract: {it['text'][:700]}\n\nOn a scale of 0-10, how relevant is this paper "
                  "to someone with these interests? Reply with ONLY a number.")
        try:
            out = chat(self.provider, [{"role": "user", "content": prompt}], model=self.model)
            m = re.search(r"\d+(\.\d+)?", out)
            return min(10.0, float(m.group())) if m else None
        except Exception as e:
            self.log(f"rating failed: {e}")
            return None

    def run(self, items, top_n):
        pool = sorted(items, key=self.keyword_score, reverse=True)[:8]
        scored = []
        for it in pool:
            kw = self.keyword_score(it)
            s = (self.llm_score(it) or 0) + 0.3 * min(kw, 5)
            self.log(f"{s:4.1f}  {it['title'][:70]}")
            scored.append((s, it))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [it for _, it in scored[:top_n]]
