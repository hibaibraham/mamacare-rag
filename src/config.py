"""Paramètres centralisés du pipeline RAG MamaCare."""
from pathlib import Path
import os

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

# --- Corpus -----------------------------------------------------------------
DATA_DIR = ROOT_DIR / "data"
SUPPORTED_EXTENSIONS = {".pdf", ".html", ".htm"}

# --- Chunking (unité : caractères) -------------------------------------------
CHUNK_SIZE = 600
CHUNK_OVERLAP = 100
MIN_CHUNK_CHARS = 60  # les fragments plus courts (titres isolés) sont ignorés

# --- Embeddings ---------------------------------------------------------------
# Modèle multilingue : questions en français, corpus OMS en anglais.
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# --- Vector store -------------------------------------------------------------
CHROMA_DIR = ROOT_DIR / "chroma_db"
COLLECTION_NAME = "mamacare_who"

# --- Retrieval ----------------------------------------------------------------
TOP_K = 5
# Sous ce score de similarité cosinus (meilleur chunk), on considère que le
# corpus ne contient pas l'information : refus sans appel au LLM.
SIMILARITY_THRESHOLD = 0.50

# Multi-query retrieval : la question (souvent en français) est aussi traduite
# en anglais (langue du corpus) par un petit LLM ; les deux recherches sont
# fusionnées (meilleur score par chunk). Corrige la faiblesse cross-lingue.
QUERY_TRANSLATION = True
TRANSLATION_MODEL = os.getenv("TRANSLATION_MODEL", "openai/gpt-oss-20b")

# --- LLM (Groq) ---------------------------------------------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
LLM_TEMPERATURE = 0.1
LLM_MAX_TOKENS = 2000  # inclut les tokens de raisonnement de gpt-oss
LLM_REASONING_EFFORT = "low"

# Phrase standard renvoyée quand le corpus ne permet pas de répondre.
INSUFFICIENT_INFO_MSG = (
    "Je ne trouve pas d'information suffisante dans les documents de l'OMS "
    "du corpus pour répondre à cette question. Pour un avis personnalisé, "
    "consultez un professionnel de santé (médecin, sage-femme)."
)
