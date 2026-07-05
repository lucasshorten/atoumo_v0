"""Registre unique de modules (ADR-0002).

Une seule liste parcourue à la fois par le rail de navigation du tableau de
bord (tuiles) et par les onglets du panneau de droite. Ajouter un module =
ajouter une entrée ici + créer son template.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModuleDef:
    id: str
    label: str
    icon: str
    template_name: str
    kind: str  # "tile" (tableau de bord central) ou "tab" (panneau de droite)
    full_width: bool = False


TILES = [
    ModuleDef("resume", "Résumé", "📋", "dossier/modules/resume.html", "tile", full_width=True),
    ModuleDef("parcours", "Parcours", "🧭", "dossier/modules/parcours.html", "tile", full_width=True),
    ModuleDef("documents", "Documents", "📄", "dossier/modules/documents.html", "tile"),
    ModuleDef("biologie", "Biologie & constantes", "🧪", "dossier/modules/biologie.html", "tile"),
    ModuleDef("medicaments", "Médicaments", "💊", "dossier/modules/medicaments.html", "tile"),
]

TABS = [
    ModuleDef("codage", "Codage", "🩺", "codage/panel.html", "tab"),
    ModuleDef("chatbot", "Chatbot", "💬", "chatbot/panel.html", "tab"),
]

MODULES = TILES + TABS
BY_ID = {module.id: module for module in MODULES}

# Pseudo-module : aucune tuile agrandie, les 5 tuiles s'affichent côte à côte
# (comportement par défaut du prototype, bentoExpanded === null).
OVERVIEW_ID = "apercu"
DEFAULT_MODULE_ID = OVERVIEW_ID
DEFAULT_TAB_ID = "codage"


def is_valid_module_id(module_id: str) -> bool:
    return module_id == OVERVIEW_ID or module_id in BY_ID
