from django.urls import path

from . import views

app_name = "codage"

urlpatterns = [
    path("sejours/<str:id_sejour>/codage/suggestions/<int:suggestion_id>/valider/", views.valider, name="valider"),
    path("sejours/<str:id_sejour>/codage/suggestions/<int:suggestion_id>/rejeter/", views.rejeter, name="rejeter"),
    path("sejours/<str:id_sejour>/codage/suggestions/<int:suggestion_id>/modifier/", views.modifier, name="modifier"),
    path("sejours/<str:id_sejour>/codage/ajouter/", views.ajouter, name="ajouter"),
    path("sejours/<str:id_sejour>/codage/codes/<int:code_id>/retirer/", views.retirer, name="retirer"),
    path("sejours/<str:id_sejour>/codage/codes/<int:code_id>/annuler-retrait/", views.annuler_retrait, name="annuler_retrait"),
]
