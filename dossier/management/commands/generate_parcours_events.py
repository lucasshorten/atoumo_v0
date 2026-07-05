"""Génère data/evenement_parcours.parquet (ADR-0001).

Le dataset PARHAF réel n'a qu'une ligne de `mouvement` par séjour, alors que
le module Parcours affiche un chemin de plusieurs événements typés
(Admission/Mouvement/Acte/Consultation/Sortie). Cette commande synthétise ce
fichier à partir de `sejour`, `mouvement` et `document` — voir l'ADR-0001 pour
le schéma cible. Idempotente : régénère tout le fichier à chaque exécution
(table dérivée, pas une source de vérité).
"""

from __future__ import annotations

import re

import pandas as pd
from django.core.management.base import BaseCommand

from dossier import repository

TITLE_DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})$")


def _document_event_type(type_document: str) -> str:
    lowered = type_document.lower()
    if "consultation" in lowered:
        return "Consultation"
    return "Acte"


def _document_date(document, fallback):
    match = TITLE_DATE_RE.search(document.titre)
    if match:
        return pd.Timestamp(match.group(1))
    return fallback


class Command(BaseCommand):
    help = "Génère data/evenement_parcours.parquet à partir de sejour/mouvement/document."

    def handle(self, *args, **options):
        rows = []
        next_id = 1

        def add(id_patient, id_sejour, date_evenement, type_evenement, titre, detail, lieu, acteur):
            nonlocal next_id
            rows.append(
                {
                    "id_evenement": f"EVT{next_id:06d}",
                    "id_patient": id_patient,
                    "id_sejour": id_sejour,
                    "date_evenement": date_evenement,
                    "type_evenement": type_evenement,
                    "titre": titre,
                    "detail": detail,
                    "lieu": lieu,
                    "acteur": acteur,
                }
            )
            next_id += 1

        for id_sejour in repository.list_all_sejour_ids():
            sejour = repository.get_sejour(id_sejour)
            if sejour is None:
                continue

            add(
                sejour.id_patient,
                sejour.id_sejour,
                sejour.date_entree,
                "Admission",
                f"Admission en {sejour.specialite.title()}",
                None,
                sejour.uf_entree,
                None,
            )

            for mouvement in repository.list_mouvements(id_sejour):
                add(
                    sejour.id_patient,
                    sejour.id_sejour,
                    mouvement.date_entree,
                    "Mouvement",
                    f"Mouvement vers UF {mouvement.uf}",
                    None,
                    mouvement.uf,
                    None,
                )

            for document in repository.list_documents(id_sejour):
                add(
                    sejour.id_patient,
                    sejour.id_sejour,
                    _document_date(document, sejour.date_sortie or sejour.date_entree),
                    _document_event_type(document.type_document),
                    document.titre,
                    document.type_document,
                    None,
                    None,
                )

            if sejour.date_sortie is not None:
                add(
                    sejour.id_patient,
                    sejour.id_sejour,
                    sejour.date_sortie,
                    "Sortie",
                    f"Sortie ({sejour.uf_sortie})",
                    None,
                    sejour.uf_sortie,
                    None,
                )

        df = pd.DataFrame(rows).sort_values(["id_sejour", "date_evenement"])
        out_path = repository.data_dir() / "evenement_parcours.parquet"
        df.to_parquet(out_path, index=False)
        self.stdout.write(self.style.SUCCESS(f"{len(df)} événements écrits dans {out_path}"))
