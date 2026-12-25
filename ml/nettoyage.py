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