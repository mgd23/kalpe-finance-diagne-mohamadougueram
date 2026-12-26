import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from transactions.budget import prevision
from transactions.models import Transaction

pytestmark = pytest.mark.django_db


def test_prevision_mediane_des_mois_passes():
    awa = User.objects.create_user("awa")
    for mois, montant in [(1, 1000), (2, 3000), (3, 90000)]:
        Transaction.objects.create(
            utilisateur=awa, source="Wave", reference=str(mois), montant_fcfa=montant,
            date_heure=timezone.make_aware(timezone.datetime(2026, mois, 5)),
            sens="debit", categorie="ALIM",
        )
    mois, montants, total = prevision(awa)
    assert mois == "04/2026"
    assert dict(montants)["ALIM"] == 3000  # la valeur extrême ne pèse pas
    assert total == 3000


def test_prevision_sans_donnees(client):
    client.force_login(User.objects.create_user("awa"))
    assert "Importez" in client.get("/prevision/").content.decode()
