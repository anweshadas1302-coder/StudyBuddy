from datetime import datetime

from agents.base import Agent
from agents.ft_agent import FineTunedAgent
from agents.messenger import MessagingAgent
from agents.note_agent import NoteAgent
from agents.quiz_agent import QuizAgent
from agents.ranker import RankerAgent
from agents.rag_agent import RagAgent
from agents.scanner import ScannerAgent


def tldr(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    for i, l in enumerate(lines):
        if "tl;dr" in l.lower():
            after = l.split(":", 1)[1].strip(" *") if ":" in l else ""
            return (after or (lines[i + 1] if i + 1 < len(lines) else ""))[:240]
    return " ".join(lines[2:4])[:240]


class PlannerAgent(Agent):
    name = "planner"

    def run(self, n=3, provider="ollama", model=None):
        self.log("Plan: scan feeds > rank > write notes > link old notes > revision quiz > send digest")
        scanner = ScannerAgent(self._log)
        notes_agent, rag_agent = NoteAgent(self._log), RagAgent(self._log)
        quizzer, ft = QuizAgent(self._log), FineTunedAgent(self._log)

        new = []
        items = scanner.run()
        if items:
            for it in RankerAgent(self._log, provider, model).run(items, n):
                self.log(f"writing notes: {it['title'][:70]}")
                try:
                    path = notes_agent.run(it, provider, model)
                    new.append({"item": it, "note": path.name,
                                "tldr": tldr(path.read_text(encoding="utf-8")),
                                "related": rag_agent.related(it, path.name)})
                except Exception as e:
                    self.log(f"failed: {e}")
            scanner.mark_seen([i["link"] for i in items])
        else:
            self.log("nothing new from the feeds")

        quiz = None
        try:
            quiz = quizzer.run({x["note"] for x in new}, provider, model)
        except Exception as e:
            self.log(f"quiz failed: {e}")

        qotd = None
        if quiz and ft.enabled:
            try:
                q = quizzer.one_question(quiz["note"], provider, model)
                qotd = {"question": q, "answer": ft.answer(q)}
            except Exception as e:
                self.log(f"fine-tuned model skipped: {e}")

        digest = self._compose(new, quiz, qotd)
        MessagingAgent(self._log).send("StudyBuddy digest", digest)
        return digest

    def _compose(self, new, quiz, qotd):
        out = [f"# StudyBuddy digest, {datetime.now():%d %b %Y}", "", "## New notes"]
        if new:
            for x in new:
                out.append(f"- **{x['item']['title']}**  \n  {x['tldr']}  \n  {x['item']['link']}")
                if x["related"]:
                    out.append("  Related notes: " + ", ".join(x["related"]))
        else:
            out.append("Nothing new today.")
        out += ["", "## Revise today"]
        out.append(f"From `{quiz['note']}`:\n\n{quiz['quiz']}" if quiz else "Nothing due for revision yet.")
        if qotd:
            out += ["", "## Question of the day (fine-tuned model)",
                    f"**Q:** {qotd['question']}", "", f"**A:** {qotd['answer']}"]
        return "\n".join(out)
