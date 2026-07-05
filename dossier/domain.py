"""Types du dossier clinique — vocabulaire de CONTEXT.md.

Ces dataclasses sont la seule forme sous laquelle le reste de l'application
voit le dossier clinique : la lecture pandas des `.parquet` reste cantonnée à
`repository.py` (voir CONTEXT.md / ADR-0003).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional

import pandas as pd


def _opt_str(value) -> Optional[str]:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    return str(value)


def _opt_float(value) -> Optional[float]:
    if value is None or pd.isna(value):
        return None
    return float(value)


def _opt_date(value) -> Optional[datetime]:
    if value is None or pd.isna(value):
        return None
    return value.to_pydatetime() if isinstance(value, pd.Timestamp) else value


@dataclass(frozen=True)
class Patient:
    id_patient: str
    age: int
    sexe: str
    date_deces: Optional[datetime]

    @classmethod
    def from_row(cls, row: pd.Series) -> "Patient":
        return cls(
            id_patient=row["id_patient"],
            age=int(row["age"]),
            sexe=row["sexe"],
            date_deces=_opt_date(row.get("date_deces")),
        )


@dataclass(frozen=True)
class Sejour:
    id_sejour: str
    id_patient: str
    date_entree: datetime
    date_sortie: Optional[datetime]
    uf_entree: str
    uf_sortie: str
    specialite: str

    @classmethod
    def from_row(cls, row: pd.Series) -> "Sejour":
        return cls(
            id_sejour=row["id_sejour"],
            id_patient=row["id_patient"],
            date_entree=_opt_date(row["date_entree"]),
            date_sortie=_opt_date(row.get("date_sortie")),
            uf_entree=row["uf_entree"],
            uf_sortie=row["uf_sortie"],
            specialite=row["specialite"],
        )


@dataclass(frozen=True)
class Mouvement:
    id_mouvement: str
    id_sejour: str
    uf: str
    date_entree: datetime
    date_sortie: Optional[datetime]

    @classmethod
    def from_row(cls, row: pd.Series) -> "Mouvement":
        return cls(
            id_mouvement=row["id_mouvement"],
            id_sejour=row["id_sejour"],
            uf=row["uf"],
            date_entree=_opt_date(row["date_entree"]),
            date_sortie=_opt_date(row.get("date_sortie")),
        )


@dataclass(frozen=True)
class Document:
    id_document: str
    id_patient: str
    id_sejour: str
    titre: str
    type_document: str
    texte_affichage: str

    @classmethod
    def from_row(cls, row: pd.Series) -> "Document":
        return cls(
            id_document=row["id_entrepot"],
            id_patient=row["id_patient"],
            id_sejour=row["id_sejour"],
            titre=row["titre"],
            type_document=row["type_document"],
            texte_affichage=row["texte_affichage"],
        )


@dataclass(frozen=True)
class ReleveBiologique:
    id_biologie: str
    id_patient: str
    id_sejour: str
    uf: str
    code_analyse: str
    libelle_analyse: str
    date_prelevement: datetime
    valeur_numerique: Optional[float]
    valeur_texte: Optional[str]
    unite: Optional[str]

    @classmethod
    def from_row(cls, row: pd.Series) -> "ReleveBiologique":
        return cls(
            id_biologie=row["id_biologie"],
            id_patient=row["id_patient"],
            id_sejour=row["id_sejour"],
            uf=row["uf"],
            code_analyse=row["code_analyse"],
            libelle_analyse=row["libelle_analyse"],
            date_prelevement=_opt_date(row["date_prelevement"]),
            valeur_numerique=_opt_float(row.get("valeur_numerique")),
            valeur_texte=_opt_str(row.get("valeur_texte")),
            unite=_opt_str(row.get("unite")),
        )


@dataclass(frozen=True)
class Constante:
    id_constante: str
    id_patient: str
    id_sejour: str
    type_constante: str
    date: datetime
    valeur: float
    unite: str

    @classmethod
    def from_row(cls, row: pd.Series) -> "Constante":
        return cls(
            id_constante=row["id_constante"],
            id_patient=row["id_patient"],
            id_sejour=row["id_sejour"],
            type_constante=row["type_constante"],
            date=_opt_date(row["date"]),
            valeur=float(row["valeur"]),
            unite=row["unite"],
        )


@dataclass(frozen=True)
class Medicament:
    id_medicament: str
    id_patient: str
    id_sejour: str
    date_administration: datetime
    quantite_administree: float
    unite: str
    ucd: str
    atc: str
    voie_administration: str
    conditionnelle: bool
    commentaire: Optional[str]

    @classmethod
    def from_row(cls, row: pd.Series) -> "Medicament":
        return cls(
            id_medicament=row["id_medicament"],
            id_patient=row["id_patient"],
            id_sejour=row["id_sejour"],
            date_administration=_opt_date(row["date_administration"]),
            quantite_administree=float(row["quantite_administree"]),
            unite=row["unite"],
            ucd=row["ucd"],
            atc=row["atc"],
            voie_administration=row["voie_administration"],
            conditionnelle=bool(row["conditionnelle"]),
            commentaire=_opt_str(row.get("commentaire")),
        )


@dataclass(frozen=True)
class EvenementParcours:
    id_evenement: str
    id_patient: str
    id_sejour: str
    date_evenement: datetime
    type_evenement: str
    titre: str
    detail: Optional[str]
    lieu: Optional[str]
    acteur: Optional[str]

    @classmethod
    def from_row(cls, row: pd.Series) -> "EvenementParcours":
        return cls(
            id_evenement=row["id_evenement"],
            id_patient=row["id_patient"],
            id_sejour=row["id_sejour"],
            date_evenement=_opt_date(row["date_evenement"]),
            type_evenement=row["type_evenement"],
            titre=row["titre"],
            detail=_opt_str(row.get("detail")),
            lieu=_opt_str(row.get("lieu")),
            acteur=_opt_str(row.get("acteur")),
        )
