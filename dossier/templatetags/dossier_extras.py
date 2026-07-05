from django import template

register = template.Library()

TYPE_META = {
    "Admission": {"icon": "🏥", "color": "#2563eb"},
    "Mouvement": {"icon": "🔀", "color": "#7c3aed"},
    "Acte": {"icon": "🩹", "color": "#0891b2"},
    "Consultation": {"icon": "🩺", "color": "#16a34a"},
    "Sortie": {"icon": "🚪", "color": "#64748b"},
}
DEFAULT_META = {"icon": "•", "color": "#64748b"}


@register.filter
def event_color(type_evenement):
    return TYPE_META.get(type_evenement, DEFAULT_META)["color"]


@register.filter
def event_icon(type_evenement):
    return TYPE_META.get(type_evenement, DEFAULT_META)["icon"]


@register.filter
def get_item(mapping, key):
    return mapping.get(key)


STATUS_COLOR = {"good": "#16a34a", "warn": "#d97706", "bad": "#dc2626"}


def _status(value, warn_low=None, warn_high=None, bad_low=None, bad_high=None):
    if value is None:
        return "good"
    if bad_low is not None and value < bad_low:
        return "bad"
    if bad_high is not None and value > bad_high:
        return "bad"
    if warn_low is not None and value < warn_low:
        return "warn"
    if warn_high is not None and value > warn_high:
        return "warn"
    return "good"


@register.filter
def bio_status(releve):
    value = releve.valeur_numerique
    code = releve.code_analyse
    if code == "CREAT":
        return _status(value, warn_high=100, bad_high=150)
    if code == "CRP":
        return _status(value, warn_high=10, bad_high=50)
    if code == "POT":
        return _status(value, warn_low=3.5, warn_high=5)
    return "good"


@register.filter
def vital_status(constante):
    value = constante.valeur
    key = constante.type_constante
    if key == "frequence_cardiaque":
        return _status(value, warn_low=60, warn_high=100)
    if key == "saturation_o2":
        return _status(value, warn_low=94, bad_low=90)
    if key == "pression_arterielle_systolique":
        return _status(value, warn_high=140, bad_high=160)
    return "good"


@register.filter
def status_color(status):
    return STATUS_COLOR.get(status, STATUS_COLOR["good"])
