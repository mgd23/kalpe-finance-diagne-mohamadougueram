"""Valide, entraîne et sauvegarde le modèle, puis prédit le jeu de test.

Lancement depuis la racine : python -m ml.entrainer
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from ml.categorisation import CHEMIN_MODELE, predire, preparer

DONNEES = Path("data/kalpe_datasets")


def construire():
    entrees = ColumnTransformer([
        ("libelle", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=5), "texte"),
        ("sens", OneHotEncoder(handle_unknown="ignore"), ["sens"]),
    ])
    # log_loss permet d'obtenir une probabilité, utilisée comme score de confiance
    classifieur = SGDClassifier(loss="log_loss", alpha=1e-6, random_state=42, n_jobs=-1)
    return Pipeline([("entrees", entrees), ("classifieur", classifieur)])


def main():
    df = pd.read_csv(DONNEES / "transactions_train.csv")
    df = df.drop_duplicates().dropna(subset=["categorie"])
    X, y = preparer(df["libelle"].fillna(""), df["sens"]), df["categorie"].reset_index(drop=True)

    scores = []
    decoupage = GroupKFold(n_splits=5).split(X, y, groups=df["user_id"])
    for numero, (app, val) in enumerate(decoupage, start=1):
        modele = construire().fit(X.iloc[app], y.iloc[app])
        scores.append(f1_score(y.iloc[val], modele.predict(X.iloc[val]), average="macro"))
        print(f"Pli {numero} : F1 macro = {scores[-1]:.3f}", flush=True)
    print(f"Moyenne : {sum(scores) / len(scores):.3f}")

    joblib.dump(construire().fit(X, y), CHEMIN_MODELE, compress=3)
    print(f"Modèle enregistré : {CHEMIN_MODELE.stat().st_size / 1e6:.1f} Mo")

    test = pd.read_csv(DONNEES / "transactions_test.csv")
    resultats = predire(test["libelle"].fillna(""), test["sens"])
    sortie = pd.DataFrame({
        "transaction_id": test["transaction_id"],
        "categorie_predite": [categorie for categorie, _ in resultats],
    })
    Path("predictions").mkdir(exist_ok=True)
    sortie.to_csv("predictions/categories_test.csv", index=False)
    print("Prédictions écrites :", len(sortie))


if __name__ == "__main__":
    main()
