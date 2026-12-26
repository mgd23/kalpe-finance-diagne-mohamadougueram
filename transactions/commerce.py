"""Reconnaître un même commerce malgré les variantes d'écriture d'un libellé."""
import re
from difflib import SequenceMatcher

from ml.categorisation import normaliser

# Mots qui décrivent l'opération ou le quartier, pas le commerce
MOTS_OPERATION = {"achat", "paiement", "paiemnt", "paie", "marchand", "marc", "cb", "chez"}
QUARTIERS = {"pikine", "ouakam", "rufisque", "colobane", "mermoz", "yoff", "almadies", "ngor",
             "parcelles", "keur", "massar", "guediawaye", "plateau", "medina"}
SEUIL = 0.75


def nom_commerce(libelle):
    mots = re.findall(r"[a-z]+", normaliser(libelle))
    utiles = [m for m in mots if m not in MOTS_OPERATION and m not in QUARTIERS]
    return " ".join(utiles or mots)


def meme_commerce(a, b):
    """a et b sont des noms déjà nettoyés par nom_commerce."""
    if not a or not b:
        return False
    mots_a, mots_b = a.split(), b.split()
    # Abréviations : « ba serv » désigne « ba services »
    if len(mots_a) == len(mots_b) and all(
        x.startswith(y) or y.startswith(x) for x, y in zip(mots_a, mots_b)
    ):
        return True
    return SequenceMatcher(None, a, b).ratio() >= SEUIL


def chercher(libelle, categorie_initiale, corrections):
    """Catégorie corrigée pour ce commerce, ou None.

    corrections : liste de (nom, initiale, corrigée), de la plus ancienne à la plus récente.
    """
    nom = nom_commerce(libelle)
    for nom_corrige, initiale, corrigee in reversed(corrections):
        if initiale == categorie_initiale and meme_commerce(nom, nom_corrige):
            return corrigee
    return None
