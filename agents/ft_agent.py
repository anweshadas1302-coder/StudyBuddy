import os

from agents.base import Agent
from core.llm import chat
from finetune.common import SYSTEM


class FineTunedAgent(Agent):
    name = "ft-model"

    @property
    def enabled(self):
        return bool(os.getenv("FT_MODEL"))

    def answer(self, question):
        return chat("ollama", [{"role": "system", "content": SYSTEM},
                               {"role": "user", "content": question}],
                    model=os.getenv("FT_MODEL")).strip()
