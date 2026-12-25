import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from transactions.models import Transaction

pytestmark = pytest.mark.django_db


@pytest.fixture
def transaction_de_b():
    b = User.objects.create_user("b")
    return Transaction.objects.create(
        utilisateur=b, source="Wave", date_heure=timezone.now(),
        libelle="secret de B", montant_fcfa=1000, sens="debit",
    )


def test_a_ne_peut_pas_ouvrir_la_transaction_de_b(client, transaction_de_b):
    client.force_login(User.objects.create_user("a"))
    assert client.get(f"/transactions/{transaction_de_b.pk}/").status_code == 404


def test_la_liste_de_a_ne_montre_pas_les_donnees_de_b(client, transaction_de_b):
    client.force_login(User.objects.create_user("a"))
    assert "secret de B" not in client.get("/transactions/").content.decode()


def test_b_voit_sa_transaction(client, transaction_de_b):
    client.force_login(transaction_de_b.utilisateur)
    assert client.get(f"/transactions/{transaction_de_b.pk}/").status_code == 200
