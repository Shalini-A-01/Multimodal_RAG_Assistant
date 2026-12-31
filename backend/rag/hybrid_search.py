import re
from rank_bm25 import BM25Okapi

from backend.rag.vector_store import load_index, semantic_search

def tokenize(text):
    return re.findall(r"[a-zA-Z0-9]+", text.lower())

def hybrid_search(question, top_k=5):
    index, chunks = load_index()

    if not chunks:
        return []

    semantic_results = semantic_search(question, top_k=10)

    corpus = [tokenize(item["text"]) for item in chunks]

    if not any(corpus):
        return semantic_results[:top_k]

    bm25 = BM25Okapi(corpus)
    scores = bm25.get_scores(tokenize(question))

    keyword_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )[:10]

    fused_scores = {}

    for rank, item in enumerate(semantic_results):
        key = (
            item["document_id"],
            item["page"],
            item["text"]
        )
        fused_scores[key] = fused_scores.get(key, 0) + 1 / (60 + rank + 1)

    for rank, idx in enumerate(keyword_indices):
        if scores[idx] <= 0:
            continue

        item = chunks[idx]
        key = (
            item["document_id"],
            item["page"],
            item["text"]
        )
        fused_scores[key] = fused_scores.get(key, 0) + 1 / (60 + rank + 1)

    lookup = {
        (
            item["document_id"],
            item["page"],
            item["text"]
        ): item
        for item in chunks
    }

    ranked_keys = sorted(
        fused_scores,
        key=lambda key: fused_scores[key],
        reverse=True
    )

    results = []

    for key in ranked_keys[:top_k]:
        item = lookup[key].copy()
        item["hybrid_score"] = fused_scores[key]
        results.append(item)

    return results