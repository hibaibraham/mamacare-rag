"""Étape 3 — Chunking & Metadata.

Stratégie : découpage récursif *structurel* (paragraphes → codes de
recommandation OMS → lignes → phrases → mots) avec
`RecursiveCharacterTextSplitter` de LangChain, appliqué page par page / section
par section pour que chaque chunk garde une provenance exacte (document + page).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHUNK_OVERLAP, CHUNK_SIZE, MIN_CHUNK_CHARS
from src.loader import DocumentUnit


@dataclass
class Chunk:
    chunk_id: str
    text: str
    metadata: dict = field(default_factory=dict)


# Séparateurs hiérarchiques (regex), du plus fort au plus faible.
# Les résumés OMS sont des tableaux de recommandations codées (« A.2.1: », « E.7: »
# pour les soins prénatals, « 42. » pour le postnatal) : on coupe en priorité
# AVANT chaque code, pour qu'une recommandation ne soit pas noyée parmi d'autres.
STRUCTURAL_SEPARATORS = [
    r"\n\n",                                                       # paragraphes
    r"\n(?=[A-E]\.\d+(?:\.\d+)?: )",                               # « A.2.1: » en début de ligne
    r"(?<=\. )(?=(?:[A-Za-z][\w ,–-]{0,60} )?[A-E]\.\d+(?:\.\d+)?: )",  # code ANC en milieu de ligne
    r"(?<=[a-z.] )(?=\d{1,2}\. [A-Z])",                            # « 42. All babies… » (PNC)
    r"\n",                                                         # lignes
    r"(?<=\. )",                                                   # phrases
    " ",
    "",
]


def build_splitter(chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,  # unité = caractères
        separators=STRUCTURAL_SEPARATORS,
        is_separator_regex=True,
    )


def chunk_documents(
    units: list[DocumentUnit],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[Chunk]:
    """Découpe les unités en chunks et attache les métadonnées."""
    splitter = build_splitter(chunk_size, chunk_overlap)
    chunks: list[Chunk] = []
    counters: dict[str, int] = {}

    for unit in units:
        meta = unit.metadata
        for piece in splitter.split_text(unit.text):
            piece = piece.strip()
            if len(piece) < MIN_CHUNK_CHARS:
                continue
            idx = counters.get(meta["source"], 0)
            counters[meta["source"]] = idx + 1
            doc_prefix = meta["source"].split("_")[0]  # "01", "02", ...
            chunk_id = f"doc{doc_prefix}-chunk{idx:03d}"
            chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    text=piece,
                    metadata={
                        "chunk_id": chunk_id,
                        "chunk_index": idx,
                        "source": meta["source"],
                        "title": meta["title"],
                        "url": meta["url"],
                        "format": meta["format"],
                        "page": meta.get("page", 0),
                        "section": meta.get("section", ""),
                        "n_chars": len(piece),
                    },
                )
            )
    return chunks


def format_location(metadata: dict) -> str:
    """Localisation lisible d'un chunk : « p. 3 » ou « § Breastfeeding »."""
    if metadata.get("page"):
        return f"p. {metadata['page']}"
    if metadata.get("section"):
        return f"§ {metadata['section']}"
    return ""
