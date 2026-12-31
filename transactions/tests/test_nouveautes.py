import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from transactions.models import Transaction
from transactions.tableau import evolution

pytestmark = pytest.mark.django_db


def test_seules_les_predictions_peu_sures_sont_a_verifier(client):
    awa = User.objects.create_user("awa")
    for reference, libelle, confiance in [("1", "douteux", 0.3), ("2", "certain", 0.95)]:
        Transaction.objects.create(
            utilisateur=awa, source="Wave", reference=reference, libelle=libelle,
            date_heure=timezone.now(), montant_fcfa=100, sens="debit",
            categorie="ALIM", categorie_modele="ALIM", confiance=confiance)
    client.force_login(awa)
    page = client.get("/transactions/?a_verifier=1").content.decode()
    assert "douteux" in page and "certain" not in page


def test_evolution_entre_les_deux_derniers_mois():
    totaux = {("2026-01", "ALIM"): 1000, ("2026-02", "ALIM"): 1500}
    resultat = evolution(totaux, "", "")
    assert (resultat["ecart"], resultat["categorie"], resultat["hausse"]) == (500, "ALIM", 500)
    assert evolution(totaux, "2026-02", "") is None
