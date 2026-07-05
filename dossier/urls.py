from django.urls import path

from . import views

app_name = "dossier"

urlpatterns = [
    path("", views.home, name="home"),
    path("patients/<str:id_patient>/sejours/<str:id_sejour>/recherche/", views.content_search, name="content_search"),
    path("patients/<str:id_patient>/sejours/<str:id_sejour>/<str:module_id>/", views.dossier_view, name="dossier"),
    path("patients/<str:id_patient>/<str:direction>/", views.cycle_patient, name="cycle_patient"),
    path("api/patients/recherche/", views.patient_search, name="patient_search"),
]
