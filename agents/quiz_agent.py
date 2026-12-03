from datetime import datetime, timedelta

from agents import state
from agents.base import Agent
from agents.config import REVISE_AFTER_DAYS
from core.llm import chat
from core.notes import list_notes, read_note
from core.tools import run_tool


class QuizAgent(Agent):
    name = "quiz"

    def pick_due(self, exclude):
        revised = state.load("revision.json", {})
        cutoff = datetime.now() - timedelta(days=REVISE_AFTER_DAYS)
        cands = []
        for p in reversed(list_notes()):          # oldest first
            if p.name in exclude:
                continue
            last = revised.get(p.name)
            if last and datetime.fromisoformat(last) > cutoff:
                continue
            cands.append((last or "", p.name))
        cands.sort()                               # never revised first, then least recent
        return cands[0][1] if cands else None

    def run(self, exclude, provider, model):
        name = self.pick_due(exclude)
        if not name:
            self.log("nothing due for revision")
            return None
        self.log(f"revision quiz from {name}")
        quiz = run_tool("get_quiz", {"note_name": name, "num_questions": 2}, provider, model)
        revised = state.load("revision.json", {})
        revised[name] = datetime.now().isoformat()
        state.save("revision.json", revised)
        return {"note": name, "quiz": quiz}

    def one_question(self, note_name, provider, model):
        text = read_note(note_name) or ""
        prompt = ("Write ONE short study question that can be answered from these notes. "
                  "Reply with only the question.\n\n" + text[:3000])
        return chat(provider, [{"role": "user", "content": prompt}], model=model).strip()
