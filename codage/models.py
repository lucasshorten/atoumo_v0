from django.conf import settings
from django.db import models


class TypeCode(models.TextChoices):
    CIM10 = "CIM10", "CIM-10"
    CCAM = "CCAM", "CCAM"


class SourceKind(models.TextChoices):
    DOCUMENT = "document", "Document"
    PARCOURS = "parcours", "Événement de parcours"


class StatutSuggestion(models.TextChoices):
    EN_ATTENTE = "en_attente", "En attente"
    VALIDEE = "validee", "Validée"
    REJETEE = "rejetee", "Rejetée"


class SuggestionCode(models.Model):
    """Proposition de code CIM-10/CCAM pour un séjour — voir CONTEXT.md.

    Référence son séjour par identifiant brut (`id_sejour`), pas par FK : le
    séjour vit dans le parquet, pas en Postgres (ADR-0003). Une suggestion
    n'est jamais supprimée : Valider/Modifier/Rejeter change son `statut`.
    """

    id_sejour = models.CharField(max_length=32, db_index=True)
    type_code = models.CharField(max_length=5, choices=TypeCode.choices)
    code = models.CharField(max_length=32)
    libelle = models.CharField(max_length=255)
    confiance = models.PositiveSmallIntegerField()
    source_kind = models.CharField(max_length=16, choices=SourceKind.choices)
    source_id = models.CharField(max_length=32)
    justification = models.TextField()
    statut = models.CharField(
        max_length=16, choices=StatutSuggestion.choices, default=StatutSuggestion.EN_ATTENTE
    )
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["id_sejour", "code"], name="unique_suggestion_per_sejour_code")
        ]

    def __str__(self):
        return f"{self.code} ({self.get_statut_display()}) — séjour {self.id_sejour}"


class CodeValide(models.Model):
    """Code CIM-10/CCAM confirmé pour un séjour — voir CONTEXT.md.

    Provient soit d'une suggestion acceptée (`suggestion_origine` renseignée,
    avec le code éventuellement corrigé si "Modifier"), soit d'un ajout
    manuel (`suggestion_origine` nul).
    """

    id_sejour = models.CharField(max_length=32, db_index=True)
    type_code = models.CharField(max_length=5, choices=TypeCode.choices)
    code = models.CharField(max_length=32)
    libelle = models.CharField(max_length=255)
    note_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="codes_valides")
    date = models.DateTimeField(auto_now_add=True)
    suggestion_origine = models.ForeignKey(
        SuggestionCode, null=True, blank=True, on_delete=models.SET_NULL, related_name="codes_issus"
    )
    supprime = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.code} — séjour {self.id_sejour}"
