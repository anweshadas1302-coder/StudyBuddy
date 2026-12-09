# Results

Closed-book Q&A on a held-out test set (passages never seen in training).

| Model | Test Qs | Embedding sim | Token F1 | Sec/answer |
|---|---|---|---|---|
| llama3.2-3b (Ollama) | 26 | 0.871 | 0.349 | 10.7 |
| llama3.2-1b base (Colab 4-bit) | 26 | 0.856 | 0.316 | - |
| llama3.2-1b + QLoRA (ours) | 26 | 0.854 | 0.364 | - |
| llama3.2-1b (Ollama) | 26 | 0.848 | 0.303 | 7.7 |

Embedding sim = cosine similarity (nomic-embed-text) between answer and reference.
Token F1 = word overlap with the reference. Both are crude proxies for quality.
