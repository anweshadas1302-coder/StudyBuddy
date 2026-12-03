# StudyBuddy

A personal AI learning assistant that turns articles and notes into study material.
Built as a hands-on capstone for Ed Donner's LLM Engineering course.

## Features (Phase 1)
- Unified LLM client: Ollama (default), OpenAI, Claude, Gemini
- Web page scraper
- Study-notes summarizer with streaming output
- Command-line interface

## Roadmap
- [x] Phase 1: LLM client + URL summarizer
- [x] Phase 2: Gradio UI and tool calling
- [x] Phase 3: RAG over saved notes
- [x] Phase 4: Dataset and fine-tuning
- [x] Phase 5: Multi-agent system

## Quick start
1. Install Ollama and run: ollama pull llama3.2:1b
2. Create a venv and run: pip install -r requirements.txt
3. Run: python cli.py "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)"

Optional: add API keys to a .env file (OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY) to use other providers.

## Fine-tuning (Phase 4)
Synthetic Q&A generated locally with Ollama, curated and split by passage, then QLoRA fine-tuned
(Llama-3.2-1B-Instruct) on a free Colab T4. Scores are in docs/RESULTS.md.

    python -m finetune.make_dataset
    python -m finetune.curate
    python -m finetune.evaluate --model llama3.2:1b
    python -m finetune.report

## Multi-agent digest (Phase 5)
Planner, Scanner, Ranker, Note, RAG, Quiz, Fine-tuned and Messaging agents produce a daily digest.

    python run_agents.py --n 3
