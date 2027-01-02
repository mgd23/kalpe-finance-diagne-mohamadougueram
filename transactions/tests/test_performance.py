import time

import pytest
from django.contrib.auth.models import User

from transactions.imports import importer

pytestmark = pytest.mark.django_db


def test_import_de_1000_lignes_en_moins_de_10_secondes():
    lignes = "".join(
        f"P{i},2026-03-05T10:00:00Z,Boutique Diallo {i},-{500 + i},XOF\n" for i in range(1000))
    contenu = ("Transaction ID,Timestamp,Description,Amount,Currency\n" + lignes).encode()
    debut = time.perf_counter()
    ajoutees, _, rejets = importer(User.objects.create_user("perf"), contenu)
    assert (ajoutees, rejets) == (1000, [])
    assert time.perf_counter() - debut < 10
