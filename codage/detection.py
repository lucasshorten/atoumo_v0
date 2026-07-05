"""Détecteur à base de règles regex — génère les `SuggestionCode` (CONTEXT.md).

Remplaçable plus tard par un moteur plus sophistiqué sans changer le modèle
(`SuggestionCode`) ni l'appelant (`ensure_suggestions`).
"""

from __future__ import annotations

import re

from dossier import repository
from dossier.textutils import strip_html

from .models import SourceKind, StatutSuggestion, SuggestionCode, TypeCode

# (motif, type, code, libellé, confiance)
RULES = [
    (re.compile(r"insuffisance card\w*", re.I), TypeCode.CIM10, "I50.9", "Insuffisance cardiaque, sans précision", 80),
    (re.compile(r"hypertension art[ée]rielle", re.I), TypeCode.CIM10, "I10", "Hypertension essentielle (primitive)", 75),
    (re.compile(r"diab[eè]te", re.I), TypeCode.CIM10, "E11.9", "Diabète sucré de type 2, sans complication", 78),
    (re.compile(r"pneumopathie|pneumonie", re.I), TypeCode.CIM10, "J18.9", "Pneumopathie, organisme non précisé", 82),
    (re.compile(r"fibrillation auriculaire|\bacfa\b", re.I), TypeCode.CIM10, "I48", "Fibrillation et flutter auriculaires", 70),
    (re.compile(r"proth[eè]se (totale )?de hanche|coxarthrose", re.I), TypeCode.CCAM, "NEKA020", "Pose prothèse totale de hanche", 74),
    (re.compile(r"proth[eè]se (totale )?de genou", re.I), TypeCode.CCAM, "NFKA004", "Pose prothèse totale de genou", 74),
    (re.compile(r"insuffisance r[ée]nale", re.I), TypeCode.CIM10, "N18.9", "Maladie rénale chronique, sans précision", 65),
    (re.compile(r"\bbpco\b", re.I), TypeCode.CIM10, "J44.9", "BPCO, sans précision", 77),
    (re.compile(r"chutes? [aà] r[ée]p[ée]tition", re.I), TypeCode.CIM10, "R29.6", "Tendance anormale aux chutes", 60),
    (re.compile(r"carcinome|adénocarcinome|n[ée]oplasi", re.I), TypeCode.CIM10, "C80.1", "Tumeur maligne, siège non précisé", 55),
    (re.compile(r"ob[ée]sit[ée]", re.I), TypeCode.CIM10, "E66.9", "Obésité, sans précision", 68),
]

CODE_TO_PATTERN = {code: pattern for pattern, _type_code, code, _libelle, _confiance in RULES}

EXCERPT_RADIUS = 90


def _excerpt(text: str, match: re.Match) -> str:
    start = max(0, match.start() - EXCERPT_RADIUS)
    end = min(len(text), match.end() + EXCERPT_RADIUS)
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(text) else ""
    return f"{prefix}{text[start:end]}{suffix}"


def generate(id_sejour: str) -> None:
    seen_codes = set()
    to_create = []
    for document in repository.list_documents(id_sejour):
        text = strip_html(document.texte_affichage)
        for pattern, type_code, code, libelle, confiance in RULES:
            if code in seen_codes:
                continue
            match = pattern.search(text)
            if not match:
                continue
            seen_codes.add(code)
            to_create.append(
                SuggestionCode(
                    id_sejour=id_sejour,
                    type_code=type_code,
                    code=code,
                    libelle=libelle,
                    confiance=confiance,
                    source_kind=SourceKind.DOCUMENT,
                    source_id=document.id_document,
                    justification=_excerpt(text, match),
                    statut=StatutSuggestion.EN_ATTENTE,
                )
            )
    # ignore_conflicts protège contre la contrainte d'unicité (id_sejour, code)
    # en cas de double génération concurrente pour le même séjour neuf.
    SuggestionCode.objects.bulk_create(to_create, ignore_conflicts=True)


def ensure_suggestions(id_sejour: str) -> None:
    """Génération paresseuse et idempotente (ADR-0007)."""
    if not SuggestionCode.objects.filter(id_sejour=id_sejour).exists():
        generate(id_sejour)


def suggested_codes_by_document(id_sejour: str) -> dict[str, list[str]]:
    mapping: dict[str, list[str]] = {}
    rows = SuggestionCode.objects.filter(
        id_sejour=id_sejour, source_kind=SourceKind.DOCUMENT
    ).values_list("source_id", "code")
    for source_id, code in rows:
        mapping.setdefault(source_id, []).append(code)
    return mapping


def highlight_terms(html: str, codes: list[str]) -> str:
    """Entoure de `<mark>` les termes qui ont déclenché une suggestion, pour
    la vue Documents (parité avec le prototype — `highlightTerm`)."""
    for code in codes:
        pattern = CODE_TO_PATTERN.get(code)
        if pattern is None:
            continue
        html = pattern.sub(lambda m: f"<mark>{m.group(0)}</mark>", html)
    return html
