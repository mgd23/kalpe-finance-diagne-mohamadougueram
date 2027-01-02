import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from transactions.models import Transaction
from transactions.solutions import preparer_fetes

pytestmark = pytest.mark.django_db


def test_epargne_conseillee_avant_une_fete():
    totaux = {(m, "ALIM"): 100 for m in ["2025-04", "2025-05", "2025-07", "2025-09", "2025-11", "2026-02"]}
    totaux[("2025-10", "EDUC")] = 900
    rentree = next(f for f in preparer_fetes(totaux) if f["nom"] == "Rentrée scolaire")
    assert (rentree["surcout"], rentree["reste"], rentree["par_mois"]) == (800, 8, 100)


def test_une_operation_confirmee_sort_de_la_file(client):
    awa = User.objects.create_user("awa")
    t = Transaction.objects.create(
        utilisateur=awa, source="Wave", reference="1", libelle="Station Shop", sens="debit",
        date_heure=timezone.now(), montant_fcfa=500, categorie="RESTO",
        categorie_modele="RESTO", confiance=0.4)
    client.force_login(awa)
    client.post("/verification/", {"pk": t.pk, "categorie": "RESTO"})
    assert "Tout est vérifié" in client.get("/verification/").content.decode()
    client.force_login(User.objects.create_user("moussa"))
    assert client.post("/verification/", {"pk": t.pk, "categorie": "ALIM"}).status_code == 404
    assert client.get("/simulateur/").status_code == client.get("/fetes/").status_code == 200
