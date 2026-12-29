"""Crée le compte de démonstration avec quelques transactions fictives."""
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from transactions.imports import importer


class Command(BaseCommand):
    help = "Crée le compte de démonstration (sans effet s'il existe déjà)."

    def handle(self, *args, **options):
        utilisateur, cree = User.objects.get_or_create(username="demo")
        if cree:
            utilisateur.set_password("Kalpe-Demo-2026")
            utilisateur.save()
        releve = Path(settings.BASE_DIR) / "demo" / "releve_wave_demo.csv"
        ajoutees, _, _ = importer(utilisateur, releve.read_bytes())
        self.stdout.write(f"Compte demo prêt, {ajoutees} transaction(s) ajoutée(s).")
