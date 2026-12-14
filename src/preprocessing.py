"""Étape 2 — Parsing & Preprocessing : nettoyage du texte extrait.

Problèmes constatés sur le corpus (voir `quality_report`) :
- en-têtes courants répétés sur chaque page PDF (titre du guide, n° de page) ;
- puces encodées en glyphes privés (\\x83, \\uf0b7…) et tabulations ;
- césures en fin de ligne (« context-\\nspecific ») ;
- retours à la ligne au milieu des phrases (mise en page en colonnes) ;
- ligatures (ﬁ, ﬂ) et espaces insécables.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter

from src.loader import DocumentUnit

BULLET_CHARS = "\x83•●▪‣◦"
_BULLET_RE = re.compile(f"^[\\s{re.escape(BULLET_CHARS)}]+(?=\\S)", re.MULTILINE)
_REFERENCE_RE = re.compile(
    r"https?://|www\.|doi[:.]|ISBN|Geneva: World Health Organization|licence: CC|"
    r"\(\d{4}\)\s*\d+[:(]|\b\d{4};\s*\d+|\bet al\b",
    re.IGNORECASE,
)


def find_repeated_lines(units: list[DocumentUnit], min_ratio: float = 0.4) -> set[str]:
    """Lignes courtes présentes sur ≥ 40 % des pages d'un même PDF (en-têtes/pieds)."""
    repeated: set[str] = set()
    by_source: dict[str, list[DocumentUnit]] = {}
    for u in units:
        if u.metadata.get("format") == "PDF":
            by_source.setdefault(u.metadata["source"], []).append(u)
    for pages in by_source.values():
        counter = Counter()
        for p in pages:
            counter.update({l.strip() for l in p.text.splitlines() if 0 < len(l.strip()) < 120})
        threshold = max(3, int(len(pages) * min_ratio))
        repeated |= {line for line, c in counter.items() if c >= threshold and len(line) > 15}
    return repeated


def clean_text(text: str, repeated_lines: set[str] | None = None) -> str:
    """Nettoie le texte d'une page ou d'une section."""
    repeated_lines = repeated_lines or set()

    # 1. Normalisation Unicode (ligatures ﬁ → fi, espaces insécables → espace)
    text = unicodedata.normalize("NFKC", text).replace("\xa0", " ").replace("\xad", "")

    # 2. Suppression des en-têtes/pieds de page répétés et numéros de page isolés
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if s in repeated_lines or re.fullmatch(r"\d{1,3}", s):
            continue
        # Lignes bibliographiques (références, URL, ISBN) : bruit pour le retrieval
        if _REFERENCE_RE.search(s):
            continue
        lines.append(line)
    text = "\n".join(lines)

    # 3. Puces en glyphes privés + tabulations → puce lisible
    text = _BULLET_RE.sub("- ", text)
    text = re.sub(f"[{re.escape(BULLET_CHARS)}]", "", text)
    text = text.replace("\t", " ")
    text = re.sub(r"[ ]+\n", "\n", text)  # espaces en fin de ligne

    # 4. Césures de fin de ligne : « context-\nspecific » → « context-specific »
    text = re.sub(r"(\w)-\n\s*(\w)", r"\1-\2", text)

    # 5. Recollage des lignes coupées au milieu d'une phrase
    #    (un saut de ligne simple suivi d'une minuscule ou précédé d'un mot)
    text = re.sub(r"(?<![.:;!?\n])\n(?!\n|- )(?=\S)", " ", text)

    # 6. Normalisation des espaces
    text = re.sub(r"[ ]{2,}", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def preprocess_documents(units: list[DocumentUnit]) -> list[DocumentUnit]:
    """Applique `clean_text` à toutes les unités et retire les unités vides."""
    repeated = find_repeated_lines(units)
    cleaned = []
    for u in units:
        txt = clean_text(u.text, repeated)
        if len(txt) >= 30:
            cleaned.append(DocumentUnit(text=txt, metadata=dict(u.metadata)))
    return cleaned


def quality_report(units: list[DocumentUnit]) -> dict:
    """Indicateurs de qualité du texte (avant/après nettoyage)."""
    text = "\n".join(u.text for u in units)
    return {
        "unites": len(units),
        "caracteres": len(text),
        "glyphes_puces_prives": sum(text.count(c) for c in "\x83"),
        "cesures_fin_de_ligne": len(re.findall(r"\w-\n\w", text)),
        "ligatures": sum(text.count(c) for c in "ﬀﬁﬂﬃﬄ"),
        "espaces_insecables": text.count("\xa0"),
        "caracteres_remplacement_U+FFFD": text.count("�"),
        "tabulations": text.count("\t"),
        "lignes_coupees": len(re.findall(r"[a-z,]\n[a-z]", text)),
    }
