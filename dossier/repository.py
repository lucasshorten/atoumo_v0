"""Lecture du dossier clinique depuis les `.parquet`.

Relit les fichiers à chaque appel (pas de cache en mémoire) : le jeu de
données est petit, et ça évite un bug de cache périmé si quelqu'un remplace
un fichier sans redémarrer le process. Le reste de l'app ne doit jamais
importer pandas directement — seulement passer par ces fonctions et les
dataclasses de `domain.py`.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from django.conf import settings

from . import domain

_TABLES = (
    "patient",
    "sejour",
    "mouvement",
    "document",
    "biologie",
    "constante",
    "medicament",
    "evenement_parcours",
)


def data_dir() -> Path:
    """Dossier de données actif : `DATA_DIR` s'il contient des `.parquet`,
    sinon `fixtures/sample_data` (ADR-0004)."""
    configured = Path(settings.DATA_DIR)
    if configured.exists() and any(configured.glob("*.parquet")):
        return configured
    return Path(settings.FIXTURES_DATA_DIR)


def _read(table: str) -> pd.DataFrame:
    path = data_dir() / f"{table}.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


def get_patient(id_patient: str) -> domain.Patient | None:
    df = _read("patient")
    rows = df[df["id_patient"] == id_patient]
    return domain.Patient.from_row(rows.iloc[0]) if not rows.empty else None


def list_patients() -> list[domain.Patient]:
    df = _read("patient")
    return [domain.Patient.from_row(r) for _, r in df.iterrows()]


def search_patients(query: str) -> list[tuple[domain.Patient, domain.Sejour]]:
    """Patients dont l'identifiant, la spécialité ou le motif de leur dernier
    séjour correspond à `query` — pour la recherche patient du bandeau."""
    q = query.strip().lower()
    results = []
    for patient in list_patients():
        sejours = list_sejours(patient.id_patient)
        if not sejours:
            continue
        latest = sejours[-1]
        haystack = f"{patient.id_patient} {latest.specialite}".lower()
        if not q or q in haystack:
            results.append((patient, latest))
    return results


def get_sejour(id_sejour: str) -> domain.Sejour | None:
    df = _read("sejour")
    rows = df[df["id_sejour"] == id_sejour]
    return domain.Sejour.from_row(rows.iloc[0]) if not rows.empty else None


def list_sejours(id_patient: str) -> list[domain.Sejour]:
    df = _read("sejour")
    rows = df[df["id_patient"] == id_patient].sort_values("date_entree")
    return [domain.Sejour.from_row(r) for _, r in rows.iterrows()]


def list_all_sejour_ids() -> list[str]:
    df = _read("sejour")
    return list(df["id_sejour"]) if not df.empty else []


def list_mouvements(id_sejour: str) -> list[domain.Mouvement]:
    df = _read("mouvement")
    rows = df[df["id_sejour"] == id_sejour].sort_values("date_entree")
    return [domain.Mouvement.from_row(r) for _, r in rows.iterrows()]


def list_documents(id_sejour: str) -> list[domain.Document]:
    df = _read("document")
    rows = df[df["id_sejour"] == id_sejour]
    return [domain.Document.from_row(r) for _, r in rows.iterrows()]


def get_document(id_document: str) -> domain.Document | None:
    df = _read("document")
    rows = df[df["id_entrepot"] == id_document]
    return domain.Document.from_row(rows.iloc[0]) if not rows.empty else None


def list_biologie(id_sejour: str) -> list[domain.ReleveBiologique]:
    df = _read("biologie")
    rows = df[df["id_sejour"] == id_sejour].sort_values("date_prelevement")
    return [domain.ReleveBiologique.from_row(r) for _, r in rows.iterrows()]


def list_constantes(id_sejour: str) -> list[domain.Constante]:
    df = _read("constante")
    rows = df[df["id_sejour"] == id_sejour].sort_values("date")
    return [domain.Constante.from_row(r) for _, r in rows.iterrows()]


def list_medicaments(id_sejour: str) -> list[domain.Medicament]:
    df = _read("medicament")
    rows = df[df["id_sejour"] == id_sejour].sort_values("date_administration")
    return [domain.Medicament.from_row(r) for _, r in rows.iterrows()]


def list_evenements_parcours(id_sejour: str) -> list[domain.EvenementParcours]:
    df = _read("evenement_parcours")
    if df.empty:
        return []
    rows = df[df["id_sejour"] == id_sejour].sort_values("date_evenement")
    return [domain.EvenementParcours.from_row(r) for _, r in rows.iterrows()]


def get_evenement_parcours(id_evenement: str) -> domain.EvenementParcours | None:
    df = _read("evenement_parcours")
    if df.empty:
        return None
    rows = df[df["id_evenement"] == id_evenement]
    return domain.EvenementParcours.from_row(rows.iloc[0]) if not rows.empty else None
