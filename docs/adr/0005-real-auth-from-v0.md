# Authentification réelle dès le v0

Le mock du prototype trace `notePar` comme du texte libre ("Dr Martin", "Vous"). Le public cible réel est pluriel (médecins DIM, codeurs d'actes), et valider un code médical est un geste qu'on veut pouvoir tracer par utilisateur, y compris pour ce v0.

Décision : activer l'auth Django standard (`django.contrib.auth`) dès le v0, avec `notePar` en vraie clé étrangère vers `User` plutôt qu'un champ texte. Pas de gestion fine des rôles/permissions pour l'instant — juste un vrai utilisateur identifié par validation. Évite une migration texte-libre → FK plus tard, pour un coût faible maintenant.

Conséquence : la connexion est requise sur l'ensemble de l'application, y compris la simple consultation du dossier (pas seulement les actions de codage) — plus simple à raisonner qu'une distinction vue par vue, et évite qu'un oubli expose des données patient (même synthétiques) sans que ce soit une décision délibérée.
