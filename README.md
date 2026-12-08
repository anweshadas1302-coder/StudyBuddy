# StudyBuddy ![v1.0](https://img.shields.io/badge/v1.0-1f6feb?style=flat-square&logo=checkmarx&logoColor=white)

![Ollama Local](https://img.shields.io/badge/Ollama_Local-21262d?style=for-the-badge&logo=ollama&logoColor=white)
![OpenAI / Claude / Gemini](https://img.shields.io/badge/OpenAI_%2F_Claude_%2F_Gemini-0969da?style=for-the-badge&logo=openai&logoColor=white)
![Capstone Project](https://img.shields.io/badge/Capstone_Project-d9534f?style=for-the-badge&logo=trophy&logoColor=white)
![LLM Engineering](https://img.shields.io/badge/LLM_Engineering-6f42c1?style=for-the-badge&logo=probot&logoColor=white)

<br>

A personal AI learning assistant that turns articles, notes and papers into study material. It runs fully locally on Ollama, with optional OpenAI, Claude and Gemini providers. Built as a capstone for Ed Donner's LLM Engineering course.

---

> ## ✨ What it does
> * 📝 **Summarizes** a URL, file or pasted text into structured study notes, with optional audio
> * 💬 **Chats** with streaming and tool calling (`search_notes`, `list_notes`, `get_quiz`)
> * 💡 **Answers from your notes** with RAG, source citations and follow-up question rewriting
> * 🗺️ **Maps your knowledge** with a t-SNE view of every indexed chunk
> * 💻 **Helps with code:** explain, find bugs, add docstrings, convert languages
> * ✉️ **Sends a daily digest** from a multi-agent pipeline that scans arXiv
## Architecture

```mermaid
flowchart LR
    UI[Gradio UI] --> LLM[core.llm: Ollama / OpenAI / Claude / Gemini]
    UI --> Notes[(notes/)]
    Notes --> RAG[Chroma + nomic-embed-text]
    RAG --> UI
    Planner --> Scanner --> Ranker --> NoteAgent --> Notes
    Planner --> RagAgent --> RAG
    Planner --> QuizAgent --> Notes
    Planner --> Messenger --> Digest[digests/ or Pushover]
```

## Course coverage

| Week | Topic | Where |
|---|---|---|
| 1 | Frontier APIs, prompting, Ollama | `core/llm.py`, `core/summarizer.py` |
| 2 | Gradio, tools, multimodal | `app/ui.py`, `core/tools.py`, `core/tts.py` |
| 3 | Hugging Face, open models | `finetune/studybuddy_qlora.ipynb` |
| 4 | Model selection, code | `docs/MODEL_SELECTION.md`, `core/code_helper.py` |
| 5 | RAG | `core/rag.py`, `core/viz.py` |
| 6 | Data and baselines | `finetune/make_dataset.py`, `curate.py`, `evaluate.py` |
| 7 | Fine-tuning | `finetune/` (QLoRA on Colab) |
| 8 | Multi-agent system | `agents/`, `run_agents.py` |

## Results
Closed-book Q&A on 26 held-out questions (passages never seen in training). See `docs/RESULTS.md`.

| Model | Embedding sim | Token F1 | Sec/answer |
|---|---|---|---|
| llama3.2-3b (Ollama) | 0.871 | 0.349 | 10.7 |
| llama3.2-1b (Ollama) | 0.848 | 0.303 | 7.7 |

The QLoRA fine-tune comparison (base vs tuned 1B) is still to be added. Both metrics are crude proxies,
and a small synthetic dataset may give only a modest change.

## Quick start
```powershell
ollama pull llama3.2
ollama pull nomic-embed-text
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Other commands:
```powershell
python cli.py "https://en.wikipedia.org/wiki/Overfitting" --model llama3.2
python run_agents.py --n 2
python -m finetune.make_dataset
python -m finetune.curate
python -m finetune.evaluate --model llama3.2:1b
```

Optional keys go in `.env`: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `PUSHOVER_TOKEN`, `PUSHOVER_USER`, `FT_MODEL`.

## Limitations
- Small local models can skip tool calls and write rough notes
- Offline text-to-speech sounds robotic
- The fine-tune uses a few hundred synthetic Q&A pairs, so gains are expected to be small

## Acknowledgements
Built while following Ed Donner's LLM Engineering course.

## Screenshots

**Summarize with audio summary**

![Summarize tab](docs/img/summarize.png)

**Daily digest from the multi-agent pipeline**

![Daily digest](docs/img/digest.png)

**Code helper**

![Code helper](docs/img/code.png)
## New in this version
- **Interactive quiz**: multiple choice with scoring and explanations (structured JSON output)
- **Flashcards**: spaced repetition (again, good, easy) stored in `state/cards.json`
- **Concept diagram**: Mermaid flowchart generated from any note

## Hybrid search
RAG can combine vector search with BM25 keyword search using reciprocal rank fusion.
Toggle it in the Ask Notes tab. Comparison in `docs/RETRIEVAL.md` (`python eval_retrieval.py`).

## PDF input
The Summarize tab accepts PDFs with selectable text (first ~8000 characters are used). Scanned PDFs need OCR and are not supported.
