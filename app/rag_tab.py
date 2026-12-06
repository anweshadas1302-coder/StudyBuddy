import gradio as gr

from core import rag
from core.llm import parse_model
from core.viz import knowledge_map


def safe_index(path):
    """Called after a summary is saved. Never breaks the summarize flow."""
    try:
        rag.index_note(path)
    except Exception as e:
        print("Indexing skipped:", e)


def index_notes(force):
    try:
        n, c = rag.index_all(force=bool(force))
        total = rag.get_collection().count()
        return f"Indexed {n} note(s) ({c} new chunks). Total chunks in database: {total}"
    except Exception as e:
        return f"Error: {e}"


def rag_chat_fn(message, history, model_choice, hybrid=False):
    provider, model = parse_model(model_choice)
    rag.MODE = "hybrid" if hybrid else "vector"
    try:
        if rag.get_collection().count() == 0:
            rag.index_all()
        yield from rag.rag_answer(message, history, provider, model)
    except Exception as e:
        yield f"Error: {e}"


def draw_map():
    try:
        return knowledge_map()
    except Exception as e:
        return None, f"Error: {e}"


def build_rag_tab(model_dd):
    with gr.Tab("Ask Notes (RAG)"):
        with gr.Row():
            force_cb = gr.Checkbox(label="Re-index everything", value=False, scale=1)
            index_btn = gr.Button("Index notes", variant="primary", scale=1)
        index_status = gr.Markdown()
        index_btn.click(index_notes, force_cb, index_status)
        hybrid_cb = gr.Checkbox(label="Hybrid search (keyword + vector)", value=True)
        gr.ChatInterface(
            fn=rag_chat_fn,
            type="messages",
            additional_inputs=[model_dd, hybrid_cb],
            examples=[["What are the key ideas in my notes?"], ["Summarize what I know about attention"]],
        )

    with gr.Tab("Knowledge map"):
        map_btn = gr.Button("Draw map", variant="primary")
        map_status = gr.Markdown()
        map_plot = gr.Plot()
        map_btn.click(draw_map, outputs=[map_plot, map_status])
