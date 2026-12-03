from agents.base import Agent
from core import rag
from core.notes import save_note
from core.summarizer import summarize


class NoteAgent(Agent):
    name = "notes"

    def run(self, item, provider, model):
        body = summarize(f'{item["title"]}\n\n{item["text"]}', provider, stream=False, model=model)
        content = f'# {item["title"]}\n\nSource: {item["link"]}\n\n{body}'
        path = save_note(content, item["title"])
        try:
            n = rag.index_note(path)
            self.log(f"saved {path.name} ({n} chunks indexed)")
        except Exception as e:
            self.log(f"saved {path.name}, indexing skipped: {e}")
        return path
