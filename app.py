from html import escape
from pathlib import Path

import joblib
import streamlit as st

import nltk
nltk.download('stopwords', quiet=True)
nltk.download('punkt', quiet=True)

from src.preprocessing import nettoyer

NOMS = {"negative": "négatif", "neutral": "neutre", "positive": "positif"}
STYLE = """
<style>
.entete {text-align: center; margin-bottom: 2rem}
.entete h1 {color: #FFFFFF; font-size: 2.2rem; padding: 0 0 .5rem}
.entete p {color: #A3ABC0; margin: 0}
.bulle {width: fit-content; max-width: 75%; padding: .7rem 1.1rem; border-radius: 18px; white-space: pre-wrap}
.lecteur {margin-left: auto; background: #3D5BD9; color: white; border-bottom-right-radius: 4px}
.bot {background: #1D2230; border-bottom-left-radius: 4px}
.negatif {color: #FF7B72} .neutre {color: #B6BED3} .positif {color: #56D364}
</style>
"""


@st.cache_resource
def charger_modele():
    return joblib.load(Path(__file__).parent / "models" / "modele_sentiment.joblib")


def repondre(commentaire):
    texte = nettoyer(commentaire)
    if not texte:
        return "Écrivez un commentaire en lettres arabes."
    sentiment = NOMS[charger_modele().predict([texte])[0]]
    classe = sentiment.replace("é", "e")
    return f'Ce commentaire est <b class="{classe}">{sentiment}</b>.'


st.set_page_config(page_title="Projet Python")
st.html(STYLE + """
<div class="entete">
<h1>Projet Python</h1>
<p>Analyse de sentiment des commentaires du site marocain Hespress.</p>
<p>Le modèle dit si un commentaire en arabe ou en darija est négatif, neutre ou positif.</p>
</div>
""")

messages = st.session_state.setdefault("messages", [])
if commentaire := st.chat_input("Écrivez un commentaire..."):
    messages.append((commentaire, repondre(commentaire)))

for commentaire, reponse in messages:
    st.html(f'<div class="bulle lecteur" dir="auto">{escape(commentaire)}</div>')
    st.html(f'<div class="bulle bot">{reponse}</div>')
