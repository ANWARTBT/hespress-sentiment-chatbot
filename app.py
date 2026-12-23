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
:root {
    color-scheme: light dark;
    --ink: #183153;
    --muted: #68758a;
    --line: #dce3ec;
    --accent: #315ccb;
    --teal: #20a6a6;
    --surface: #ffffff;
    --background: #f5f7fb;
}
@media (prefers-color-scheme: dark) {
    :root {
        --ink: #f4f7fc;
        --muted: #a5b2c5;
        --line: #2a3a52;
        --accent: #6b91ff;
        --teal: #39c6bc;
        --surface: #131e30;
        --background: #0b1220;
    }
}
.stApp { background: var(--background); color: var(--ink); }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 820px; padding-top: 3.2rem; padding-bottom: 3rem; }
.entete { padding: 2.1rem 2rem 1.7rem; margin-bottom: 1.35rem; border: 1px solid var(--line); border-radius: 18px; background: var(--surface); }
.entete .marque { display: flex; align-items: center; gap: .65rem; color: var(--accent); font-size: .9rem; font-weight: 650; margin-bottom: 1.15rem; }
.entete .marque span { display: inline-block; width: .55rem; height: .55rem; border-radius: 50%; background: var(--teal); }
.entete h1 { color: var(--ink); font-size: clamp(2rem, 5vw, 3rem); letter-spacing: -.045em; line-height: 1.08; margin: 0 0 .8rem; }
.entete p { color: var(--muted); font-size: 1.05rem; line-height: 1.65; max-width: 590px; margin: 0; }
.entete .langs { margin-top: 1.15rem; color: var(--muted); font-size: .88rem; }
.reperes { display: grid; grid-template-columns: repeat(3, 1fr); gap: .75rem; margin: 0 0 1.5rem; }
.repere { min-height: 75px; border: 1px solid var(--line); border-radius: 14px; padding: .9rem 1rem; background: var(--surface); }
.repere strong { display: block; color: var(--ink); font-size: .94rem; margin-bottom: .28rem; }
.repere span { color: var(--muted); font-size: .84rem; }
[data-testid="stChatMessage"] { border: 1px solid var(--line); border-radius: 16px; padding: 1rem 1.1rem; background: var(--surface); }
[data-testid="stChatInput"] { border-color: rgba(104, 200, 187, .34); border-radius: 16px; }
[data-testid="stChatInput"]:focus-within { border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }
.stCaption { color: var(--muted); }
.negatif { color: #ff8b83; font-weight: 700; } .neutre { color: #c2cbd7; font-weight: 700; } .positif { color: #68d8aa; font-weight: 700; }
.pied { border-top: 1px solid var(--line); color: var(--muted); padding-top: 1.15rem; margin-top: 2.4rem; font-size: .83rem; text-align: center; }
[data-testid="stRadio"] label { color: var(--ink); }
@media (max-width: 560px) {
    .block-container { padding: 1.3rem 1rem 2rem; }
    .entete { padding: 1.45rem 1.2rem; border-radius: 17px; }
    .reperes { grid-template-columns: 1fr; gap: .55rem; }
    .repere { min-height: auto; }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { scroll-behavior: auto !important; transition: none !important; }
}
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


st.set_page_config(page_title="Hespress · Analyse de sentiment", page_icon="🇲🇦", layout="centered")
st.markdown(STYLE, unsafe_allow_html=True)
st.html("""
<header class="entete">
  <div class="marque"><span></span> Observatoire des commentaires Hespress</div>
  <h1>Le ton des lecteurs,<br>en un commentaire.</h1>
  <p>Écrivez un message en arabe ou en darija pour découvrir le sentiment qu’il exprime.</p>
  <div class="langs">Une lecture simple : négatif, neutre ou positif.</div>
</header>
<section class="reperes" aria-label="Sentiments analysés">
  <div class="repere"><strong>Positif</strong><span>Un avis favorable</span></div>
  <div class="repere"><strong>Neutre</strong><span>Un propos descriptif</span></div>
  <div class="repere"><strong>Négatif</strong><span>Une critique ou un avis défavorable</span></div>
</section>
""")

messages = st.session_state.setdefault("messages", [])
if commentaire := st.chat_input("Écrivez un commentaire..."):
    messages.append((commentaire, repondre(commentaire)))

for commentaire, reponse in messages:
    st.html(f'<div class="bulle lecteur" dir="auto">{escape(commentaire)}</div>')
    st.html(f'<div class="bulle bot">{reponse}</div>')

st.html('<footer class="pied">Projet Hespress · Analyse automatique des commentaires en arabe et en darija</footer>')
