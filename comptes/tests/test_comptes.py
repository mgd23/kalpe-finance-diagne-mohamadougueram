import pytest
from django.contrib.auth.models import User

pytestmark = pytest.mark.django_db
MOT_DE_PASSE = "Un-mot-de-passe-solide-42"


def test_page_privee_redirige_un_visiteur(client):
    reponse = client.get("/")
    assert reponse.status_code == 302
    assert reponse.url.startswith("/connexion/")


def test_inscription_hache_le_mot_de_passe(client):
    reponse = client.post("/inscription/", {
        "username": "awa", "password1": MOT_DE_PASSE, "password2": MOT_DE_PASSE,
    })
    assert reponse.status_code == 302
    utilisateur = User.objects.get(username="awa")
    assert utilisateur.password != MOT_DE_PASSE
    assert utilisateur.check_password(MOT_DE_PASSE)


def test_connexion_puis_deconnexion(client):
    User.objects.create_user("moussa", password=MOT_DE_PASSE)
    client.post("/connexion/", {"username": "moussa", "password": MOT_DE_PASSE})
    assert client.get("/").status_code == 200
    client.post("/deconnexion/")
    assert client.get("/").status_code == 302
