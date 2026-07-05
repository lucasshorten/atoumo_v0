"""Chatbot mock — recherche par mots-clés, pas un vrai LLM (voir CONTEXT.md).

Porté depuis `answerChat` du prototype (reference/prototype-dossier-patient.html).
"""

from __future__ import annotations

import re

from dossier import repository
from dossier.textutils import strip_html

STOPWORDS = {
    "le", "la", "les", "de", "des", "du", "un", "une", "est", "a", "et", "pour", "que", "qui",
    "quoi", "pourquoi", "comment", "dans", "ce", "cette", "quel", "quelle", "quels", "quelles",
    "avec", "sur", "au", "aux", "il", "elle", "été", "patient", "patiente", "y",
}


def _candidates(id_sejour: str) -> list[dict]:
    candidates = []
    for document in repository.list_documents(id_sejour):
        text = f"{document.titre} {strip_html(document.texte_affichage)}".lower()
        candidates.append({"kind": "document", "id": document.id_document, "label": document.titre, "text": text, "module": "documents"})
    for event in repository.list_evenements_parcours(id_sejour):
        text = f"{event.titre} {event.detail or ''}".lower()
        candidates.append({"kind": "parcours", "id": event.id_evenement, "label": event.titre, "text": text, "module": "parcours"})
    for medicament in repository.list_medicaments(id_sejour):
        label = f"{medicament.atc} ({medicament.voie_administration})"
        text = f"{medicament.atc} {medicament.ucd} {medicament.commentaire or ''}".lower()
        candidates.append({"kind": "medicament", "id": medicament.id_medicament, "label": label, "text": text, "module": "medicaments"})
    return candidates


def answer(id_sejour: str, query: str) -> dict:
    cleaned = re.sub(r"[?.,!]", "", query.lower())
    words = [w for w in re.split(r"\s+", cleaned) if len(w) > 2 and w not in STOPWORDS]

    scored = []
    for candidate in _candidates(id_sejour):
        score = sum(1 for word in words if word in candidate["text"])
        if score > 0:
            scored.append({**candidate, "score": score})
    scored.sort(key=lambda c: c["score"], reverse=True)

    if not scored:
        return {
            "text": f"Je n'ai rien trouvé de précis dans ce séjour pour « {query} ». Essayez un autre terme (un symptôme, un examen, un traitement…).",
            "sources": [],
        }
    return {
        "text": f"D'après ce séjour, voici ce qui semble le plus pertinent pour « {query} » :",
        "sources": scored[:3],
    }
