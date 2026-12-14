# MamaCare — Assistant RAG en santé maternelle

Mini-projet **RAG (Retrieval-Augmented Generation)** 

MamaCare répond aux questions sur la **grossesse, les soins prénatals et postnatals, l'allaitement, l'alimentation du nourrisson, l'anémie et la mortalité maternelle**, **uniquement** à partir de documents officiels de l'**OMS**. Chaque réponse cite ses sources (document + page ou section). Si le corpus ne contient pas l'information, l'assistant le signale au lieu d'inventer une réponse.

> Remarque : outil éducatif : il ne remplace pas l'avis d'un médecin ou d'une sage-femme.

---

## 1. Corpus documentaire (`data/`)

| # | Document | Format | Taille | Source |
|---|---|---|---|---|
| 01 | WHO recommendations on antenatal care for a positive pregnancy experience — Executive summary (2016) | PDF | 10 pages | https://www.who.int/publications/i/item/WHO-RHR-16.12 |
| 02 | WHO recommendations on maternal and newborn care for a positive postnatal experience — Executive summary (2022) | PDF | 12 pages | https://www.who.int/publications/i/item/9789240044074 |
| 03 | WHO Fact sheet — Infant and young child feeding | HTML | 6 sections (≈ 5 pages) | https://www.who.int/news-room/fact-sheets/detail/infant-and-young-child-feeding |
| 04 | WHO Fact sheet — Maternal mortality | HTML | ≈ 4 pages | https://www.who.int/news-room/fact-sheets/detail/maternal-mortality |
| 05 | WHO Fact sheet — Anaemia | HTML | 8 sections (≈ 3 pages) | https://www.who.int/news-room/fact-sheets/detail/anaemia |

Total : environ 34 pages, en anglais. Les documents de l'OMS sont publiés sous licence **CC BY-NC-SA 3.0 IGO**, ce qui autorise leur réutilisation non commerciale avec citation de la source.

---

## 2. Architecture du pipeline

```
data/ (PDF + HTML)
  │ 1. Loading ............ src/loader.py         load_documents(), load_pdf(), load_html()
  │ 2. Preprocessing ...... src/preprocessing.py  preprocess_documents(), clean_text()
  │ 3. Chunking ........... src/chunker.py        chunk_documents()
  │ 4. Embeddings ......... src/embeddings.py     embed_texts(), embed_query()
  │ 5. Indexing ........... src/vector_store.py   build_index(), index_stats()
  ▼
chroma_db/ (ChromaDB, HNSW cosinus)
  │ 6. Retrieval .......... src/retriever.py      retrieve()  (+ translate_query() dans generator.py)
  │ 7. Augmentation ....... src/prompt_builder.py build_prompt(), format_context()
  │ 8. Generation ......... src/generator.py      generate_answer(), extract_cited_sources()
  ▼
Réponse + sources ......... src/rag_pipeline.py   answer_question()  →  app.py (Streamlit)
```

| Étape | Choix | Justification |
|---|---|---|
| Interface | **Streamlit** | Chat, historique de session et mode diagnostic en quelques lignes de Python |
| Parsing | **PyMuPDF** + **BeautifulSoup** | PyMuPDF est rapide, donne les numéros de page et respecte les colonnes ; BeautifulSoup extrait les fiches OMS en HTML section par section |
| Chunking | **LangChain `RecursiveCharacterTextSplitter`** structurel (600 caractères, chevauchement de 100) | Séparateurs regex qui coupent **avant chaque code de recommandation OMS** (`A.2.1:`, `E.7:`, `42.`) : une recommandation n'est plus noyée parmi d'autres (le passage cherché pour T1 passe du rang 48 au rang 1) |
| Embeddings | **Sentence Transformers `paraphrase-multilingual-MiniLM-L12-v2`** (384 dimensions) | Gratuit, tourne en local, multilingue. Comparé à `multilingual-e5-small` et `-base`, il donne des rangs aussi bons, avec une **meilleure séparation des scores** : 0,66 ou plus pour une question couverte, 0,46 pour une question hors corpus. Le seuil de refus reste donc fiable |
| Retrieval | **Multi-query** : question d'origine + traduction anglaise (Groq `openai/gpt-oss-20b`), fusion par meilleur score, Top-k = 5 | Corrige la faiblesse de la recherche français → anglais (corpus en anglais) |
| Vector store | **ChromaDB** persistant (HNSW, cosinus) | Aucun serveur à installer ; stocke les métadonnées avec les vecteurs |
| LLM | **Groq API — `openai/gpt-oss-120b`** | Gratuit, très rapide, bonne qualité en français |
| Refus | Seuil de similarité cosinus **0,50** + marqueur `INFO_INSUFFISANTE` | Double garde-fou contre les hallucinations |

