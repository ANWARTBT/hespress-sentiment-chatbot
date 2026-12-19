"""
Nettoyage structurel du dataset Hespress.

Entrée  : data/raw/comments_*.csv et data/raw/stories_*.csv (fichiers Kaggle, jamais modifiés)
Sorties : data/processed/commentaires_clean.csv
          data/processed/articles_clean.csv
          reports/audit_nettoyage.md

Ce script corrige la FORME des données (retours à la ligne, balises HTML,
caractères invisibles, doublons, dates en arabe...). Il ne touche pas encore
au FOND du texte (tachkil, normalisation des lettres, mots vides) : ce sera
l'étape 3 (prétraitement NLP).

Lancement, depuis le dossier du projet :
    .venv/bin/python src/clean_data.py
"""

import glob
import html
import os
import re
import unicodedata

import pandas as pd

RAW = "data/raw"
OUT = "data/processed"
REPORT = "reports/audit_nettoyage.md"

# --------------------------------------------------------------------------
# 1. Chargement
# --------------------------------------------------------------------------

def load(prefix: str) -> pd.DataFrame:
    """Concatène les 11 fichiers d'une catégorie (comments_ ou stories_)."""
    files = sorted(glob.glob(os.path.join(RAW, f"{prefix}_*.csv")))
    frames = [pd.read_csv(f, encoding="utf-8").assign(fichier=os.path.basename(f)) for f in files]
    return pd.concat(frames, ignore_index=True)


# --------------------------------------------------------------------------
# 2. Nettoyage du texte des commentaires
# --------------------------------------------------------------------------

# Balises HTML réelles (<br>, <b>...). On ne touche pas à "<<" ou ">>"
# qui sont des guillemets utilisés par les lecteurs.
HTML_TAG = re.compile(r"</?(?:br|b|i|u|p|strong|em|span|div|a)\b[^>]*>", re.IGNORECASE)
# Caractères invisibles : espaces de largeur nulle, marques de direction (RTL/LTR), BOM
INVISIBLE = re.compile("[​-‏‪-‮⁦-⁩﻿�]")
# Tous les « blancs » : retours à la ligne, tabulations, espaces insécables...
WHITESPACE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    text = html.unescape(text)          # &nbsp; -> espace, &apos; -> '
    text = unicodedata.normalize("NFKC", text)  # formes de présentation arabes (ﻋﻠﻰ) -> lettres normales (على)
    text = HTML_TAG.sub(" ", text)      # <br> -> espace
    text = INVISIBLE.sub("", text)      # caractères invisibles supprimés
    text = WHITESPACE.sub(" ", text)    # \n, \t, doubles espaces -> un seul espace
    return text.strip()


def script_of(text: str) -> str:
    """Écriture dominante du commentaire : arabe, latin ou mixte."""
    n_ar = len(re.findall(r"[؀-ۿ]", text))
    n_lat = len(re.findall(r"[A-Za-zÀ-ÿ]", text))
    total = n_ar + n_lat
    if total == 0:
        return "autre"
    if n_ar / total >= 0.8:
        return "arabe"
    if n_lat / total >= 0.8:
        return "latin"
    return "mixte"


# --------------------------------------------------------------------------
# 3. Dates et auteurs des articles (écrits en arabe)
# --------------------------------------------------------------------------

# Noms des mois utilisés au Maroc (calendrier « marocain » de Hespress)
MOIS = {
    "يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ماي": 5, "يونيو": 6,
    "يوليوز": 7, "غشت": 8, "شتنبر": 9, "أكتوبر": 10, "نونبر": 11, "دجنبر": 12,
}
JOURS = {
    "الاثنين": "lundi", "الثلاثاء": "mardi", "الأربعاء": "mercredi", "الخميس": "jeudi",
    "الجمعة": "vendredi", "السبت": "samedi", "الأحد": "dimanche",
}


def parse_date(s: str) -> pd.Timestamp:
    """'الجمعة 02 أكتوبر 2020 - 23:19'  ->  2020-10-02 23:19"""
    jour, num, mois, annee, _, heure = s.split()
    h, m = heure.split(":")
    return pd.Timestamp(int(annee), MOIS[mois], int(num), int(h), int(m))


SOURCES = ("هسبريس", "هسبورت")  # Hespress, Hesport (rubrique sport)
DASH = re.compile(r"\s+[-ـ–]\s*|\s*[-ـ–]\s+")


def parse_author(a: str):
    """
    Exemples :
      'هسبريس من الرباط'          -> auteur = None,            ville = 'الرباط'
      'هسبريس - محمد الراجي'      -> auteur = 'محمد الراجي',   ville = None
      'إبراهيم مغراوي من مراكش'   -> auteur = 'إبراهيم مغراوي', ville = 'مراكش'
    """
    a = re.sub(r"\s*\(.*?\)", "", a)      # retire les crédits photo : '(صور: ...)'
    a = WHITESPACE.sub(" ", a).strip()
    ville = None
    if " من " in a:
        a, ville = a.rsplit(" من ", 1)
    parts = [p.strip() for p in DASH.split(a) if p.strip()]
    if parts and parts[0] in SOURCES:
        parts = parts[1:]
    auteur = " ".join(parts) if parts and parts[0] not in SOURCES else None
    return auteur, ville


# --------------------------------------------------------------------------
# 4. Programme principal
# --------------------------------------------------------------------------

