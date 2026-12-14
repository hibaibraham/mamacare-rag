"""Étape 8 — Answer Generation avec un LLM (Groq API)."""
from __future__ import annotations

import re

from groq import Groq

from src.config import (
    GROQ_API_KEY,
    LLM_MAX_TOKENS,
    LLM_MODEL,
    LLM_REASONING_EFFORT,
    LLM_TEMPERATURE,
    TRANSLATION_MODEL,
)


class MissingAPIKeyError(RuntimeError):
    pass


def get_llm_client() -> Groq:
    if not GROQ_API_KEY:
        raise MissingAPIKeyError(
            "GROQ_API_KEY absente : copiez .env.example en .env et renseignez votre clé "
            "(https://console.groq.com/keys)."
        )
    return Groq(api_key=GROQ_API_KEY)


def generate_answer(messages: list[dict], model: str = LLM_MODEL) -> str:
    """Appelle le LLM avec le prompt augmenté et renvoie le texte généré."""
    client = get_llm_client()
    completion = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
        reasoning_effort=LLM_REASONING_EFFORT,  # gpt-oss : raisonnement court
    )
    answer = (completion.choices[0].message.content or "").strip()
    # gpt-oss utilise parfois des crochets « 【Source 2】 » : normalisation en [Source 2]
    return answer.replace("【", "[").replace("】", "]")


def translate_query(question: str, model: str = TRANSLATION_MODEL) -> str:
    """Traduit la question en anglais (langue du corpus) pour le retrieval."""
    client = get_llm_client()
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "Translate the user's question into English for a search engine over WHO "
                "maternal-health guidelines. Use WHO (British) terminology exactly as WHO writes it: "
                "'antenatal care (ANC) contacts' (never 'prenatal'), 'postnatal care', 'anaemia' "
                "(never 'anemia'), 'exclusive breastfeeding', 'newborn', 'maternal mortality', "
                "'iron and folic acid supplementation'. Output ONLY the English question, nothing else.",
            },
            {"role": "user", "content": question},
        ],
        temperature=0,
        max_tokens=400,
        reasoning_effort="low",
    )
    translated = (completion.choices[0].message.content or "").strip().strip('"')
    # Le petit modèle refuse parfois de traduire (« I'm sorry, but I can't help… ») :
    # on ignore alors la traduction pour ne pas chercher avec un message de refus.
    if _REFUSAL_RE.search(translated):
        return ""
    return translated


_REFUSAL_RE = re.compile(
    r"\b(I'?m sorry|I am sorry|I can(?:'|no)t help|I cannot|I can't|unable to (?:help|assist|comply))\b",
    re.IGNORECASE,
)


def extract_cited_sources(answer: str) -> list[int]:
    """Numéros de sources réellement cités dans la réponse ([Source 2], [Sources 1, 3])."""
    cited: set[int] = set()
    for group in re.findall(r"\[Sources?\s*([\d,\s et]+)\]", answer, flags=re.IGNORECASE):
        cited |= {int(n) for n in re.findall(r"\d+", group)}
    return sorted(cited)
