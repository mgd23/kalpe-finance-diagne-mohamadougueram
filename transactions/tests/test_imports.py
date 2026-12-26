import pytest
from django.contrib.auth.models import User

from transactions.imports import importer
from transactions.models import Transaction

pytestmark = pytest.mark.django_db

ENTETE_WAVE = "Transaction ID,Timestamp,Description,Amount,Currency\n"
FEVRIER = "WV1,2026-02-10T10:00:00Z,Loyer,-90000,XOF\n"
MARS = "WV2,2026-03-05T10:00:00Z,Pharmacie,-4000,XOF\n"


@pytest.fixture
def awa():
    return User.objects.create_user("awa")


def test_mars_present_dans_deux_fichiers_compte_une_fois(awa):
    assert importer(awa, (ENTETE_WAVE + FEVRIER + MARS).encode())[:2] == (2, 0)
    assert importer(awa, (ENTETE_WAVE + MARS).encode())[:2] == (0, 1)
    assert Transaction.objects.filter(utilisateur=awa).count() == 2


def test_orange_money_en_cp1252(awa):
    texte = ("Référence;Date;Opération;Libellé;Sens;Montant\n"
             "OM1;20/01/2026 10:34;retrait;Guédiawaye;Débit;8 600 FCFA\n")
    assert importer(awa, texte.encode("cp1252")) == (1, 0, [])
    t = Transaction.objects.get()
    assert (t.montant_fcfa, t.sens, t.libelle) == (8600, "debit", "Guédiawaye")


def test_banque_sans_identifiant(awa):
    texte = ("RELEVE DE COMPTE;U1\nPériode;x\n\nDate opération;Libellé;Débit;Crédit\n"
             "01/01/2026;Agios;875,00;\n01/01/2026;Agios;875,00;\n"
             "26/06/2026;Virement salaire;;463 500,00\n")
    contenu = texte.encode("utf-8-sig")
    assert importer(awa, contenu) == (3, 0, [])
    assert importer(awa, contenu) == (0, 3, [])


def test_ligne_rejetee_avec_motif(awa):
    texte = ENTETE_WAVE + "WV3,pas-une-date,X,-100,XOF\n" + MARS
    ajoutees, _, rejets = importer(awa, texte.encode())
    assert ajoutees == 1
    assert rejets[0][0] == 2 and "date illisible" in rejets[0][1]


def test_chaque_transaction_recoit_une_categorie_et_une_confiance(awa):
    importer(awa, (ENTETE_WAVE + FEVRIER + MARS).encode())
    for t in Transaction.objects.all():
        assert t.categorie
        assert 0 <= t.confiance <= 1
