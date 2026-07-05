# `data/*.parquet` ignoré par git, fixtures committées séparément

Le dossier clinique vit dans `data/*.parquet`, voué à être remplacé par de vraies données patients (voir [ADR-0003](0003-hybrid-parquet-postgres-storage.md)). Committer ce dossier créerait un risque irréversible : une fois de vraies données de santé poussées sur le dépôt git, elles restent dans l'historique même après suppression du fichier.

Décision : `data/*.parquet` est dans `.gitignore`, cohérent avec la convention du dépôt `Dataset` d'origine. Un petit jeu de données 100% fictif est committé séparément dans `fixtures/sample_data/`, chargé par défaut par la commande `import_data` si `data/` est vide — pour que l'app reste utilisable après un `git clone` frais et pour les tests.
