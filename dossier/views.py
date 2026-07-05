import dataclasses

from django.contrib.auth.decorators import login_required
from django.contrib.postgres.search import SearchQuery, SearchRank
from django.http import Http404
from django.shortcuts import redirect, render

from chatbot.views import panel_context as chatbot_panel_context
from codage.detection import highlight_terms, suggested_codes_by_document
from codage.views import panel_context as codage_panel_context
from search.models import SearchEntry

from . import colors, modules, repository


@login_required
def home(request):
    for patient in repository.list_patients():
        sejours = repository.list_sejours(patient.id_patient)
        if sejours:
            latest = sejours[-1]
            return redirect(
                "dossier:dossier",
                id_patient=patient.id_patient,
                id_sejour=latest.id_sejour,
                module_id=modules.DEFAULT_MODULE_ID,
            )
    return render(request, "dossier/empty.html")


@login_required
def dossier_view(request, id_patient, id_sejour, module_id):
    patient = repository.get_patient(id_patient)
    sejour = repository.get_sejour(id_sejour)
    if patient is None or sejour is None or sejour.id_patient != id_patient:
        raise Http404("Patient ou séjour introuvable")
    if not modules.is_valid_module_id(module_id):
        raise Http404("Module inconnu")

    module = modules.BY_ID.get(module_id)
    expanded_tile = module_id if module and module.kind == "tile" else None
    active_tab = module_id if module and module.kind == "tab" else modules.DEFAULT_TAB_ID

    context = {
        "patient": patient,
        "sejour": sejour,
        "all_sejours": repository.list_sejours(id_patient),
        "module_id": module_id,
        "modules_tiles": modules.TILES,
        "modules_tabs": modules.TABS,
        "overview_id": modules.OVERVIEW_ID,
        "expanded_tile": expanded_tile,
        "active_tab": active_tab,
        "gradient": colors.specialty_gradient(sejour.specialite),
        "accent": colors.specialty_color(sejour.specialite),
        "mouvements": repository.list_mouvements(id_sejour),
        "biologie": repository.list_biologie(id_sejour),
        "constantes": repository.list_constantes(id_sejour),
        "medicaments": repository.list_medicaments(id_sejour),
        "parcours": repository.list_evenements_parcours(id_sejour),
    }
    # codage_panel_context() déclenche ensure_suggestions() : doit tourner
    # avant de calculer les termes à surligner dans les documents.
    context.update(codage_panel_context(id_sejour))
    context.update(chatbot_panel_context(request, id_sejour))

    codes_by_document = suggested_codes_by_document(id_sejour)
    context["documents"] = [
        dataclasses.replace(
            document,
            texte_affichage=highlight_terms(document.texte_affichage, codes_by_document.get(document.id_document, [])),
        )
        for document in repository.list_documents(id_sejour)
    ]
    return render(request, "dossier/dossier.html", context)


@login_required
def cycle_patient(request, id_patient, direction):
    patients = repository.list_patients()
    ids = [p.id_patient for p in patients]
    if id_patient not in ids or direction not in ("prev", "next"):
        raise Http404("Patient introuvable")
    offset = 1 if direction == "next" else -1
    target = patients[(ids.index(id_patient) + offset) % len(ids)]
    sejours = repository.list_sejours(target.id_patient)
    if not sejours:
        raise Http404("Patient sans séjour")
    return redirect(
        "dossier:dossier",
        id_patient=target.id_patient,
        id_sejour=sejours[-1].id_sejour,
        module_id=modules.DEFAULT_MODULE_ID,
    )


@login_required
def patient_search(request):
    query = request.GET.get("q", "")
    matches = repository.search_patients(query)[:8]
    return render(
        request,
        "dossier/_patient_search_results.html",
        {"matches": matches, "overview_id": modules.OVERVIEW_ID},
    )


@login_required
def content_search(request, id_patient, id_sejour):
    query = request.GET.get("q", "").strip()
    scope = request.GET.get("scope", "sejour")
    results = []
    if query:
        vector_query = SearchQuery(query, config="french")
        queryset = SearchEntry.objects.filter(search_vector=vector_query).annotate(
            rank=SearchRank("search_vector", vector_query)
        )
        queryset = queryset.filter(id_sejour=id_sejour) if scope == "sejour" else queryset.filter(id_patient=id_patient)
        results = list(queryset.order_by("-rank")[:10])

    return render(
        request,
        "dossier/_content_search_results.html",
        {"results": results, "id_patient": id_patient, "id_sejour": id_sejour, "query": query, "scope": scope},
    )