---

## 3. Installation

Prérequis : **Python 3.10 ou plus récent** et une clé API Groq gratuite (https://console.groq.com/keys).

```bash
git clone https://github.com/hibaibraham/mamacare-rag.git
cd mamacare-rag

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt

# Configuration de la clé API (jamais commitée : .env est dans .gitignore)
copy .env.example .env        # Windows   (cp .env.example .env sous Linux/macOS)
# puis éditez .env et remplacez la valeur de GROQ_API_KEY
```

## 4. Lancement

```bash
# 1) Construire l'index et afficher les résultats intermédiaires (étapes 1 à 5)
python ingest.py

# 2) Lancer l'interface
streamlit run app.py

# 3) (optionnel) Lancer les 5 tests de la fiche-réponse → docs/evaluation_results.md
python evaluate.py
```

Le notebook [`notebooks/pipeline_demo.ipynb`](notebooks/pipeline_demo.ipynb) montre les 8 étapes du pipeline une par une, avec leurs sorties. Il appelle directement les fonctions de `src/`, sans dupliquer de code. Il est consultable tel quel sur GitHub ; pour le ré-exécuter : `jupyter notebook notebooks/pipeline_demo.ipynb` (ou l'ouvrir dans VS Code).

Au premier lancement, le modèle d'embedding (environ 470 Mo) est téléchargé depuis Hugging Face. Si l'index n'existe pas encore, l'application le construit automatiquement.

## 5. Fonctionnalités

- **Chat** : vous posez une question et obtenez une réponse en français, avec les citations `[Source n]` et la liste des sources (document, page ou section, lien).
- **Mode diagnostic** : affiche les Top-k chunks récupérés avec leur score cosinus et le prompt complet envoyé au LLM.
- **Information insuffisante** : la réponse est refusée si le meilleur chunk a un score inférieur au seuil, ou si le LLM juge le contexte insuffisant.
- **Historique** des échanges conservé pendant la session, avec un bouton pour l'effacer.
- **Onglet « Corpus & pipeline »** : documents chargés, texte nettoyé, chunks avec leurs métadonnées et statistiques de l'index.
-  Top-k et seuil de similarité réglables depuis la barre latérale.

## 6. Structure du dépôt

```
mamacare-rag/
├── app.py               # Interface Streamlit
├── ingest.py            # Construction de l'index + affichage des étapes 1 à 5
├── evaluate.py          # Tests T1 à T5 de la fiche-réponse
├── notebooks/
│   └── pipeline_demo.ipynb  # Démonstration des étapes 1 à 8 (appelle src/)
├── requirements.txt
├── .env.example         # Modèle de configuration (sans secret)
├── data/                # Corpus OMS (5 documents)
├── docs/                # Brouillon de la fiche-réponse et résultats des tests
└── src/
    ├── config.py        # Paramètres (chunk_size, top_k, modèles…)
    ├── loader.py        # 1. Loading
    ├── preprocessing.py # 2. Parsing & preprocessing
    ├── chunker.py       # 3. Chunking & métadonnées
    ├── embeddings.py    # 4. Embeddings
    ├── vector_store.py  # 5. Indexing & storage
    ├── retriever.py     # 6. Retrieval
    ├── prompt_builder.py# 7. Context augmentation
    ├── generator.py     # 8. Answer generation
    └── rag_pipeline.py  # Orchestration
```
