"""Étape 6 — Retrieval : recherche sémantique Top-k (similarité cosinus).

Supporte le *multi-query retrieval* : plusieurs formulations de la question
(original + traduction anglaise) sont vectorisées ; pour chaque chunk on garde
le meilleur score obtenu, puis on renvoie les k meilleurs.
"""
from __future__ import annotations

from dataclasses import dataclass

from src.config import TOP_K
from src.embeddings import embed_texts
from src.vector_store import get_collection


@dataclass
class RetrievedChunk:
    rank: int
    chunk_id: str
    text: str
    score: float  # similarité cosinus dans [-1, 1] (1 = identique)
    metadata: dict
    matched_query: str = ""  # formulation qui a obtenu ce score


def retrieve(question: str, top_k: int = TOP_K, extra_queries: list[str] | None = None) -> list[RetrievedChunk]:
    """Vectorise la (ou les) requête(s) et renvoie les k chunks les plus proches."""
    queries = [question] + [q for q in (extra_queries or []) if q and q != question]
    collection = get_collection()
    res = collection.query(
        query_embeddings=embed_texts(queries),
        n_results=top_k * 2 if len(queries) > 1 else top_k,
        include=["documents", "metadatas", "distances"],
    )

    # Fusion : meilleur score par chunk sur l'ensemble des requêtes
    best: dict[str, RetrievedChunk] = {}
    for qi, query in enumerate(queries):
        for cid, doc, meta, dist in zip(res["ids"][qi], res["documents"][qi], res["metadatas"][qi], res["distances"][qi]):
            score = round(1 - dist, 4)
            if cid not in best or score > best[cid].score:
                best[cid] = RetrievedChunk(0, cid, doc, score, meta, matched_query=query)

    ranked = sorted(best.values(), key=lambda c: c.score, reverse=True)[:top_k]
    for i, c in enumerate(ranked):
        c.rank = i + 1
    return ranked
