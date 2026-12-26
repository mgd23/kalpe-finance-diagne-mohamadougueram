"""Catégorisation : partagé par l'entraînement et par l'application."""
import unicodedata
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

CHEMIN_MODELE = Path(__file__).with_name("modele.joblib")


def normaliser(texte):
    """Minuscules et sans accents."""
    texte = unicodedata.normalize("NFKD", str(texte).lower())
    return texte.encode("ascii", "ignore").decode()


def preparer(libelles, sens):
    """Les deux entrées du modèle, disponibles dans les trois formats de relevé."""
    return pd.DataFrame({"texte": [normaliser(l) for l in libelles], "sens": list(sens)})


@lru_cache(maxsize=1)
def charger():
    return joblib.load(CHEMIN_MODELE)


def predire(libelles, sens):
    """Renvoie une liste de couples (catégorie, confiance entre 0 et 1)."""
    modele = charger()
    probas = modele.predict_proba(preparer(libelles, sens))
    return [(str(modele.classes_[p.argmax()]), float(p.max())) for p in probas]
