import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from transactions.models import Plafond, Transaction

pytestmark = pytest.mark.django_db


def depense(utilisateur, mois, montant):
    Transaction.objects.create(
        utilisateur=utilisateur, source="Wave", reference=f"{mois}-{montant}",
        montant_fcfa=montant, sens="debit", categorie="ALIM",
        date_heure=timezone.make_aware(timezone.datetime(2026, mois, 5)))


def test_alerte_quand_le_plafond_est_depasse(client):
    awa = User.objects.create_user("awa")
    depense(awa, 3, 12000)
    client.force_login(awa)
    client.post("/tableau/", {"categorie": "ALIM", "montant": "10000"})
    assert "plafond dépassé" in client.get("/tableau/").content.decode()


def test_filtre_de_periode_et_cloisonnement(client):
    awa, moussa = User.objects.create_user("awa"), User.objects.create_user("moussa")
    depense(awa, 1, 1111)
    depense(awa, 3, 3333)
    depense(moussa, 3, 7777)
    Plafond.objects.create(utilisateur=moussa, categorie="ALIM", montant_fcfa=5)
    client.force_login(awa)
    page = client.get("/tableau/?debut=2026-02&fin=2026-03").content.decode()
    assert "3\xa0333" in page and "1\xa0111" not in page and "7\xa0777" not in page
    assert "Alerte" not in page
