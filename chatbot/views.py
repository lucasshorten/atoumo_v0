from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.http import require_POST

from . import services

SESSION_KEY = "chat_history"


def _history(request, id_sejour):
    return request.session.get(SESSION_KEY, {}).get(id_sejour, [])


def panel_context(request, id_sejour: str) -> dict:
    return {"id_sejour": id_sejour, "messages": _history(request, id_sejour)}


@login_required
@require_POST
def ask(request, id_sejour):
    question = request.POST.get("question", "").strip()
    if question:
        reply = services.answer(id_sejour, question)
        store = request.session.setdefault(SESSION_KEY, {})
        history = store.setdefault(id_sejour, [])
        history.append({"role": "user", "text": question, "sources": []})
        history.append({"role": "agent", "text": reply["text"], "sources": reply["sources"]})
        request.session.modified = True
    return render(request, "chatbot/panel.html", panel_context(request, id_sejour))
