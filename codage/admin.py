from django.contrib import admin

from .models import CodeValide, SuggestionCode

admin.site.register(SuggestionCode)
admin.site.register(CodeValide)
