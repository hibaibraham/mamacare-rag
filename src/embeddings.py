"""Étape 4 — Embeddings avec Sentence Transformers (exécution locale, gratuite)."""
from __future__ import annotations

from functools import lru_cache

from sentence_transformers import SentenceTransformer

from src.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_embedding_model(model_name: str = EMBEDDING_MODEL) -> SentenceTransformer:
    """Charge (une seule fois) le modèle d'embedding."""
    return SentenceTransformer(model_name)


def embed_texts(texts: list[str], batch_size: int = 32, show_progress: bool = False) -> list[list[float]]:
    """Encode une liste de textes en vecteurs normalisés (norme L2 = 1)."""
    model = get_embedding_model()
    vectors = model.encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=show_progress,
    )
    return vectors.tolist()


def embed_query(question: str) -> list[float]:
    """Vectorise la question de l'utilisateur avec le même modèle."""
    return embed_texts([question])[0]


def embedding_dimension() -> int:
    return get_embedding_model().get_sentence_embedding_dimension()
