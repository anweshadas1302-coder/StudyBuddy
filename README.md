# StudyBuddy – AI-Powered Personal Learning Assistant

**StudyBuddy** is an AI-powered learning assistant that transforms web articles and personal notes into structured study materials. It leverages Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), fine-tuning, and multi-agent workflows to create a personalized learning experience.

Built as a hands-on capstone project for **Ed Donner's LLM Engineering Course**.

---

## Key Features

- **Multi-Provider LLM Support** – Unified LLM interface supporting Ollama, OpenAI, Anthropic Claude, and Google Gemini.
- **Web Content Extraction** – Scrapes and extracts meaningful content from web pages.
- **AI-Powered Summarization** – Converts lengthy articles into concise, structured study notes with streaming responses.
- **Interactive Interface** – Gradio-based UI alongside a command-line interface.
- **Tool Calling** – Enables LLMs to interact with external tools and perform tasks.
- **Retrieval-Augmented Generation (RAG)** – Retrieves relevant information from previously saved study notes.
- **Custom Fine-Tuning** – Fine-tunes a lightweight Llama model using a synthetic Q&A dataset.
- **Multi-Agent Architecture** – Uses specialized AI agents to plan, research, rank, summarize, retrieve, and generate quizzes.

## Project Roadmap

| Phase | Implementation | Status |
|---|---|---|
| Phase 1 | Unified LLM Client & URL Summarization | Completed |
| Phase 2 | Gradio UI & Tool Calling | Completed |
| Phase 3 | RAG over Saved Notes | Completed |
| Phase 4 | Dataset Generation & Fine-Tuning | Completed |
| Phase 5 | Multi-Agent System | Completed |

## Tech Stack

<<<<<<< HEAD
- **Languages:** Python
- **LLM Providers:** Ollama, OpenAI, Anthropic Claude, Google Gemini
- **Interface:** Gradio, CLI
- **AI Architecture:** RAG, Tool Calling, Multi-Agent Systems
- **Fine-Tuning:** QLoRA, Llama 3.2 1B Instruct
- **Training Environment:** Google Colab (NVIDIA T4 GPU)

---

## Getting Started

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/) installed
- Git

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd StudyBuddy
```

### 2. Set Up Ollama

Pull the default local model:

```bash
ollama pull llama3.2:1b
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run StudyBuddy

```bash
python cli.py "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)"
```

### Optional: Configure API Providers

To use cloud-based LLM providers, create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
GOOGLE_API_KEY=your_google_api_key
```

Ollama is the default provider, so API keys are optional.

---

## Fine-Tuning Pipeline (Phase 4)

StudyBuddy includes a custom fine-tuning pipeline designed to improve domain-specific question-answering capabilities.

**Pipeline Overview:**

1. Generate synthetic question-answer pairs locally using Ollama.
2. Curate and clean the generated dataset.
3. Split the dataset by passage to support evaluation.
4. Fine-tune Llama 3.2 1B Instruct using QLoRA on a free Google Colab T4 GPU.
5. Evaluate model performance and generate comparison reports.

**Run the Pipeline:**

```bash
python -m finetune.make_dataset
python -m finetune.curate
python -m finetune.evaluate --model llama3.2:1b
python -m finetune.report
```

Evaluation results and performance metrics are available in [`docs/RESULTS.md`](docs/RESULTS.md).

---

## Multi-Agent System (Phase 5)

StudyBuddy incorporates a multi-agent architecture in which specialized agents collaborate to generate personalized daily learning digests.

**Agent Architecture:**

| Agent | Responsibility |
|---|---|
| Planner | Organizes and plans learning tasks |
| Scanner | Identifies and processes relevant content |
| Ranker | Prioritizes content based on relevance |
| Note | Generates structured study notes |
| RAG | Retrieves relevant information from saved knowledge |
| Quiz | Generates questions to reinforce learning |
| Fine-tuned | Uses the fine-tuned model for specialized tasks |
| Messaging | Prepares and delivers digest messages |

**Run the Multi-Agent System:**

```bash
python run_agents.py --n 3
```

---

## Project Structure

The repository is organized into modular components for LLM integration, content processing, fine-tuning, and multi-agent execution.

```text
StudyBuddy/
│
├── cli.py
├── run_agents.py
├── requirements.txt
├── .env
│
├── finetune/
│   ├── make_dataset.py
│   ├── curate.py
│   ├── evaluate.py
│   └── report.py
│
└── docs/
    └── RESULTS.md
```

*Note: Update this tree to reflect your actual repository structure.*

---

## Learning Outcomes

Through the development of StudyBuddy, the project explores practical applications of:

- Building unified interfaces for multiple LLM providers.
- Web scraping and LLM-powered content processing.
- Streaming LLM responses and tool integration.
- Implementing Retrieval-Augmented Generation.
- Synthetic dataset creation and model fine-tuning.
- Building collaborative multi-agent AI workflows.

---

## Acknowledgements

- **Ollama** – For local LLM inference.
- **Open-source AI community** – For the tools and frameworks that made this project possible.

---

**StudyBuddy – Learn Smarter. Understand Deeper.**
=======
    python run_agents.py --n 3

## Results
Baselines on a held-out test set of 26 questions (see docs/RESULTS.md):

| Model | Embedding sim | Token F1 | Sec/answer |
|---|---|---|---|
| llama3.2-3b (Ollama) | 0.871 | 0.349 | 10.7 |
| llama3.2-1b (Ollama) | 0.848 | 0.303 | 7.7 |

The QLoRA fine-tuning notebook is in finetune/. Its comparison against the base model is still to be added.
>>>>>>> 51615ab (docs: update README and dependencies, mark Phases 4 and 5 done)
