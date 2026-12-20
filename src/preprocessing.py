import re

import nltk
nltk.download('stopwords', quiet=True)

from nltk.corpus import stopwords

TASHKEEL = re.compile(r"[ً-ْٰ]")
NON_ARABE = re.compile(r"[^ء-ي\s]")
REPETITION = re.compile(r"(.)\1{2,}")

NEGATIONS = {"لا", "لم", "لن", "ليس", "ليست", "لست", "لسنا", "ما", "غير", "بدون",
             "لكن", "ولكن", "كلا", "بل", "إلا", "أقل", "أكثر", "ولا", "ولم", "ولن", "وليس"}


def normaliser(texte):
    texte = re.sub(r"https?://\S+|www\.\S+", " ", texte)
    texte = TASHKEEL.sub("", texte)
    texte = texte.replace("ـ", "")
    texte = re.sub("[إأآٱ]", "ا", texte)
    texte = texte.replace("ى", "ي").replace("ة", "ه")
    texte = NON_ARABE.sub(" ", texte)
    texte = REPETITION.sub(r"\1\1", texte)
    return " ".join(texte.split())


MOTS_VIDES = {normaliser(m) for m in stopwords.words("arabic")} - {normaliser(m) for m in NEGATIONS}


def nettoyer(texte):
    mots = normaliser(texte).split()
    mots = [m for m in mots if m not in MOTS_VIDES and not (m[0] == "و" and m[1:] in MOTS_VIDES)]
    return " ".join(m for m in mots if len(m) > 1)
