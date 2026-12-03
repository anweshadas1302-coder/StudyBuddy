import gradio as gr

from core.code_helper import TASKS, helper_stream
from core.llm import available_models, parse_model


def run(code, task, target, model_choice):
    if not code or not code.strip():
        yield "Paste some code first."
        return
    provider, model = parse_model(model_choice)
    out = ""
    try:
        for piece in helper_stream(code, task, target, provider, model):
            out += piece
            yield out
    except Exception as e:
        yield f"Error: {e}\n\nIs Ollama running?"


def build_code_tab():
    models = available_models()
    default = next((m for m in models if "coder" in m), models[0])
    with gr.Tab("Code helper"):
        model = gr.Dropdown(models, value=default, label="Model (a coder model works best)")
        with gr.Row():
            task = gr.Dropdown(list(TASKS), value="Explain", label="Task", scale=2)
            target = gr.Textbox(label="Target language (for Convert)", value="JavaScript", scale=1)
        code = gr.Code(label="Your code", lines=12)
        btn = gr.Button("Run", variant="primary")
        out = gr.Markdown()
        btn.click(run, [code, task, target, model], out)
