import math
import re
from collections import Counter

from core import rag

STOP = set("""a an the and or of to in on for with is are was were be been it its this that these those
what which who whom how why when where does do did can could should would about from by as at into than
then so such not no yes your you i me my we our they them their he she his her""".split())


def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 1]


def bm25(query, docs, k1=1.5, b=0.75):
    """Returns [(doc_index, score, matched_term_count)] best first."""
    toks = [tokens(d) for d in docs]
    n = len(docs)
    avg = (sum(len(t) for t in toks) / n) or 1
    df = Counter(w for t in toks for w in set(t))
    q = list(dict.fromkeys(tokens(query)))
    out = []
    for i, t in enumerate(toks):
        tf, score, matched = Counter(t), 0.0, 0
        for w in q:
            if tf[w] == 0:
                continue
            matched += 1
            idf = math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5))
            score += idf * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * len(t) / avg))
        if score > 0:
            out.append((i, score, matched))
    out.sort(key=lambda x: x[1], reverse=True)
    return out


def hybrid_retrieve(query, k=4):
    col = rag.get_collection()
    total = col.count()
    if total == 0:
        return []
    data = col.get(include=["documents", "metadatas"])
    docs, metas = data["documents"], data["metadatas"]
    pool = min(k * 3, total)
    limit = getattr(rag, "MAX_DISTANCE", 0.6)

    scores, items = {}, {}
    for rank, h in enumerate(rag.retrieve_vector(query, pool)):
        scores[h["text"]] = scores.get(h["text"], 0) + 1 / (60 + rank + 1)
        items[h["text"]] = h
    for rank, (i, _, matched) in enumerate(bm25(query, docs)[:pool]):
        text = docs[i]
        scores[text] = scores.get(text, 0) + 1 / (60 + rank + 1)
        if text not in items and matched >= 2:
            # keyword-only hit: needs 2+ query terms to count as relevant
            items[text] = {"text": text, "note": metas[i]["note"], "distance": limit - 0.01}
    ranked = sorted((t for t in scores if t in items), key=lambda t: scores[t], reverse=True)
    return [items[t] for t in ranked[:k]]
