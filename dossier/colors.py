"""Couleur déterministe par spécialité de séjour.

Le mock du prototype codait en dur 3 couleurs pour 3 spécialités ; les
données réelles en ont 19 (voir data_description.md), donc la couleur est
dérivée d'un hash du nom plutôt que d'une table figée.
"""

from __future__ import annotations

import hashlib

PALETTE = [
    "#2563eb",  # bleu
    "#7c3aed",  # violet
    "#16a34a",  # vert
    "#ea580c",  # orange
    "#0891b2",  # cyan
    "#dc2626",  # rouge
    "#4d7c0f",  # olive
    "#9333ea",  # magenta
    "#0d9488",  # teal
    "#c2410c",  # brun
]

DEFAULT_COLOR = "#64748b"


def specialty_color(specialite: str) -> str:
    if not specialite:
        return DEFAULT_COLOR
    digest = hashlib.md5(specialite.encode("utf-8")).hexdigest()
    return PALETTE[int(digest, 16) % len(PALETTE)]


def specialty_gradient(specialite: str) -> str:
    return f"linear-gradient(135deg, {specialty_color(specialite)}, #1c2b36)"
