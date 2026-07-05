from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVectorField
from django.db import models


class SourceKind(models.TextChoices):
    DOCUMENT = "document", "Document"
    PARCOURS = "parcours", "Événement de parcours"
    MEDICAMENT = "medicament", "Médicament"


class SearchEntry(models.Model):
    """Index de recherche plein texte, dérivé et reconstructible (ADR-0008).

    Jamais une source de vérité : entièrement reconstruit depuis les
    `.parquet` par la commande `reindex_search`. Si cette table est vidée et
    régénérée, aucune donnée n'est perdue.
    """

    id_patient = models.CharField(max_length=32, db_index=True)
    id_sejour = models.CharField(max_length=32, db_index=True)
    source_kind = models.CharField(max_length=16, choices=SourceKind.choices)
    source_id = models.CharField(max_length=32)
    module = models.CharField(max_length=32)
    label = models.CharField(max_length=255)
    texte = models.TextField()
    search_vector = SearchVectorField(null=True)

    class Meta:
        indexes = [GinIndex(fields=["search_vector"])]

    def __str__(self):
        return f"{self.source_kind}:{self.source_id}"
