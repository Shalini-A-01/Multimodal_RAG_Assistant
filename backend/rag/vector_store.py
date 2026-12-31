import json
from pathlib import Path

import faiss

from backend.rag.chunking import create_chunks
from backend.rag.embeddings import generate_embeddings

BASE_DIR = Path(__file__).resolve().parents[2]
EXTRACTED_DIR = BASE_DIR / "data" / "extracted"
VECTOR_DIR = BASE_DIR / "data" / "vector_store"

INDEX_PATH = VECTOR_DIR / "index.faiss"
METADATA_PATH = VECTOR_DIR / "metadata.json"

def rebuild_index():
    VECTOR_DIR.mkdir(parents=True, exist_ok=True)

    documents = []

    for file_path in EXTRACTED_DIR.glob("*.json"):
        try:
            documents.append(
                json.loads(file_path.read_text(encoding="utf-8"))
            )
        except Exception as error:
            print(f"Skipping {file_path.name}: {error}")

    chunks = create_chunks(documents)

    if not chunks:
        if INDEX_PATH.exists():
            INDEX_PATH.unlink()
        if METADATA_PATH.exists():
            METADATA_PATH.unlink()

        return 0

    texts = [chunk["text"] for chunk in chunks]
    embeddings = generate_embeddings(texts)

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings.astype("float32"))

    faiss.write_index(index, str(INDEX_PATH))

    METADATA_PATH.write_text(
        json.dumps(chunks, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"FAISS index created: {len(chunks)} chunks")

    return len(chunks)

def load_index():
    if not INDEX_PATH.exists() or not METADATA_PATH.exists():
        rebuild_index()

    if not INDEX_PATH.exists() or not METADATA_PATH.exists():
        return None, []

    index = faiss.read_index(str(INDEX_PATH))

    metadata = json.loads(
        METADATA_PATH.read_text(encoding="utf-8")
    )

    return index, metadata

def semantic_search(question, top_k=8):
    index, metadata = load_index()

    if index is None or not metadata:
        return []

    query_embedding = generate_embeddings([question])
    scores, indices = index.search(
        query_embedding.astype("float32"),
        min(top_k, index.ntotal)
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx < 0:
            continue

        item = metadata[int(idx)].copy()
        item["semantic_score"] = float(score)
        results.append(item)

    return results