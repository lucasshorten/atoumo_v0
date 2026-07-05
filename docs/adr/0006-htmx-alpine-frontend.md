# HTMX + Alpine.js comme stack front-end

Le prototype est un SPA vanilla-JS autonome (tout le state en mémoire, un seul fichier HTML) ; le [RECAP-PROTOTYPE](../../reference/RECAP-PROTOTYPE.md#5-portage-vers-django-pistes-non-implémenté-dans-ce-prototype) laissait la stack front-end du portage Django ouverte ("React/HTMX/Alpine selon la stack retenue").

Décision : templates Django server-rendus, avec HTMX pour échanger les fragments (changement de module actif, navigation contextuelle croisée type "goto-source") et Alpine.js pour les micro-interactions purement locales (repli/dépli d'un formulaire, surlignage temporaire). Pas d'API JSON séparée à maintenir, pas de build step JS. Écarté : une API DRF + SPA JS (proche de l'existant mais double la surface — API et client — et duplique la logique métier) et un Django classique à rechargement de page complet (mal adapté à la navigation contextuelle déjà validée dans le prototype).