def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    log = []  # lignes du rapport d'audit

    # ---------------- Commentaires ----------------
    c = load("comments")
    n0 = len(c)
    log.append(f"Commentaires lus : **{n0:,}** (11 fichiers)")

    c["comment"] = c["comment"].fillna("")
    avant = c["comment"]
    c["commentaire"] = avant.map(clean_text)
    c["texte_modifie"] = c["commentaire"] != avant

    stats = {
        "retours à la ligne remplacés par un espace": avant.str.contains(r"[\n\r]").sum(),
        "tabulations remplacées": avant.str.contains("\t").sum(),
        "entités HTML décodées (&nbsp;, &apos;...)": avant.str.contains(r"&(?:[a-z]+|#\d+);").sum(),
        "balises HTML retirées (<br>, <b>...)": avant.str.contains(HTML_TAG).sum(),
        "caractères invisibles retirés": avant.str.contains(INVISIBLE).sum(),
    }
    log.append("\n### Corrections du texte (nombre de commentaires concernés)")
    log += [f"- {k} : {v:,}" for k, v in stats.items()]
    log.append(f"- **total de commentaires modifiés : {c['texte_modifie'].sum():,}**")

    vides = c["commentaire"] == ""
    c = c[~vides]
    log.append("\n### Lignes supprimées")
    log.append(f"- commentaires vides : {vides.sum()}")

    dup = c.duplicated(["postId", "commentaire"], keep="first")
    c = c[~dup]
    log.append(f"- doublons (même texte sous le même article, publié deux fois) : {dup.sum():,}")

    # Variables utiles ajoutées
    c = c.rename(columns={"postId": "id_article", "topic": "rubrique"})
    c["nb_caracteres"] = c["commentaire"].str.len()
    c["nb_mots"] = c["commentaire"].str.split().str.len()
    c["ecriture"] = c["commentaire"].map(script_of)
    c["tifinagh"] = c["commentaire"].str.contains(r"[ⴰ-⵿]")
    c["nb_repetitions_texte"] = c.groupby("commentaire")["commentaire"].transform("size")
    c = c.reset_index(drop=True)
    c.insert(0, "id_commentaire", c.index + 1)
    c = c[["id_commentaire", "id_article", "rubrique", "commentaire", "score",
           "nb_caracteres", "nb_mots", "ecriture", "tifinagh",
           "nb_repetitions_texte", "texte_modifie"]]
    log.append(f"\nCommentaires conservés : **{len(c):,}** sur {n0:,}")

    # ---------------- Articles ----------------
    s = load("stories")
    s["date_publication"] = s["date"].map(parse_date)
    s["jour_semaine"] = s["date"].str.split().str[0].map(JOURS)
    s[["auteur", "ville"]] = s["author"].map(parse_author).apply(pd.Series)
    s["titre"] = s["title"].map(clean_text)
    s["texte_article"] = s["story"].map(clean_text)
    nb_com = c.groupby("id_article").size()
    s["nb_commentaires"] = s["id"].map(nb_com).fillna(0).astype(int)
    s = s.rename(columns={"id": "id_article", "topic": "rubrique", "author": "auteur_brut"})
    s = s[["id_article", "rubrique", "titre", "date_publication", "jour_semaine",
           "auteur_brut", "auteur", "ville", "texte_article", "nb_commentaires"]]
    log.append(f"\nArticles : **{len(s):,}**   dates converties : {s['date_publication'].notna().sum():,}"
               f"   sans commentaire : {(s['nb_commentaires'] == 0).sum()}")

    # ---------------- Contrôles de cohérence ----------------
    log.append("\n### Contrôles de cohérence")
    checks = {
        "chaque commentaire est relié à un article existant": c["id_article"].isin(s["id_article"]).all(),
        "la rubrique du commentaire = la rubrique de son article":
            (c["rubrique"] == c["id_article"].map(s.set_index("id_article")["rubrique"])).all(),
        "identifiants d'articles uniques": s["id_article"].is_unique,
        "plus aucun retour à la ligne dans les textes":
            not (c["commentaire"].str.contains(r"[\n\r]").any() or s["texte_article"].str.contains(r"[\n\r]").any()),
        "score toujours un nombre entier": pd.api.types.is_integer_dtype(c["score"]),
    }
    log += [f"- {'✅' if ok else '❌'} {k}" for k, ok in checks.items()]

    # ---------------- Sauvegarde ----------------
    # utf-8-sig = UTF-8 avec marqueur BOM : Excel affiche alors l'arabe correctement.
    c.to_csv(os.path.join(OUT, "commentaires_clean.csv"), index=False, encoding="utf-8-sig")
    s.to_csv(os.path.join(OUT, "articles_clean.csv"), index=False, encoding="utf-8-sig")

    # Vérification après écriture : 1 ligne de fichier = 1 commentaire
    with open(os.path.join(OUT, "commentaires_clean.csv"), encoding="utf-8-sig") as fh:
        n_lignes = sum(1 for _ in fh) - 1
    ok = n_lignes == len(c)
    log.append(f"- {'✅' if ok else '❌'} fichier final : {n_lignes:,} lignes pour {len(c):,} commentaires")

    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("# Audit du nettoyage Hespress\n\n" + "\n".join(log) + "\n")
    print("\n".join(log))


if __name__ == "__main__":
    main()
