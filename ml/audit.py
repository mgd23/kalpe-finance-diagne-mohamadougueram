from pathlib import Path
import pandas as pd

CHEMIN = Path("data/kalpe_datasets/transactions_train.csv")
df = pd.read_csv(CHEMIN, encoding="utf-8")

print("Lignes :", len(df))
print("Doublons exacts :", df.duplicated().sum())
print("Identifiants en double :", df["transaction_id"].duplicated().sum())

print("\nValeurs manquantes :")
print(df.isna().sum())

print("\nÉcritures de la source :")
print(df["source"].value_counts().to_string())

print("\nMontants négatifs :", (df["montant_fcfa"] < 0).sum())
print("Montants nuls :", (df["montant_fcfa"] == 0).sum())
print(df["montant_fcfa"].quantile([0.5, 0.99, 0.999, 1.0]).to_string())

# Remplace chaque chiffre par 9 pour révéler les formats de date
print("\nFormats de date :")
formes = df["date_heure"].str.replace(r"\d", "9", regex=True)
print(formes.value_counts().to_string())