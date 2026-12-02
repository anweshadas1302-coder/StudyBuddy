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
- [ ] Phase 2: Gradio UI and tool calling
- [ ] Phase 3: RAG over saved notes
- [ ] Phase 4: Dataset and fine-tuning
- [ ] Phase 5: Multi-agent system

## Quick start
1. Install Ollama and run: ollama pull llama3.2:1b
2. Create a venv and run: pip install -r requirements.txt
3. Run: python cli.py "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)"

Optional: add API keys to a .env file (OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY) to use other providers.
