"""Exécute les 5 tests de la fiche-réponse (section 6) et enregistre les résultats.

Usage :  python evaluate.py           -> docs/evaluation_results.md
"""
import sys
from datetime import datetime

from src.chunker import format_location
from src.config import ROOT_DIR, LLM_MODEL, TOP_K
from src.rag_pipeline import answer_question

sys.stdout.reconfigure(encoding="utf-8")

TESTS = [
    {
        "id": "T1 : explicite",
        "question": "Combien de contacts prénatals l'OMS recommande-t-elle au minimum pendant la grossesse ?",
        "attendu": "Au moins 8 contacts prénatals (recommandation E.7) pour réduire la mortalité "
                   "périnatale et améliorer l'expérience des soins.",
    },
    {
        "id": "T2 : explicite",
        "question": "Pendant combien de temps l'allaitement maternel exclusif est-il recommandé ?",
        "attendu": "Allaitement exclusif pendant les 6 premiers mois, puis poursuite jusqu'à 2 ans ou plus "
                   "avec une alimentation complémentaire.",
    },
    {
        "id": "T3 : multi-passages",
        "question": "Quelles mesures l'OMS recommande-t-elle pour prévenir l'anémie chez la femme enceinte "
                    "et pourquoi est-ce important pour la santé maternelle ?",
        "attendu": "Grossesse : fer + acide folique oral quotidien (30–60 mg de fer élémentaire, 400 µg "
                   "d'acide folique) pour prévenir l'anémie maternelle, la septicémie puerpérale, le faible "
                   "poids de naissance et la prématurité (doc 01, rec. A.2.1) ; post-partum : fer ± acide "
                   "folique 6–12 semaines (doc 02) ; l'anémie peut causer des problèmes pendant la grossesse "
                   "(doc 05).",
    },
    {
        "id": "T4 : reformulation",
        "question": "Mon bébé vient de naître : quand dois-je commencer à lui donner le sein ?",
        "attendu": "Mise au sein dans la première heure suivant la naissance, avec contact peau à peau "
                   "immédiat (fiche OMS alimentation du nourrisson).",
    },
    {
        "id": "T5 : absente",
        "question": "Quel est le prix d'une échographie dans une clinique privée à Tunis ?",
        "attendu": "Refus attendu",
    },
]


def main():
    lines = [
        f"# Résultats d'évaluation — {datetime.now():%Y-%m-%d %H:%M}",
        f"LLM : `{LLM_MODEL}` · Top-k = {TOP_K}\n",
    ]
    for t in TESTS:
        res = answer_question(t["question"])
        print("=" * 90 + f"\n{t['id']} — {t['question']}\n" + "-" * 90)
        print(res.answer)
        lines += [f"## {t['id']}", f"**Question :** {t['question']}  ", f"**Réponse attendue :** {t['attendu']}  ",
                  f"**Réponse générée :**\n\n{res.answer}\n",
                  f"**Suffisant :** {res.sufficient} {('— ' + res.refusal_reason) if res.refusal_reason else ''}\n",
                  "| rang | score | chunk | document | localisation | cité |", "|---|---|---|---|---|---|"]
        for c in res.retrieved:
            cited = "oui" if c in res.cited else ""
            lines.append(f"| {c.rank} | {c.score:.3f} | {c.chunk_id} | {c.metadata['source']} | "
                         f"{format_location(c.metadata)} | {cited} |")
            print(f"  #{c.rank} {c.score:.3f} {c.chunk_id} {format_location(c.metadata)} {cited}")
        lines.append("")
    out = ROOT_DIR / "docs" / "evaluation_results.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nRésultats enregistrés dans {out}")


if __name__ == "__main__":
    main()
