import pandas as pd
import torch
from transformers import pipeline

MODELE = "CAMeL-Lab/bert-base-arabic-camelbert-mix-sentiment"
N = 40000

df = pd.read_csv("data/processed/commentaires_prep.csv", encoding="utf-8-sig")

# meme proportion de chaque rubrique que dans les donnees completes
ech = df.groupby("rubrique").sample(frac=N / len(df), random_state=42)
ech = ech.sort_values("nb_mots_propre")

device = "mps" if torch.backends.mps.is_available() else "cpu"
modele = pipeline("text-classification", model=MODELE, device=device)

textes = ech["commentaire"].tolist()
resultats = []
for i in range(0, len(textes), 2000):
    resultats += modele(textes[i:i + 2000], batch_size=32, truncation=True, max_length=256)
    print(len(resultats), "/", len(textes), flush=True)

ech["sentiment"] = [r["label"] for r in resultats]
ech["confiance"] = [round(r["score"], 4) for r in resultats]
ech.sort_values("id_commentaire").to_csv("data/processed/commentaires_labeled.csv", index=False, encoding="utf-8-sig")
