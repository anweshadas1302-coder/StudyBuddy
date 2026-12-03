from agents.base import Agent
from core import rag


class RagAgent(Agent):
    name = "rag"

    def related(self, item, exclude_note):
        try:
            hits = rag.retrieve(item["title"] + ". " + item["text"][:300], 6)
        except Exception as e:
            self.log(f"retrieval failed: {e}")
            return []
        limit = getattr(rag, "MAX_DISTANCE", 0.6)
        names = []
        for h in hits:
            if h["distance"] < limit and h["note"] != exclude_note and h["note"] not in names:
                names.append(h["note"])
        return names[:3]
