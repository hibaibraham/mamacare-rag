"""Construit l'index vectoriel (étapes 1 → 5) en affichant les résultats intermédiaires.

Usage :  python ingest.py
"""
import sys
import textwrap

import pandas as pd

from src.chunker import chunk_documents, format_location
from src.config import CHUNK_OVERLAP, CHUNK_SIZE
from src.loader import load_documents, summarize_corpus
from src.preprocessing import preprocess_documents, quality_report
from src.vector_store import build_index

sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 60)


def title(t: str):
    print("\n" + "=" * 90 + f"\n {t}\n" + "=" * 90)


def main():
    # 1. Loading ----------------------------------------------------------------
    title("ÉTAPE 1 — LOADING : documents chargés")
    raw_units = load_documents()
    df = pd.DataFrame(summarize_corpus(raw_units))
    print(df[["document", "format", "pages_ou_sections", "caracteres"]].to_string(index=False))
    print(f"\nTotal : {len(df)} documents, {len(raw_units)} pages/sections, {df.caracteres.sum()} caractères")

    # 2. Parsing & preprocessing -------------------------------------------------
    title("ÉTAPE 2 — PARSING & PREPROCESSING : qualité du texte")
    units = preprocess_documents(raw_units)
    before, after = quality_report(raw_units), quality_report(units)
    print(pd.DataFrame({"avant": before, "après": after}).to_string())

    sample_raw = next(u for u in raw_units if u.metadata["format"] == "PDF" and u.metadata["page"] == 2)
    sample_clean = next(u for u in units if u.metadata["source"] == sample_raw.metadata["source"] and u.metadata["page"] == 2)
    print(f"\n--- Extrait BRUT ({sample_raw.metadata['source']}, p. 2) ---")
    print(repr(sample_raw.text[:500]))
    print(f"\n--- Extrait NETTOYÉ ({sample_clean.metadata['source']}, p. 2) ---")
    print(sample_clean.text[:700])

    # 3. Chunking ------------------------------------------------------------------
    title("ÉTAPE 3 — CHUNKING & METADATA")
    chunks = chunk_documents(units)
    print(f"chunk_size={CHUNK_SIZE} | chunk_overlap={CHUNK_OVERLAP} | unité=caractères | chunks={len(chunks)}")
    per_doc = pd.Series([c.metadata["source"] for c in chunks]).value_counts().sort_index()
    print("\nChunks par document :\n" + per_doc.to_string())
    for c in (chunks[3], chunks[len(chunks) // 2]):
        print(f"\n--- {c.chunk_id} ({format_location(c.metadata)}) ---")
        print("Métadonnées :", c.metadata)
        print("Contenu    :", textwrap.fill(c.text, 100, subsequent_indent=" " * 13))

    # 4-5. Embeddings + indexing --------------------------------------------------
    title("ÉTAPES 4 & 5 — EMBEDDINGS & INDEXATION (ChromaDB)")
    stats = build_index(chunks)
    for k, v in stats.items():
        print(f"  {k:<18}: {v}")
    print("\nIndex prêt. Lancez l'interface :  streamlit run app.py")


if __name__ == "__main__":
    main()
