import pandas as pd
from django.utils import timezone

from ml.prevision import DEPENSES, prevoir

from .models import Transaction


def prevision(utilisateur):
    """Renvoie (mois prévu, montants par catégorie, total) ou None sans données."""
    lignes = Transaction.objects.filter(utilisateur=utilisateur).values_list(
        "date_heure", "categorie", "montant_fcfa", "sens")
    df = pd.DataFrame(list(lignes), columns=["date", "categorie", "montant", "sens"])
    if df.empty:
        return None
    df["mois"] = [pd.Period(timezone.localtime(d).strftime("%Y-%m"), "M") for d in df["date"]]
    mois = pd.period_range(df["mois"].min(), df["mois"].max(), freq="M")
    depenses = df[(df["sens"] == "debit") & df["categorie"].isin(DEPENSES)]
    # Un mois sans dépense dans une catégorie compte pour zéro
    tableau = (depenses.groupby(["categorie", "mois"])["montant"].sum().unstack()
               .reindex(index=DEPENSES, columns=mois).fillna(0))
    prevus = prevoir(tableau).round().astype(int)
    suivant = (mois[-1] + 1).strftime("%m/%Y")
    return suivant, list(prevus.items()), int(prevus.sum())
