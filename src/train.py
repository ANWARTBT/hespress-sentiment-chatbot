import time

import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

df = pd.read_csv("data/processed/commentaires_train.csv", encoding="utf-8-sig")

# 80/20 : un article est soit dans train, soit dans test
cv5 = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
i_train, i_test = next(cv5.split(df, df["sentiment"], df["id_article"]))
df["partie"] = "train"
df.loc[i_test, "partie"] = "test"
df[["id_commentaire", "id_article", "partie"]].to_csv("data/processed/split.csv", index=False)
train = df[df["partie"] == "train"]


def mots():
    return TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True)


def caracteres():
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=5, sublinear_tf=True, max_features=150000)


def mots_et_caracteres():
    return FeatureUnion([("mots", mots()), ("car", caracteres())])


lr = LogisticRegression(class_weight="balanced", max_iter=1000)
svm = LinearSVC(class_weight="balanced")
foret = RandomForestClassifier(n_estimators=200, class_weight="balanced_subsample", random_state=42)

modeles = {
    "Classe majoritaire": (mots(), DummyClassifier(), {}),
    "Naive Bayes (mots)": (mots(), MultinomialNB(), {"clf__alpha": [0.01, 0.1, 0.5]}),
    "Random Forest (mots)": (mots(), foret, {"clf__min_samples_leaf": [2, 5, 10, 20]}),
    "Régression logistique (mots)": (mots(), lr, {"clf__alpha": [0.3, 1, 3, 10]}),
    "Régression logistique (mots + caractères)": (mots_et_caracteres(), lr, {"clf__alpha": [0.3, 1, 3, 10]}),
    "SVM linéaire (mots)": (mots(), svm, {"clf__C": [0.1, 0.3, 1, 3]}),
    "SVM linéaire (mots + caractères)": (mots_et_caracteres(), svm, {"clf__C": [0.1, 0.3, 1, 3]}),
}

cv3 = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=42)
resultats, entraines = [], {}
for nom, (tfidf, clf, grille) in modeles.items():
    debut = time.time()
    pipe = Pipeline([("tfidf", tfidf), ("clf", clf)])
    gs = GridSearchCV(pipe, grille, scoring="f1_macro", cv=cv3, n_jobs=3)
    gs.fit(train["texte_propre"], train["sentiment"], groups=train["id_article"])
    entraines[nom] = gs.best_estimator_
    ecart = gs.cv_results_["std_test_score"][gs.best_index_]
    resultats.append([nom, str(gs.best_params_), gs.best_score_, ecart, time.time() - debut])
    print(nom, gs.best_params_, round(gs.best_score_, 3), "+/-", round(ecart, 3), round(time.time() - debut), "s", flush=True)

res = pd.DataFrame(resultats, columns=["modele", "parametres", "f1_macro_cv", "ecart_type", "duree_s"])
res.round(4).to_csv("reports/resultats_cv.csv", index=False, encoding="utf-8-sig")
joblib.dump(entraines, "models/tous_les_modeles.joblib", compress=3)
meilleur = res.loc[res["f1_macro_cv"].idxmax(), "modele"]
joblib.dump(entraines[meilleur], "models/modele_sentiment.joblib", compress=3)
print("meilleur :", meilleur)
