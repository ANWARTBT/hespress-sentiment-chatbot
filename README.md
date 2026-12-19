# Analyse de sentiment des commentaires Hespress

Projet de machine learning (module Python, M1) : classer les commentaires des lecteurs du site marocain Hespress en **positif, négatif ou neutre**.

**Résultat :** régression logistique sur TF-IDF (mots et caractères), F1 macro de 0,73 sur le test et de 0,66 sur le jeu de contrôle.

## Contenu

```
app.py             chatbot
notebooks/         7 notebooks, à lire dans l'ordre
src/               nettoyage, étiquetage et entraînement
models/            modèles entraînés
data/              données étiquetées et jeu de contrôle
reports/           rapport, slides, figures et résultats
```

## Installation (Python 3.12)

Mac / Linux :

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Windows :

```bash
py -3.12 -m venv .venv
.venv\Scripts\activate
```

Puis :

```bash
pip install -r requirements.txt
python -m nltk.downloader stopwords
python -m ipykernel install --user --name hespress --display-name "Python (Hespress)"
```

## Lancer le chatbot

```bash
streamlit run app.py
```

## Notebooks

Choisir le noyau **« Python (Hespress) »**. Les notebooks 03 à 07 fonctionnent directement.

Pour 01 et 02, télécharger les [données Kaggle](https://www.kaggle.com/datasets/tariqmassaoudi/hespress) (licence CC0), placer les 22 fichiers CSV dans `data/raw/`, puis lancer :

```bash
python src/clean_data.py
```

Pour refaire l'étiquetage et l'entraînement : `python src/labeling.py`, notebook 03, puis `python src/train.py`.

Ne pas supprimer `data/processed/jeu_controle.csv` : aucun script ne peut le recréer.
