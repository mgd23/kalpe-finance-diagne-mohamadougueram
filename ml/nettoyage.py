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