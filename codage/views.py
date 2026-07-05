from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from dossier import repository

from .detection import ensure_suggestions
from .models import CodeValide, StatutSuggestion, SuggestionCode, TypeCode


def resolve_source(suggestion: SuggestionCode) -> dict:
    if suggestion.source_kind == "document":
        document = repository.get_document(suggestion.source_id)
        return {
            "module": "documents",
            "anchor": suggestion.source_id,
            "label": document.titre if document else "Document introuvable",
        }
    event = repository.get_evenement_parcours(suggestion.source_id)
    return {
        "module": "parcours",
        "anchor": suggestion.source_id,
        "label": event.titre if event else "Événement introuvable",
    }


def panel_context(id_sejour: str) -> dict:
    ensure_suggestions(id_sejour)
    suggestions = SuggestionCode.objects.filter(
        id_sejour=id_sejour, statut=StatutSuggestion.EN_ATTENTE
    ).order_by("-confiance")
    validated = CodeValide.objects.filter(id_sejour=id_sejour).order_by("-date")
    return {
        "id_sejour": id_sejour,
        "suggestion_rows": [{"s": s, "source": resolve_source(s)} for s in suggestions],
        "validated": validated,
        "type_choices": TypeCode.choices,
    }


def _render_panel(request, id_sejour):
    return render(request, "codage/panel.html", panel_context(id_sejour))


@login_required
@require_POST
def valider(request, id_sejour, suggestion_id):
    suggestion = get_object_or_404(SuggestionCode, pk=suggestion_id, id_sejour=id_sejour)
    CodeValide.objects.create(
        id_sejour=id_sejour,
        type_code=suggestion.type_code,
        code=suggestion.code,
        libelle=suggestion.libelle,
        note_par=request.user,
        suggestion_origine=suggestion,
    )
    suggestion.statut = StatutSuggestion.VALIDEE
    suggestion.save(update_fields=["statut"])
    return _render_panel(request, id_sejour)


@login_required
@require_POST
def rejeter(request, id_sejour, suggestion_id):
    suggestion = get_object_or_404(SuggestionCode, pk=suggestion_id, id_sejour=id_sejour)
    suggestion.statut = StatutSuggestion.REJETEE
    suggestion.save(update_fields=["statut"])
    return _render_panel(request, id_sejour)


@login_required
@require_POST
def modifier(request, id_sejour, suggestion_id):
    suggestion = get_object_or_404(SuggestionCode, pk=suggestion_id, id_sejour=id_sejour)
    code = request.POST.get("code", suggestion.code).strip()
    libelle = request.POST.get("libelle", suggestion.libelle).strip()
    CodeValide.objects.create(
        id_sejour=id_sejour,
        type_code=suggestion.type_code,
        code=code or suggestion.code,
        libelle=libelle or suggestion.libelle,
        note_par=request.user,
        suggestion_origine=suggestion,
    )
    suggestion.statut = StatutSuggestion.VALIDEE
    suggestion.save(update_fields=["statut"])
    return _render_panel(request, id_sejour)


@login_required
@require_POST
def ajouter(request, id_sejour):
    code = request.POST.get("code", "").strip()
    libelle = request.POST.get("libelle", "").strip()
    type_code = request.POST.get("type_code", TypeCode.CIM10)
    if type_code not in TypeCode.values:
        type_code = TypeCode.CIM10
    if code and libelle:
        CodeValide.objects.create(
            id_sejour=id_sejour,
            type_code=type_code,
            code=code,
            libelle=libelle,
            note_par=request.user,
            suggestion_origine=None,
        )
    return _render_panel(request, id_sejour)


@login_required
@require_POST
def retirer(request, id_sejour, code_id):
    code_valide = get_object_or_404(CodeValide, pk=code_id, id_sejour=id_sejour)
    code_valide.supprime = True
    code_valide.save(update_fields=["supprime"])
    return _render_panel(request, id_sejour)


@login_required
@require_POST
def annuler_retrait(request, id_sejour, code_id):
    code_valide = get_object_or_404(CodeValide, pk=code_id, id_sejour=id_sejour)
    code_valide.supprime = False
    code_valide.save(update_fields=["supprime"])
    return _render_panel(request, id_sejour)
