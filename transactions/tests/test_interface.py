import pytest
from django.contrib.auth.models import User

from transactions.imports import importer

pytestmark = pytest.mark.django_db


def test_accueil_recherche_et_pages(client):
    awa = User.objects.create_user("awa")
    lignes = "".join(f"R{i},2026-03-05T10:00:00Z,Boutique {i},-1500,XOF\n" for i in range(30))
    lignes += "Z,2026-03-06T10:00:00Z,Pharmacie Mermoz,-4000,XOF\n"
    importer(awa, ("Transaction ID,Timestamp,Description,Amount,Currency\n" + lignes).encode())
    client.force_login(awa)
    assert "Prévu en 04/2026" in client.get("/").content.decode()
    assert "Page 1 sur 2" in client.get("/transactions/").content.decode()
    page = client.get("/transactions/?q=pharmacie").content.decode()
    assert "Pharmacie Mermoz" in page and "Boutique" not in page
