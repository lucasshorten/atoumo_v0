# Table synthétique pour les événements de parcours

Le dataset PARHAF réel ne contient qu'une ligne de `mouvement` par séjour (un seul UF, pas de journal d'événements granulaire), alors que le module "Parcours" du prototype retenu (variante I) affiche un chemin de plusieurs événements typés (Admission/Mouvement/Acte/Consultation/Sortie) par séjour — une fonctionnalité de design déjà validée qu'on ne veut pas sacrifier.

Décision : introduire `data/evenement_parcours.parquet`, une table inventée pour le v0, avec un schéma fixe (`id_evenement, id_patient, id_sejour, date_evenement, type_evenement, titre, detail, lieu, acteur`) pensé comme le futur contrat de données réel. L'application est développée contre ce schéma, pas contre les données elles-mêmes, pour que le fichier puisse être remplacé par un vrai export plus tard sans changement de code.
