# Model selection notes

| Criterion | What I checked | Result |
|---|---|---|
| Answer quality | Embedding sim and token F1 on 26 held-out questions | llama3.2-3b: 0.871 / 0.349. llama3.2-1b: 0.848 / 0.303 |
| Speed on my CPU | Seconds per answer | 1b: 7.7s. 3b: 10.7s |
| Disk | `ollama list` | 1b: 1.3 GB. 3b: 2.0 GB |
| Code tasks | Code helper | qwen2.5-coder is the default for the Code helper tab |

## Decision
I use llama3.2 (3b) for summaries, RAG answers and quizzes because it scores higher and handles
tool calling better, at about 40% more time per answer. I use llama3.2:1b only when speed matters.
For code explanation and debugging I use qwen2.5-coder. nomic-embed-text handles all embeddings.
