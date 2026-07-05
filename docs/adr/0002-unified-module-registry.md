# Registre de modules unique pour les onglets

Le prototype a deux familles d'onglets distinctes : les tuiles du tableau de bord central (Résumé, Parcours, Documents, Biologie & constantes, Médicaments) et les onglets du panneau de droite (Codage, Chatbot). L'exigence du projet est de pouvoir facilement ajouter un nouvel onglet et de maintenir l'app dans le temps.

Décision : un seul registre de modules (liste de définitions — id, libellé, icône, vue/template) parcouru à la fois par le rail de navigation du tableau de bord et par le panneau de droite, plutôt que deux mécanismes séparés. Ajouter un onglet, dans les deux familles, revient à enregistrer une entrée à un seul endroit, sans toucher au layout général.
