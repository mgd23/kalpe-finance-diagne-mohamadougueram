"""Compare des méthodes de prévision, puis prévoit juillet 2026.

Lancement depuis la racine : python -m ml.prevision
"""
from pathlib import Path

import pandas as pd

from ml.categorisation import predire

DONNEES = Path("data/kalpe_datasets")
# Les 12 catégories de type dépense
DEPENSES = ["ALIM", "RESTO", "TRANSP", "LOGEM", "FACTURE", "TELECOM",
            "SANTE", "EDUC", "LOISIR", "HABILL", "FAMILLE", "FRAIS"]

# Chaque méthode reçoit un tableau (lignes : catégories, colonnes : mois passés)
METHODES = {
    "mois dernier": lambda h: h.iloc[:, -1],
    "moyenne 3 mois": lambda h: h.iloc[:, -3:].mean(axis=1),
    "médiane 6 mois": lambda h: h.iloc[:, -6:].median(axis=1),
    "médiane 12 mois": lambda h: h.iloc[:, -12:].median(axis=1),
    "médiane de tout l'historique": lambda h: h.median(axis=1),
}
METHODE_RETENUE = "médiane de tout l'historique"


def prevoir(historique):
    return METHODES[METHODE_RETENUE](historique)


def charger_depenses():
    df = pd.read_csv(DONNEES / "transactions_train.csv").drop_duplicates()
    df["montant"] = df["montant_fcfa"].abs()
    # Catégories manquantes : complétées par le modèle
    vides = df["categorie"].isna()
    df.loc[vides, "categorie"] = [c for c, _ in predire(
        df.loc[vides, "libelle"].fillna(""), df.loc[vides, "sens"])]
    iso = pd.to_datetime(df["date_heure"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    fr = pd.to_datetime(df["date_heure"], format="%d/%m/%Y %H:%M", errors="coerce")
    df["mois"] = iso.fillna(fr).dt.to_period("M")
    return df


def main():
    df = charger_depenses()
    utilisateurs = sorted(df["user_id"].unique())
    df = df[(df["sens"] == "debit") & df["categorie"].isin(DEPENSES)]
    grille = pd.MultiIndex.from_product([utilisateurs, DEPENSES], names=["user_id", "categorie"])
    tableau = (df.groupby(["user_id", "categorie", "mois"])["montant"].sum()
               .unstack().reindex(grille).fillna(0))

    # Trois mois passés : on ne donne à la méthode que les mois antérieurs
    tests = ["2026-04", "2026-05", "2026-06"]
    print("WAPE sur avril, mai et juin 2026 (plus petit = meilleur)")
    for nom, methode in METHODES.items():
        scores = []
        for mois in tests:
            position = tableau.columns.get_loc(pd.Period(mois, "M"))
            reel = tableau.iloc[:, position]
            prevu = methode(tableau.iloc[:, :position])
            scores.append((reel - prevu).abs().sum() / reel.sum())
        detail = " ".join(f"{s:.3f}" for s in scores)
        print(f"  {nom:30} {detail}  moyenne {sum(scores) / 3:.3f}")

    print("\nDépense totale par mois en 2026, en millions de FCFA (effet des fêtes)")
    totaux = tableau.sum() / 1e6
    print(totaux[totaux.index >= pd.Period("2026-01", "M")].round(1).to_string())

    juillet = prevoir(tableau).round().astype(int).rename("montant_prevu").reset_index()
    modele = pd.read_csv(DONNEES / "modele_soumission_budget.csv")[["user_id", "categorie"]]
    sortie = modele.merge(juillet, on=["user_id", "categorie"], how="left")
    assert sortie["montant_prevu"].notna().all(), "valeurs manquantes"
    Path("predictions").mkdir(exist_ok=True)
    sortie.to_csv("predictions/budget_juillet_2026.csv", index=False)
    print("\nPrévisions écrites :", len(sortie))


if __name__ == "__main__":
    main()
