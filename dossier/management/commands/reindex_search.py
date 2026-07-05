"""Reconstruit l'index de recherche Postgres FTS depuis les `.parquet` (ADR-0008).

Index dérivé et reconstructible : jamais une source de vérité. Rattaché à
`import_data` plutôt qu'automatique ou paresseux par requête, car c'est une
opération globale sur tout `data/`.
"""

from django.contrib.postgres.search import SearchVector
from django.core.management.base import BaseCommand
from django.db import transaction

from dossier import repository
from dossier.textutils import strip_html
from search.models import SearchEntry


class Command(BaseCommand):
    help = "Reconstruit l'index de recherche Postgres FTS depuis les .parquet."

    def handle(self, *args, **options):
        entries = []
        for id_sejour in repository.list_all_sejour_ids():
            sejour = repository.get_sejour(id_sejour)
            if sejour is None:
                continue

            for document in repository.list_documents(id_sejour):
                entries.append(
                    SearchEntry(
                        id_patient=sejour.id_patient,
                        id_sejour=id_sejour,
                        source_kind="document",
                        source_id=document.id_document,
                        module="documents",
                        label=document.titre,
                        texte=f"{document.titre} {strip_html(document.texte_affichage)}",
                    )
                )

            for event in repository.list_evenements_parcours(id_sejour):
                entries.append(
                    SearchEntry(
                        id_patient=sejour.id_patient,
                        id_sejour=id_sejour,
                        source_kind="parcours",
                        source_id=event.id_evenement,
                        module="parcours",
                        label=event.titre,
                        texte=f"{event.titre} {event.detail or ''}",
                    )
                )

            for medicament in repository.list_medicaments(id_sejour):
                label = f"{medicament.atc} ({medicament.voie_administration})"
                entries.append(
                    SearchEntry(
                        id_patient=sejour.id_patient,
                        id_sejour=id_sejour,
                        source_kind="medicament",
                        source_id=medicament.id_medicament,
                        module="medicaments",
                        label=label,
                        texte=f"{label} {medicament.commentaire or ''}",
                    )
                )

        with transaction.atomic():
            SearchEntry.objects.all().delete()
            SearchEntry.objects.bulk_create(entries)
            SearchEntry.objects.update(search_vector=SearchVector("texte", config="french"))

        self.stdout.write(self.style.SUCCESS(f"{len(entries)} entrées indexées"))
