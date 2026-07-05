from django.urls import path

from . import views

app_name = "chatbot"

urlpatterns = [
    path("sejours/<str:id_sejour>/chatbot/demander/", views.ask, name="ask"),
]
