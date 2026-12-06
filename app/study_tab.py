import html

import gradio as gr

from core import flashcards as fc
from core.diagram import diagram_html, make_diagram, save_diagram
from core.llm import parse_model
from core.notes import list_notes
from core.quiz import build_quiz

MAXQ = 5
HINT = "\n\nIs Ollama running? Open it from the Start menu and try again."


def names():
    return [p.name for p in list_notes()]


def refresh():
    return gr.update(choices=names())


# ---------- Interactive quiz ----------
def gen_quiz(name, n, model_choice):
    hidden = [gr.update(visible=False, value=None)] * MAXQ
    if not name:
        return [[], "Pick a note first."] + hidden
    provider, model = parse_model(model_choice)
    try:
        quiz = build_quiz(name, int(n), provider, model)
    except Exception as e:
        return [[], f"Error: {e}{HINT}"] + hidden
    if not quiz:
        return [[], "The model did not return a usable quiz. Click again, or choose llama3.2:latest (3b)."] + hidden
    ups = []
    for i in range(MAXQ):
        if i < len(quiz):
            ups.append(gr.update(visible=True, label=f"{i + 1}. {quiz[i]['question']}",
                                 choices=quiz[i]["options"], value=None))
        else:
            ups.append(gr.update(visible=False, value=None))
    return [quiz, f"{len(quiz)} question(s) ready. Pick your answers, then click Check answers."] + ups


def check(quiz, *answers):
    if not quiz:
        return "Generate a quiz first."
    score, lines = 0, []
    for i, q in enumerate(quiz):
        pick = answers[i] if i < len(answers) else None
        ok = pick == q["answer"]
        score += int(ok)
        line = f"**{i + 1}. {'Correct' if ok else 'Wrong'}.** Answer: {q['options'][q['answer']]}"
        if not ok:
            line += f" (you picked: {q['options'][pick] if isinstance(pick, int) else 'nothing'})"
        lines.append(line + (f"  \n{q['explanation']}" if q["explanation"] else ""))
    return f"### Score: {score}/{len(quiz)}\n\n" + "\n\n".join(lines)


# ---------- Flashcards ----------
def stats_text():
    s = fc.stats()
    return f"Cards: {s['total']} | Due today: {s['due']}"


def make_cards_ui(name, n, model_choice):
    if not name:
        return "Pick a note first.", stats_text()
    provider, model = parse_model(model_choice)
    try:
        added = fc.make_cards(name, int(n), provider, model)
    except Exception as e:
        return f"Error: {e}{HINT}", stats_text()
    msg = f"Added {added} new card(s)." if added else "No new cards were made. Try again or use the 3b model."
    return msg, stats_text()


def next_card():
    c = fc.next_due()
    if not c:
        return None, "**No cards due. Make cards from a note, or come back tomorrow.**", "", stats_text()
    return c["id"], f"### {c['front']}", "", stats_text()


def show_answer(cid):
    c = fc.get(cid) if cid else None
    return f"**{c['back']}**" if c else ""


def rate(cid, g):
    if cid:
        fc.grade(cid, g)
    return next_card()


# ---------- Concept diagram ----------
def do_diagram(name, model_choice):
    if not name:
        return "", "", "Pick a note first."
    provider, model = parse_model(model_choice)
    try:
        code = make_diagram(name, provider, model)
        path = save_diagram(name, code)
    except Exception as e:
        return "", "", f"Error: {e}{HINT}"
    frame = (f'<iframe srcdoc="{html.escape(diagram_html(code), quote=True)}" '
             'style="width:100%;height:520px;border:1px solid #555;border-radius:8px;background:#fff"></iframe>')
    return code, frame, (f"Saved to diagrams\\{path.name} (open the .html in a browser, or paste the .md on GitHub). "
                         "If the picture is blank the model wrote invalid Mermaid, so click Make diagram again.")


# ---------- UI ----------
def build_study_tabs(model_dd):
    with gr.Tab("Interactive quiz") as quiz_tab:
        with gr.Row():
            qnote = gr.Dropdown(choices=names(), label="Note", scale=4)
            qn = gr.Slider(1, MAXQ, value=3, step=1, label="Questions", scale=2)
        qgen = gr.Button("Generate quiz", variant="primary")
        qstatus = gr.Markdown()
        qstate = gr.State([])
        radios = [gr.Radio(choices=[], label=f"Question {i + 1}", type="index", visible=False)
                  for i in range(MAXQ)]
        qcheck = gr.Button("Check answers")
        qresult = gr.Markdown()
        quiz_tab.select(refresh, outputs=qnote)
        qgen.click(gen_quiz, [qnote, qn, model_dd], [qstate, qstatus] + radios)
        qcheck.click(check, [qstate] + radios, qresult)

    with gr.Tab("Flashcards") as card_tab:
        with gr.Row():
            cnote = gr.Dropdown(choices=names(), label="Make cards from note", scale=4)
            cn = gr.Slider(2, 10, value=5, step=1, label="Cards", scale=2)
            cmake = gr.Button("Make cards", scale=1)
        cstatus = gr.Markdown()
        cstats = gr.Markdown(stats_text())
        cid = gr.State(None)
        cstart = gr.Button("Next card", variant="primary")
        front = gr.Markdown()
        back = gr.Markdown()
        cshow = gr.Button("Show answer")
        with gr.Row():
            again = gr.Button("Again (forgot)")
            good = gr.Button("Good")
            easy = gr.Button("Easy")
        card_tab.select(refresh, outputs=cnote)
        cmake.click(make_cards_ui, [cnote, cn, model_dd], [cstatus, cstats])
        outs = [cid, front, back, cstats]
        cstart.click(next_card, outputs=outs)
        cshow.click(show_answer, cid, back)
        again.click(lambda c: rate(c, "again"), cid, outs)
        good.click(lambda c: rate(c, "good"), cid, outs)
        easy.click(lambda c: rate(c, "easy"), cid, outs)

    with gr.Tab("Concept diagram") as diag_tab:
        dnote = gr.Dropdown(choices=names(), label="Note")
        dbtn = gr.Button("Make diagram", variant="primary")
        dstatus = gr.Markdown()
        dview = gr.HTML()
        dcode = gr.Code(label="Mermaid code", language=None)
        diag_tab.select(refresh, outputs=dnote)
        dbtn.click(do_diagram, [dnote, model_dd], [dcode, dview, dstatus])
