from django.conf import settings
from django.db import models


CATEGORIES = ["ALIM", "RESTO", "TRANSP", "FACTURE", "TELECOM", "LOGEM", "SANTE", "EDUC",
              "LOISIR", "HABILL", "FAMILLE", "FRAIS", "EPARGNE", "RETRAIT", "REVENU"]


SEUIL_CONFIANCE = 0.6


class Transaction(models.Model):
    """Une opération d'un relevé, rattachée à un seul utilisateur."""

    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    source = models.CharField(max_length=20)
    reference = models.CharField(max_length=40, blank=True)
    date_heure = models.DateTimeField()
    libelle = models.CharField(max_length=200, blank=True)
    montant_fcfa = models.PositiveIntegerField()
    sens = models.CharField(max_length=6, choices=[("debit", "Débit"), ("credit", "Crédit")])
    categorie = models.CharField(max_length=10, blank=True)
    categorie_modele = models.CharField(max_length=10, blank=True)
    verifiee = models.BooleanField(default=False)
    confiance = models.FloatField(null=True, blank=True)

    @property
    def a_verifier(self):
        """Prédiction peu sûre que l'utilisateur n'a pas corrigée."""
        return (not self.verifiee and self.confiance is not None and self.confiance < SEUIL_CONFIANCE
                and self.categorie == self.categorie_modele)

    @property
    def confiance_pourcent(self):
        return None if self.confiance is None else round(self.confiance * 100)

    class Meta:
        ordering = ["-date_heure"]
        constraints = [
            # Une même référence ne peut être importée qu'une fois par utilisateur
            models.UniqueConstraint(
                fields=["utilisateur", "source", "reference"],
                condition=~models.Q(reference=""),
                name="reference_unique_par_utilisateur",
            )
        ]


class Correction(models.Model):
    """Ce qu'un utilisateur a appris à l'application sur un commerce."""

    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    commerce = models.CharField(max_length=200)
    categorie_initiale = models.CharField(max_length=10)
    categorie_corrigee = models.CharField(max_length=10)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "pk"]


class Plafond(models.Model):
    """Montant mensuel à ne pas dépasser dans une catégorie."""

    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    categorie = models.CharField(max_length=10)
    montant_fcfa = models.PositiveIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["utilisateur", "categorie"], name="un_plafond_par_categorie")]
