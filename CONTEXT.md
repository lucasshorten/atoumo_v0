# Atoumo — Dossier patient recherche + codage

Application Django de consultation de dossiers patients (recherche) et d'aide au codage CIM-10/CCAM, à partir de données PARHAF synthétiques (voir `reference/data_description.md`).

## Language

**Suggestion de code** (`SuggestionCode`):
Proposition de code CIM-10/CCAM pour un séjour, avec justification textuelle, source (document ou événement de parcours) et niveau de confiance, à valider/rejeter/modifier. Une suggestion n'est jamais supprimée : valider/modifier/rejeter fait passer son statut (ex. `validee`, `rejetee`) mais elle garde une trace de son sort, pour l'audit. Pour le v0, générée par un détecteur à base de règles (regex sur le texte des documents) — remplaçable plus tard par un moteur de détection plus sophistiqué sans changer ce modèle.
_Avoid_: Proposition, recommandation

**Code validé** (`CodeValide`):
Code CIM-10/CCAM confirmé pour un séjour, qu'il provienne d'une suggestion acceptée (avec une référence vers la `SuggestionCode` d'origine, éventuellement corrigée si "Modifier") ou d'un ajout manuel (sans suggestion d'origine).
_Avoid_: Code retenu

**Événement de parcours** (`evenement_parcours`):
Un point du chemin de soins d'un séjour (Admission/Mouvement/Acte/Consultation/Sortie), affiché comme case dans le module "Parcours". Table synthétique pour le v0 (voir [ADR-0001](docs/adr/0001-synthetic-parcours-events-table.md)), à remplacer plus tard par un vrai export gardant le même schéma.
_Avoid_: Mouvement (déjà pris par la table `mouvement.parquet`, plus étroite), Étape

**Module** (ou **onglet**):
Une unité enregistrée dans le registre de modules (id, libellé, icône, vue/template), affichée soit comme tuile du tableau de bord central, soit comme onglet du panneau de droite. Un seul mécanisme pour les deux familles (voir [ADR-0002](docs/adr/0002-unified-module-registry.md)) : ajouter un module ne touche pas au layout général.
_Avoid_: Tab, tuile, plugin (utiliser "module" partout dans le code)
