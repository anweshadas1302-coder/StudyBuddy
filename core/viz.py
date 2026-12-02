import numpy as np
import plotly.express as px
from sklearn.manifold import TSNE

from core.rag import get_collection


def knowledge_map():
    """2D t-SNE view of every chunk in the knowledge base. Returns (figure, message)."""
    data = get_collection().get(include=["embeddings", "documents", "metadatas"])
    n = len(data["ids"])
    if n < 5:
        return None, "Need at least 5 chunks. Summarize a few articles and index them first."

    X = np.array(data["embeddings"])
    perplexity = max(2, min(30, n // 3))
    xy = TSNE(
        n_components=2, perplexity=perplexity, random_state=42,
        init="pca", learning_rate="auto",
    ).fit_transform(X)

    labels = [m["note"] for m in data["metadatas"]]
    snippets = [d[:120].replace("\n", " ") for d in data["documents"]]
    fig = px.scatter(
        x=xy[:, 0], y=xy[:, 1], color=labels, hover_name=snippets,
        title=f"Knowledge map: {n} chunks from {len(set(labels))} notes", height=600,
    )
    fig.update_layout(
        legend=dict(orientation="h", y=-0.15, title_text=""),
        xaxis_title=None, yaxis_title=None,
    )
    return fig, f"{n} chunks. Nearby dots are similar in meaning, and colours are different notes."
