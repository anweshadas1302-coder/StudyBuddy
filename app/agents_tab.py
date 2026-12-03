import queue
import threading

import gradio as gr

from agents.planner import PlannerAgent
from core.llm import parse_model


def run_digest(model_choice, n):
    provider, model = parse_model(model_choice)
    q, result = queue.Queue(), {}

    def worker():
        try:
            result["digest"] = PlannerAgent(log=q.put).run(int(n), provider, model)
        except Exception as e:
            q.put(f"ERROR: {e}")
            result["digest"] = ""
        finally:
            q.put(None)

    threading.Thread(target=worker, daemon=True).start()
    lines = []
    while True:
        item = q.get()
        if item is None:
            break
        lines.append(item)
        yield "\n".join(lines), ""
    yield "\n".join(lines), result.get("digest", "")


def build_agents_tab(model_dd):
    with gr.Tab("Daily digest (agents)"):
        gr.Markdown("The Planner runs Scanner, Ranker, Note, RAG, Quiz, Fine-tuned and Messaging agents. "
                    "Takes a few minutes on CPU.")
        n = gr.Slider(1, 5, value=2, step=1, label="New papers to turn into notes")
        btn = gr.Button("Run daily digest", variant="primary")
        log = gr.Textbox(label="Agent log", lines=12, interactive=False)
        digest = gr.Markdown()
        btn.click(run_digest, [model_dd, n], [log, digest])
