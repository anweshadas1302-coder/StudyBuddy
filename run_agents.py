import argparse
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from agents.planner import PlannerAgent
from core.llm import parse_model

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=3, help="how many new papers to turn into notes")
ap.add_argument("--model", default="ollama:llama3.2:latest")
a = ap.parse_args()

provider, model = parse_model(a.model)
digest = PlannerAgent().run(a.n, provider, model)
print("\n" + digest)
