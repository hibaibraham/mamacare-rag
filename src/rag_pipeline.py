"""Orchestration du pipeline RAG complet (étapes 1 → 8)."""
from __future__ import annotations

from dataclasses import dataclass, field

from src.chunker import Chunk, chunk_documents
from src.config import GROQ_API_KEY, INSUFFICIENT_INFO_MSG, QUERY_TRANSLATION, SIMILARITY_THRESHOLD, TOP_K
from src.generator import extract_cited_sources, generate_answer, translate_query
from src.loader import load_documents
from src.preprocessing import preprocess_documents
from src.prompt_builder import INSUFFICIENT_MARKER, build_prompt
from src.retriever import RetrievedChunk, retrieve
from src.vector_store import build_index


@dataclass
class RAGAnswer:
    question: str
    answer: str
    sufficient: bool
    retrieved: list[RetrievedChunk] = field(default_factory=list)
    cited: list[RetrievedChunk] = field(default_factory=list)
    messages: list[dict] = field(default_factory=list)
    refusal_reason: str = ""
    translated_query: str = ""


def ingest() -> tuple[list[Chunk], dict]:
    """Étapes 1 à 5 : loading → preprocessing → chunking → embeddings → index."""
    units = preprocess_documents(load_documents())
    chunks = chunk_documents(units)
    stats = build_index(chunks)
    return chunks, stats


def answer_question(
    question: str,
    top_k: int = TOP_K,
    threshold: float = SIMILARITY_THRESHOLD,
) -> RAGAnswer:
    """Étapes 6 à 8 : retrieval → augmentation → génération + sources."""
    # Multi-query : ajoute la traduction anglaise de la question (langue du corpus)
    translated = ""
    if QUERY_TRANSLATION and GROQ_API_KEY:
        try:
            translated = translate_query(question)
        except Exception:
            translated = ""  # on continue avec la seule question d'origine
    retrieved = retrieve(question, top_k=top_k, extra_queries=[translated])

    # Garde-fou n°1 : aucun chunk suffisamment proche → refus sans appeler le LLM
    if not retrieved or retrieved[0].score < threshold:
        best = retrieved[0].score if retrieved else 0
        return RAGAnswer(
            question=question,
            translated_query=translated,
            answer=INSUFFICIENT_INFO_MSG,
            sufficient=False,
            retrieved=retrieved,
            refusal_reason=f"Meilleur score de similarité {best:.2f} < seuil {threshold:.2f}",
        )

    messages = build_prompt(question, retrieved)
    raw = generate_answer(messages)

    # Garde-fou n°2 : le LLM signale que le contexte est insuffisant
    if INSUFFICIENT_MARKER in raw:
        return RAGAnswer(
            question=question,
            translated_query=translated,
            answer=INSUFFICIENT_INFO_MSG,
            sufficient=False,
            retrieved=retrieved,
            messages=messages,
            refusal_reason="Le LLM a jugé le contexte récupéré insuffisant",
        )

    cited_ids = extract_cited_sources(raw)
    cited = [c for c in retrieved if c.rank in cited_ids]
    return RAGAnswer(
        question=question,
        translated_query=translated,
        answer=raw,
        sufficient=True,
        retrieved=retrieved,
        cited=cited,
        messages=messages,
    )
