from django.conf import settings
from django.contrib.auth.views import redirect_to_login

EXEMPT_PATH_PREFIXES = ("/admin/login/", "/accounts/login/", "/static/")


class LoginRequiredEverywhereMiddleware:
    """Connexion obligatoire sur toute l'app, y compris la simple consultation
    du dossier (ADR-0005) — seules les pages de connexion et les fichiers
    statiques sont exemptés.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated or request.path_info.startswith(EXEMPT_PATH_PREFIXES):
            return self.get_response(request)
        return redirect_to_login(request.get_full_path(), login_url=settings.LOGIN_URL)
