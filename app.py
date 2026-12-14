"""Interface Streamlit de MamaCare — assistant RAG en santé maternelle.

Usage :  streamlit run app.py
"""
import pandas as pd
import streamlit as st

from src.chunker import chunk_documents, format_location
from src.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    GROQ_API_KEY,
    LLM_MODEL,
    SIMILARITY_THRESHOLD,
    TOP_K,
)
from src.generator import MissingAPIKeyError
from src.loader import load_documents, summarize_corpus
from src.preprocessing import preprocess_documents
from src.rag_pipeline import answer_question, ingest
from src.vector_store import index_exists, index_stats

st.set_page_config(page_title="MamaCare — Assistant RAG santé maternelle", layout="wide")

EXAMPLES = [
    "Combien de contacts prénatals l'OMS recommande-t-elle pendant la grossesse ?",
    "Jusqu'à quel âge l'allaitement exclusif est-il recommandé ?",
    "Quelles sont les principales causes de mortalité maternelle ?",
    "Quels sont les symptômes de l'anémie ?",
]



# Données en cache

@st.cache_resource(show_spinner="Construction de l'index vectoriel (première exécution)…")
def ensure_index():
    if not index_exists():
        ingest()
    return True


@st.cache_data(show_spinner=False)
def corpus_overview():
    raw = load_documents()
    clean = preprocess_documents(raw)
    chunks = chunk_documents(clean)
    return summarize_corpus(raw), clean, chunks



# Affichage d'une réponse

def render_sources(res):
    if not res.sufficient:
        st.caption(f" Aucune source citée — {res.refusal_reason}")
        return
    sources = res.cited or res.retrieved
    label = "Sources citées" if res.cited else "Sources (contexte fourni au LLM)"
    st.markdown(f"**{label}**")
    for c in sources:
        m = c.metadata
        st.markdown(
            f"- **[Source {c.rank}]** {m['title']} — *{format_location(m)}* "
            f"(`{m['source']}`) · [lien]({m['url']})"
        )


def render_diagnostic(res):
    with st.expander(f" Mode diagnostic — Top-{len(res.retrieved)} chunks récupérés", expanded=False):
        if res.translated_query:
            st.markdown(f"**Requête traduite (multi-query) :** _{res.translated_query}_")
        df = pd.DataFrame(
            [
                {
                    "rang": c.rank,
                    "score cosinus": c.score,
                    "chunk_id": c.chunk_id,
                    "document": c.metadata["source"],
                    "localisation": format_location(c.metadata),
                    "cité": "oui" if c in res.cited else "",
                }
                for c in res.retrieved
            ]
        )
        st.dataframe(df, hide_index=True, width="stretch")
        for c in res.retrieved:
            st.markdown(f"**#{c.rank} · {c.chunk_id} · score {c.score:.3f} · {format_location(c.metadata)}**")
            st.text(c.text)
        if res.messages:
            st.markdown("**Prompt envoyé au LLM**")
            st.code(res.messages[0]["content"] + "\n\n" + res.messages[1]["content"], language="text")


def render_answer(res, diagnostic: bool):
    if res.sufficient:
        st.markdown(res.answer)
    else:
        st.warning(res.answer)
    render_sources(res)
    if diagnostic:
        render_diagnostic(res)


# --------------------------------------------------------------------------- #
# Barre latérale
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.title("MamaCare")
    st.caption("Assistant documentaire RAG — santé maternelle et du nouveau-né (sources : OMS)")
    st.info(
        "Information éducative issue des recommandations de l'OMS. "
        "Ne remplace pas l'avis d'un médecin ou d'une sage-femme.",
    )
    st.subheader("Paramètres")
    top_k = st.slider("Top-k (chunks récupérés)", 1, 10, TOP_K)
    threshold = st.slider("Seuil de similarité minimal", 0.0, 1.0, SIMILARITY_THRESHOLD, 0.05)
    diagnostic = st.toggle("Mode diagnostic (afficher les chunks)", value=True)
    st.caption(f"LLM : `{LLM_MODEL}` (Groq)")
    if not GROQ_API_KEY:
        st.error("GROQ_API_KEY manquante dans .env")

    c1, c2 = st.columns(2)
    if c1.button("Effacer l'historique", width="stretch"):
        st.session_state.history = []
        st.rerun()
    if c2.button("Ré-indexer", width="stretch"):
        with st.spinner("Ré-indexation…"):
            ingest()
        corpus_overview.clear()
        st.success("Index reconstruit")

ensure_index()
st.session_state.setdefault("history", [])

tab_chat, tab_corpus = st.tabs(["Assistant", "Corpus & pipeline"])

# --------------------------------------------------------------------------- #
# Onglet 1 : chat
# --------------------------------------------------------------------------- #
with tab_chat:
    st.header("Posez votre question sur la grossesse, l'accouchement, l'allaitement…")
    if not st.session_state.history:
        st.markdown("**Exemples :**")
        cols = st.columns(2)
        for i, ex in enumerate(EXAMPLES):
            if cols[i % 2].button(ex, key=f"ex{i}", width="stretch"):
                st.session_state.pending = ex
                st.rerun()

    for item in st.session_state.history:
        with st.chat_message("user"):
            st.markdown(item.question)
        with st.chat_message("assistant"):
            render_answer(item, diagnostic)

    question = st.chat_input("Votre question (français ou anglais)…") or st.session_state.pop("pending", None)
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            try:
                with st.spinner("Recherche dans le corpus et génération…"):
                    res = answer_question(question, top_k=top_k, threshold=threshold)
                render_answer(res, diagnostic)
                st.session_state.history.append(res)
            except MissingAPIKeyError as e:
                st.error(str(e))
            except Exception as e:  # erreur réseau / API
                st.error(f"Erreur lors de la génération : {e}")

# --------------------------------------------------------------------------- #
# Onglet 2 : corpus & résultats intermédiaires
# --------------------------------------------------------------------------- #
with tab_corpus:
    summary, clean_units, chunks = corpus_overview()

    st.subheader("1. Documents chargés")
    st.dataframe(pd.DataFrame(summary), hide_index=True, width="stretch",
                 column_config={"url": st.column_config.LinkColumn("url")})

    st.subheader("2. Texte après extraction / prétraitement")
    labels = [f"{u.metadata['source']} — {format_location(u.metadata)}" for u in clean_units]
    sel = st.selectbox("Page / section", range(len(labels)), format_func=lambda i: labels[i])
    st.text_area("Texte nettoyé", clean_units[sel].text, height=220)

    st.subheader("3. Chunks et métadonnées")
    st.write(f"`chunk_size={CHUNK_SIZE}` · `chunk_overlap={CHUNK_OVERLAP}` · unité : caractères · "
             f"**{len(chunks)} chunks**")
    st.dataframe(
        pd.DataFrame([{**c.metadata, "texte": c.text} for c in chunks]).drop(columns=["url", "title"]),
        hide_index=True, width="stretch", height=300,
    )

    st.subheader("4-5. Index vectoriel")
    st.json(index_stats())
