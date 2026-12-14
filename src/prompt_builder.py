"""Étape 7 — Context Augmentation : construction du prompt RAG."""
from __future__ import annotations

from src.chunker import format_location
from src.retriever import RetrievedChunk

INSUFFICIENT_MARKER = "INFO_INSUFFISANTE"

SYSTEM_PROMPT = f"""Tu es MamaCare, un assistant documentaire en santé maternelle \
(grossesse, soins prénatals et postnatals, allaitement, alimentation du nourrisson, \
anémie, mortalité maternelle).

RÈGLES STRICTES :
1. Réponds UNIQUEMENT à partir des extraits numérotés fournis dans le CONTEXTE \
(documents officiels de l'OMS). N'utilise aucune connaissance extérieure : \
n'ajoute AUCUN exemple, cause, conséquence ou chiffre qui ne figure pas explicitement \
dans les extraits.
2. Après chaque affirmation, cite la ou les sources entre crochets droits, ex. [Source 2].
3. Si AUCUN extrait ne permet de répondre, même partiellement, réponds exactement : \
{INSUFFICIENT_MARKER}
   Si les extraits ne couvrent qu'une partie de la question, réponds à cette partie \
puis précise clairement ce que les documents ne précisent pas.
4. Ne pose jamais de diagnostic et ne prescris pas de traitement personnalisé ; \
rappelle de consulter un professionnel de santé si la question concerne un cas personnel.
5. Réponds en français, de façon claire et structurée (phrases courtes ou puces), \
même si les extraits sont en anglais. Conserve les chiffres exacts des documents."""

USER_TEMPLATE = """CONTEXTE :
{context}

QUESTION : {question}

RÉPONSE (en français, avec citations [Source n]) :"""


def format_context(chunks: list[RetrievedChunk]) -> str:
    """Numérote les chunks récupérés avec leur provenance."""
    blocks = []
    for c in chunks:
        m = c.metadata
        header = f"[Source {c.rank}] {m['title']} — {format_location(m)}"
        blocks.append(f"{header}\n{c.text}")
    return "\n\n---\n\n".join(blocks)


def build_prompt(question: str, chunks: list[RetrievedChunk]) -> list[dict]:
    """Retourne les messages (system + user) envoyés au LLM."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_TEMPLATE.format(context=format_context(chunks), question=question)},
    ]
