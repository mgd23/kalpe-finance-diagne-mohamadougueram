"""Rejoue les corrections dans l'ordre des dates.

Lancement depuis la racine : python -m ml.rejeu
"""
from collections import defaultdict
from pathlib import Path

import pandas as pd

from transactions.commerce import chercher, nom_commerce


def main():
    df = pd.read_csv("data/kalpe_datasets/corrections_utilisateurs.csv")
    df = df.sort_values("date_correction", kind="stable")

    memoire = defaultdict(list)  # une liste de corrections par utilisateur
    deja_vus = set()
    propositions, justes, devinables = [], 0, 0
    for ligne in df.itertuples():
        # 1. Proposer avec les seules corrections antérieures du même utilisateur
        trouvee = chercher(ligne.libelle, ligne.categorie_initiale, memoire[ligne.user_id])
        proposee = trouvee or ligne.categorie_initiale
        propositions.append((ligne.transaction_id, proposee))
        # La première correction d'un couple n'est pas devinable
        couple = (ligne.user_id, ligne.categorie_initiale, ligne.categorie_corrigee)
        if couple in deja_vus:
            devinables += 1
            justes += proposee == ligne.categorie_corrigee
        deja_vus.add(couple)
        # 2. Seulement ensuite, apprendre la correction
        memoire[ligne.user_id].append(
            (nom_commerce(ligne.libelle), ligne.categorie_initiale, ligne.categorie_corrigee)
        )

    Path("predictions").mkdir(exist_ok=True)
    sortie = pd.DataFrame(propositions, columns=["transaction_id", "categorie_proposee"])
    sortie.to_csv("predictions/corrections_rejeu.csv", index=False)
    print("Lignes écrites :", len(sortie))
    print(f"Taux d'apprentissage : {justes / devinables:.3f} ({justes}/{devinables})")


if __name__ == "__main__":
    main()
