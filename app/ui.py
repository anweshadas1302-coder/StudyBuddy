from pathlib import Path

import gradio as gr

from core.llm import available_models, parse_model, chat, chat_message
from core.notes import save_note, list_notes, read_note
from core.scraper import fetch_text
from core.summarizer import summarize
from core.tools import TOOLS, run_tool
from core.tts import text_to_speech
from core.pdfreader import read_pdf
from app.rag_tab import build_rag_tab, safe_index
from app.agents_tab import build_agents_tab
from app.code_tab import build_code_tab
from app.study_tab import build_study_tabs

CHAT_SYSTEM = (
    "You are StudyBuddy, a friendly study assistant. "
    "When the user asks about their saved notes, call search_notes or list_notes. "
    "When they ask for a quiz, call get_quiz. Otherwise answer directly and concisely."
)

OLLAMA_HINT = "\n\nIs Ollama running? Open it from the Start menu and try again."


def note_choices():
    return [p.name for p in list_notes()]


def refresh_models():
    models = available_models()
    return gr.update(choices=models, value=models[0])


def refresh_notes():
    return gr.update(choices=note_choices())


# ---------- Summarize tab ----------
def do_summarize(url, file, text, model_choice, make_audio):
    provider, model = parse_model(model_choice)
    try:
        if url and url.strip():
            source = fetch_text(url.strip())
            title = url.strip().rstrip("/").split("/")[-1]
        elif file:
            if str(file).lower().endswith(".pdf"):
                source, used, total = read_pdf(file)
                yield f"Read {used} of {total} page(s) of the PDF...", None, ""
            else:
                source = Path(file).read_text(encoding="utf-8", errors="ignore")[:8000]
            title = Path(file).stem
        elif text and text.strip():
            source = text.strip()[:8000]
            title = "pasted-text"
        else:
            yield "Give me a URL, a file, or some text first.", None, ""
            return

        out = ""
        for piece in summarize(source, provider, stream=True, model=model):
            out += piece
            yield out, None, "Writing notes..."

        path = save_note(out, title)
        safe_index(path)
        audio = text_to_speech(out) if make_audio else None
        yield out, audio, f"Saved as {path.name}"
    except Exception as e:
        yield f"Error: {e}{OLLAMA_HINT}", None, ""


# ---------- Chat tab ----------
def chat_fn(message, history, model_choice, use_tools):
    provider, model = parse_model(model_choice)
    messages = [{"role": "system", "content": CHAT_SYSTEM}]
    for h in history:
        if isinstance(h.get("content"), str):
            messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": message})

    prefix = ""
    try:
        if use_tools:
            try:
                for _ in range(3):
                    msg = chat_message(provider, messages, model=model, tools=TOOLS)
                    if not msg.tool_calls:
                        yield prefix + (msg.content or "")
                        return
                    messages.append({
                        "role": "assistant",
                        "content": msg.content or "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                            }
                            for tc in msg.tool_calls
                        ],
                    })
                    for tc in msg.tool_calls:
                        prefix += f"[used tool: {tc.function.name}]\n\n"
                        yield prefix + "..."
                        result = run_tool(tc.function.name, tc.function.arguments, provider, model)
                        messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
            except Exception:
                # Model may not support tools: fall back to plain chat below
                prefix = ""
                messages = [m for m in messages if m["role"] in ("system", "user", "assistant") and "tool_calls" not in m]

        partial = prefix
        for piece in chat(provider, messages, stream=True, model=model):
            partial += piece
            yield partial
    except Exception as e:
        yield f"Error: {e}{OLLAMA_HINT}"


# ---------- Notes & Quiz tab ----------
def show_note(name):
    return (read_note(name) or "") if name else ""


def make_quiz(name, n, model_choice):
    if not name:
        return "Pick a note first."
    provider, model = parse_model(model_choice)
    try:
        return run_tool("get_quiz", {"note_name": name, "num_questions": int(n)}, provider, model)
    except Exception as e:
        return f"Error: {e}{OLLAMA_HINT}"


def read_aloud(name):
    text = read_note(name) if name else None
    return text_to_speech(text) if text else None


# ---------- UI ----------
with gr.Blocks(title="StudyBuddy") as demo:
    gr.Markdown("# StudyBuddy\nYour personal AI study assistant")

    models = available_models()
    with gr.Row():
        model_dd = gr.Dropdown(choices=models, value=models[0], label="Model", scale=4)
        refresh_btn = gr.Button("Refresh models", scale=1)
    refresh_btn.click(refresh_models, outputs=model_dd)

    with gr.Tab("Summarize"):
        url = gr.Textbox(label="Article URL", placeholder="https://...")
        file = gr.File(label="...or upload a .txt, .md or .pdf file", file_types=[".txt", ".md", ".pdf"], type="filepath")
        text = gr.Textbox(label="...or paste text", lines=4)
        audio_cb = gr.Checkbox(label="Also create an audio summary", value=False)
        sum_btn = gr.Button("Summarize", variant="primary")
        status = gr.Markdown()
        sum_out = gr.Markdown()
        sum_audio = gr.Audio(label="Audio summary", type="filepath")
        sum_btn.click(do_summarize, [url, file, text, model_dd, audio_cb], [sum_out, sum_audio, status])

    with gr.Tab("Chat"):
        tools_cb = gr.Checkbox(
            label="Let the model use tools (search notes, list notes, make quizzes)", value=True
        )
        gr.ChatInterface(
            fn=chat_fn,
            type="messages",
            additional_inputs=[model_dd, tools_cb],
            examples=[
                ["What notes do I have?"],
                ["Search my notes for attention"],
                ["Explain what a transformer is in 3 sentences"],
            ],
        )

    build_agents_tab(model_dd)
    build_code_tab()
    build_study_tabs(model_dd)

    build_rag_tab(model_dd)

    with gr.Tab("Notes & Quiz") as notes_tab:
        with gr.Row():
            notes_dd = gr.Dropdown(choices=note_choices(), label="Saved notes", scale=4)
            notes_refresh = gr.Button("Refresh", scale=1)
        note_view = gr.Markdown()
        with gr.Row():
            n_q = gr.Slider(1, 10, value=3, step=1, label="Questions")
            quiz_btn = gr.Button("Make quiz", variant="primary")
            speak_btn = gr.Button("Read aloud")
        quiz_out = gr.Markdown()
        note_audio = gr.Audio(label="Audio", type="filepath")

        notes_refresh.click(refresh_notes, outputs=notes_dd)
        notes_tab.select(refresh_notes, outputs=notes_dd)
        notes_dd.change(show_note, notes_dd, note_view)
        quiz_btn.click(make_quiz, [notes_dd, n_q, model_dd], quiz_out)
        speak_btn.click(read_aloud, notes_dd, note_audio)
