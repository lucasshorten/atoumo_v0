"""Point de passage après tout remplacement de `data/*.parquet` (ADR-0004 / ADR-0008).

`repository.data_dir()` bascule déjà tout seul vers `fixtures/sample_data` si
`data/` est vide — cette commande n'a donc qu'à orchestrer les étapes qui
doivent suivre un changement de données : (re)générer les événements de
parcours s'ils manquent, puis reconstruire l'index de recherche.
"""

from django.core.management import call_command
from django.core.management.base import BaseCommand

from dossier import repository


class Command(BaseCommand):
    help = "Prépare le dossier de données actif (evenement_parcours + index de recherche)."

    def handle(self, *args, **options):
        active_dir = repository.data_dir()
        self.stdout.write(f"Dossier de données actif : {active_dir}")

        if not (active_dir / "evenement_parcours.parquet").exists():
            call_command("generate_parcours_events")

        call_command("reindex_search")
