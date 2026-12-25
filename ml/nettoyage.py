from pathlib import Path
import pandas as pd

CHEMIN = Path("data/kalpe_datasets/transactions_train.csv")
SOURCES = {
    "wave": "Wave",
    "om": "Orange Money",
    "orange money": "Orange Money",
    "banque": "Banque",
    "espèces": "Espèces",
    "especes": "Espèces",
}

df = pd.read_csv(CHEMIN, encoding="utf-8")
print("Lignes au départ :", len(df))

# Doublons : on garde le premier exemplaire
df = df.drop_duplicates()
print("Après les doublons :", len(df))

# Sources : on ignore les espaces et les majuscules
df["source"] = df["source"].str.strip().str.lower().map(SOURCES)
print("Sources non reconnues :", df["source"].isna().sum())
print(df["source"].value_counts().to_string())
# Dates : deux formats, convertis séparément pour ne pas confondre jour et mois
iso = pd.to_datetime(df["date_heure"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
fr = pd.to_datetime(df["date_heure"], format="%d/%m/%Y %H:%M", errors="coerce")
df["date_heure"] = iso.fillna(fr)

print("Dates au format JJ/MM/AAAA :", fr.notna().sum())
print("Dates illisibles :", df["date_heure"].isna().sum())
print("Période :", df["date_heure"].min(), "->", df["date_heure"].max())
# Montants négatifs : le sens (debit/credit) donne déjà la direction
negatifs = df["montant_fcfa"] < 0
print("Montants négatifs :", negatifs.sum())
print(df.loc[negatifs, "sens"].value_counts().to_string())
df["montant_fcfa"] = df["montant_fcfa"].abs()
print("Montants négatifs restants :", (df["montant_fcfa"] < 0).sum())
# Libellés vides : on garde la ligne, le montant reste valable
print("Libellés vides :", df["libelle"].isna().sum())
df["libelle"] = df["libelle"].fillna("")
# Catégories manquantes : inutilisables pour apprendre, gardées pour les totaux
print("Catégories manquantes :", df["categorie"].isna().sum())
entrainement = df.dropna(subset=["categorie"])
print("Lignes pour l'entraînement :", len(entrainement))
# Montants extrêmes : on les marque sans les supprimer
mediane = df.groupby(["categorie", "type_operation"], dropna=False)["montant_fcfa"].transform("median")
df["montant_extreme"] = df["montant_fcfa"] > 30 * mediane
print("Montants extrêmes :", df["montant_extreme"].sum())