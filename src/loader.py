"""Étape 1 — Loading : chargement des fichiers du corpus (PDF + HTML).

Chaque document est converti en une liste d'« unités » (page PDF ou section
HTML) portant leurs métadonnées de provenance.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pymupdf  # PyMuPDF
from bs4 import BeautifulSoup

from src.config import DATA_DIR, SUPPORTED_EXTENSIONS

# Titres lisibles et URL d'origine de chaque document (affichés dans les sources).
DOCUMENT_CATALOG = {
    "01_WHO_antenatal_care_executive_summary.pdf": {
        "title": "WHO recommendations on antenatal care for a positive pregnancy experience — Executive summary (2016)",
        "url": "https://www.who.int/publications/i/item/WHO-RHR-16.12",
    },
    "02_WHO_postnatal_care_executive_summary.pdf": {
        "title": "WHO recommendations on maternal and newborn care for a positive postnatal experience — Executive summary (2022)",
        "url": "https://www.who.int/publications/i/item/9789240044074",
    },
    "03_WHO_factsheet_infant_young_child_feeding.html": {
        "title": "WHO Fact sheet — Infant and young child feeding",
        "url": "https://www.who.int/news-room/fact-sheets/detail/infant-and-young-child-feeding",
    },
    "04_WHO_factsheet_maternal_mortality.html": {
        "title": "WHO Fact sheet — Maternal mortality",
        "url": "https://www.who.int/news-room/fact-sheets/detail/maternal-mortality",
    },
    "05_WHO_factsheet_anaemia.html": {
        "title": "WHO Fact sheet — Anaemia",
        "url": "https://www.who.int/news-room/fact-sheets/detail/anaemia",
    },
}


@dataclass
class DocumentUnit:
    """Une page (PDF) ou une section (HTML) d'un document."""

    text: str
    metadata: dict = field(default_factory=dict)


def load_pdf(path: Path) -> list[DocumentUnit]:
    """Extrait le texte d'un PDF page par page avec PyMuPDF."""
    units = []
    with pymupdf.open(path) as doc:
        for page_index, page in enumerate(doc):
            # Ordre natif des blocs : respecte la mise en page en 2 colonnes
            # (sort=True mélangeait les colonnes ligne à ligne).
            text = page.get_text("text")
            units.append(
                DocumentUnit(
                    text=text,
                    metadata={"page": page_index + 1, "section": ""},
                )
            )
    return units


def load_html(path: Path) -> list[DocumentUnit]:
    """Extrait le corps d'une fiche OMS, découpé par section <h2>."""
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    body = soup.find("article", class_="sf-detail-body-wrapper") or soup.find("article") or soup.body
    for tag in body.find_all(["script", "style", "nav", "footer", "aside"]):
        tag.decompose()

    units: list[DocumentUnit] = []
    current_section, buffer = "Introduction", []

    def flush():
        if buffer:
            units.append(
                DocumentUnit(
                    text="\n".join(buffer),
                    metadata={"page": 0, "section": current_section},
                )
            )

    for el in body.find_all(["h2", "h3", "p", "li"]):
        txt = el.get_text(" ", strip=True)
        if not txt:
            continue
        if el.name == "h2":
            flush()
            current_section, buffer = txt, []
        elif el.name == "h3":
            buffer.append(f"\n{txt}")
        elif el.name == "li":
            # Évite les doublons quand un <p> est imbriqué dans un <li>
            if el.find("p"):
                continue
            buffer.append(f"- {txt}")
        else:
            if el.find_parent("li"):
                buffer.append(f"- {txt}")
            else:
                buffer.append(txt)
    flush()
    return units


def load_documents(data_dir: Path = DATA_DIR) -> list[DocumentUnit]:
    """Charge tous les documents supportés du dossier `data/`."""
    files = sorted(p for p in data_dir.iterdir() if p.suffix.lower() in SUPPORTED_EXTENSIONS)
    if not files:
        raise FileNotFoundError(f"Aucun document trouvé dans {data_dir}")

    all_units: list[DocumentUnit] = []
    for path in files:
        info = DOCUMENT_CATALOG.get(path.name, {"title": path.stem, "url": ""})
        fmt = "PDF" if path.suffix.lower() == ".pdf" else "HTML"
        units = load_pdf(path) if fmt == "PDF" else load_html(path)
        for u in units:
            u.metadata.update(
                {
                    "source": path.name,
                    "title": info["title"],
                    "url": info["url"],
                    "format": fmt,
                }
            )
        all_units.extend(units)
    return all_units


def summarize_corpus(units: list[DocumentUnit]) -> list[dict]:
    """Tableau récapitulatif : un enregistrement par document chargé."""
    summary: dict[str, dict] = {}
    for u in units:
        m = u.metadata
        row = summary.setdefault(
            m["source"],
            {
                "document": m["source"],
                "titre": m["title"],
                "format": m["format"],
                "pages_ou_sections": 0,
                "caracteres": 0,
                "url": m["url"],
            },
        )
        row["pages_ou_sections"] += 1
        row["caracteres"] += len(u.text)
    return list(summary.values())
