import pytest
from django.contrib.auth.models import User

from transactions.commerce import meme_commerce, nom_commerce
from transactions.imports import importer
from transactions.models import Transaction

pytestmark = pytest.mark.django_db

ENTETE = "Transaction ID,Timestamp,Description,Amount,Currency\n"


def releve(reference, libelle):
    return (ENTETE + f"{reference},2026-03-05T10:00:00Z,{libelle},-2000,XOF\n").encode()


def corriger_en_habill(client, utilisateur):
    importer(utilisateur, releve("WV1", "ACHAT TANGANA SY"))
    t = Transaction.objects.get(utilisateur=utilisateur)
    client.force_login(utilisateur)
    client.post(f"/transactions/{t.pk}/", {"categorie": "HABILL"})


def test_les_variantes_dun_libelle_designent_le_meme_commerce():
    assert meme_commerce(nom_commerce("CB Tangana Sy Pikine"), nom_commerce("ACHAT TANGANA SY"))
    assert not meme_commerce(nom_commerce("Fast Food Mermoz"), nom_commerce("Tangana Sy"))


def test_loperation_suivante_prend_la_categorie_corrigee(client):
    awa = User.objects.create_user("awa")
    corriger_en_habill(client, awa)
    importer(awa, releve("WV2", "Paiement Tangana Sy"))
    assert Transaction.objects.get(utilisateur=awa, reference="WV2").categorie == "HABILL"


def test_la_correction_reste_limitee_a_son_auteur(client):
    corriger_en_habill(client, User.objects.create_user("awa"))
    moussa = User.objects.create_user("moussa")
    importer(moussa, releve("WV2", "Paiement Tangana Sy"))
    assert Transaction.objects.get(utilisateur=moussa).categorie != "HABILL"


def test_on_ne_corrige_pas_la_transaction_dun_autre(client):
    awa = User.objects.create_user("awa")
    importer(awa, releve("WV1", "ACHAT TANGANA SY"))
    t = Transaction.objects.get()
    client.force_login(User.objects.create_user("moussa"))
    assert client.post(f"/transactions/{t.pk}/", {"categorie": "HABILL"}).status_code == 404
