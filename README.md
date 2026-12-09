<div align="center">

  <!-- Dynamic Gradient Header via Capsule Render -->
 <img src="https://capsule-render.vercel.app/api?type=transparent&fontColor=38bdf8&text=StudyBuddy&height=130&fontSize=55&fontAlignY=45&desc=Local-First%20AI%20Learning%20Assistant&descAlignY=85&descSize=16" alt="StudyBuddy" />

  <p>
    <img src="https://img.shields.io/badge/Ollama-Local_First-111827?style=flat-square&logo=ollama&logoColor=38bdf8" alt="Ollama" />
    <img src="https://img.shields.io/badge/Providers-OpenAI_%7C_Claude_%7C_Gemini-111827?style=flat-square&logo=openai&logoColor=a855f7" alt="Providers" />
    <img src="https://img.shields.io/badge/Ed_Donner-LLM_Engineering_Capstone-111827?style=flat-square&logo=probot&logoColor=f43f5e" alt="Capstone" />
  </p>

  <p align="center">
    Turns articles, notes, and papers into structured study material.<br>
    Runs <b>100% locally on Ollama</b>, with optional cloud fallbacks for <b>OpenAI</b>, <b>Claude</b>, and <b>Gemini</b>.
  </p>

</div>

---

### ⚡ Capabilities

<table>
  <tr>
    <td width="50%" valign="top">
      <h4>📝 Smart Summarization</h4>
      Converts any URL, file, or pasted text into structured study notes—complete with optional audio output.
    </td>
    <td width="50%" valign="top">
      <h4>💬 Agentic Chat</h4>
      Real-time streaming chat backed by tool calling (<code>search_notes</code>, <code>list_notes</code>, <code>get_quiz</code>).
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>💡 Cited RAG Answers</h4>
      Queries your personal knowledge base with source citations and automatic follow-up question rewriting.
    </td>
    <td width="50%" valign="top">
      <h4>🗺️ Knowledge Mapping</h4>
      Visualizes your entire library with an interactive <b>t-SNE</b> map of every indexed chunk.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>💻 Code Companion</h4>
      Built-in dev utilities to explain logic, hunt down bugs, generate docstrings, and translate languages.
    </td>
    <td width="50%" valign="top">
      <h4>✉️ Daily arXiv Digest</h4>
      Automated multi-agent pipeline that scans arXiv and delivers a curated daily research digest.
    </td>
  </tr>
</table>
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

Fine-tuning result: QLoRA raised token F1 from 0.316 to 0.364 for the 1B model while embedding similarity stayed flat (0.856 vs 0.854), suggesting it mostly learned the concise answer style rather than new facts. With 26 test questions the gain is suggestive, not conclusive.

