"""Étape 5 — Indexing & Storage dans ChromaDB (persistant sur disque)."""
from __future__ import annotations

import chromadb

from src.chunker import Chunk
from src.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL
from src.embeddings import embed_texts, embedding_dimension


def get_client() -> chromadb.ClientAPI:
    return chromadb.PersistentClient(path=str(CHROMA_DIR))


def get_collection(create: bool = False):
    client = get_client()
    if create:
        return client.get_or_create_collection(
            name=COLLECTION_NAME,
            # Index HNSW avec distance cosinus (vecteurs normalisés)
            metadata={"hnsw:space": "cosine", "embedding_model": EMBEDDING_MODEL},
        )
    return client.get_collection(COLLECTION_NAME)


def build_index(chunks: list[Chunk], reset: bool = True, batch_size: int = 64) -> dict:
    """Calcule les embeddings des chunks et les indexe dans Chroma."""
    client = get_client()
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    collection = get_collection(create=True)

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        collection.add(
            ids=[c.chunk_id for c in batch],
            documents=[c.text for c in batch],
            metadatas=[c.metadata for c in batch],
            embeddings=embed_texts([c.text for c in batch]),
        )
    return index_stats()


def index_stats() -> dict:
    """Nombre de vecteurs indexés, dimension et type d'index."""
    collection = get_collection()
    count = collection.count()
    sample = collection.get(limit=1, include=["embeddings"])
    dim = len(sample["embeddings"][0]) if count else embedding_dimension()
    return {
        "collection": COLLECTION_NAME,
        "vecteurs_indexes": count,
        "dimension": dim,
        "type_index": "HNSW (Chroma) — distance cosinus",
        "modele_embedding": EMBEDDING_MODEL,
        "stockage": str(CHROMA_DIR),
    }


def index_exists() -> bool:
    try:
        return get_collection().count() > 0
    except Exception:
        return False
