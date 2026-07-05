# Récapitulatif — Prototype dossier patient recherche + codage

**Fichiers prototype :**
- `prototype-dossier-patient.html` — multi-variantes (A/G/H/I, switcher flottant), sert de bac à comparaison.
- `prototype-dossier-patient-I.html` — version dédiée, **I uniquement**, sans switcher : c'est la version "propre" à montrer.

**Statut :** prototype jetable — sert à valider des choix d'interface avant tout développement réel (cible Django mentionnée par l'utilisateur).
**Données :** 100% fictives et anonymisées (identifiants d'étude, pas de noms ni dates de naissance réelles).

---

## 1. Objectif du prototype

Explorer à quoi pourrait ressembler une interface de dossier patient (à but recherche) destinée aux médecins DIM / codeurs d'actes hospitaliers, permettant :

- de consulter l'ensemble du dossier d'un patient (parcours de soins, documents médicaux, biologie/constantes, médicaments) ;
- de coder le séjour (codes CIM-10 pour les diagnostics, CCAM pour les actes), avec des propositions générées automatiquement à partir des courriers, chacune justifiée par un extrait source et validable/rejetable/modifiable ;
- de naviguer rapidement entre patients et entre séjours d'un même patient ;
- d'interroger le dossier en langage libre via un assistant conversationnel.

---

## 2. Historique des itérations

Le prototype a été construit par vagues successives de variantes comparables via une barre de bascule flottante (`?variant=X` dans l'URL), en suivant la logique : générer plusieurs options radicalement différentes → l'utilisateur choisit ou pioche des éléments → on nettoie et on repart de la version retenue.

| Itération | Question posée | Variantes générées | Décision |
|---|---|---|---|
| 1 | Quelle architecture globale pour la page ? | **A** — split classique (dossier + panneau de codage fixe à droite) / **B** — timeline contextuelle / **C** — file de travail (review queue) + tiroir | **A retenue** : le panneau de codage à droite devient le "plugin" commun, indépendant de la présentation du dossier |
| 2 | Comment rendre le dossier central plus ergonomique ? | **D** — tableau de bord à cartes / **E** — onglets enrichis + bandeau persistant / **F** — explorateur maître-détail | Aucune retenue — abandon, retour à A |
| 3 | Recherche patient, parcours en "chemin de cases", onglet Médicaments, design moderne | **G** — barre de commande + chemin horizontal / **H** — rail de navigation + chemin vertical / **I** — tableau de bord modulaire (bento) | **I retenue** |
| 4 | Affiner I : rail + bento, plusieurs séjours par patient, vraies vues détaillées, recherche de contenu | (évolution de I, pas de nouvelles variantes) | I devient la variante par défaut |
| 5 | Panneau de droite en 2 onglets (Codage/Chatbot), corrections d'ergonomie | (évolution de I) | Formulaire d'ajout de code corrigé, barres de recherche distinguées, bandeau compacté, tuile Résumé en pleine largeur |
| 6 | Tuile Résumé en pleine largeur (comme Parcours), export d'une version dédiée à I, recherche de contenu plus lisible, identifiant de séjour visible | (évolution de I) | `prototype-dossier-patient-I.html` créé (I seule, sans switcher) ; barre de recherche de contenu et bascule "Ce séjour/Tout le dossier" agrandies ; chaque case du bandeau des séjours affiche son identifiant (ex. `ID0000123`) |

Les variantes A, G et H restent accessibles dans le prototype (barre flottante en bas, flèches ← →) pour comparaison, mais **I est la version par défaut et la seule activement affinée**.

---

## 3. Fonctionnalités de la version retenue (variante I)

### 3.1 Bandeau supérieur (compact, coloré par service)

- **À gauche** — recherche de contenu : cherche un mot-clé dans les documents / actes du parcours / médicaments, avec un bascule **"Ce séjour"** / **"Tout le dossier"** (cette dernière option cherche à travers tous les séjours du patient ouvert et peut changer de séjour automatiquement si le résultat cliqué en vient).
- **À droite** — navigation patient : boutons ◀ ▶ pour passer au patient précédent/suivant, identité affichée (identifiant d'étude, sexe, âge, service, motif), et en dessous une recherche patient plus discrète (identifiant / service / motif), avec un point de couleur reprenant la couleur du service du patient ouvert pour la distinguer visuellement de la recherche de contenu.
- Le fond du bandeau change de couleur (dégradé) selon le service du séjour ouvert (bleu/cyan Cardiologie, violet/magenta Chirurgie orthopédique, vert/cyan Pneumologie).

### 3.2 Bandeau des séjours

Un même patient (identité stable : identifiant, sexe, âge) peut avoir **plusieurs séjours** (hospitalisations distinctes dans le temps), chacun avec son propre service, ses dates, son motif, et son propre dossier complet (parcours, documents, biologie, médicaments, codage). Chaque séjour est une case cliquable dans un bandeau horizontal, affichant son **identifiant de séjour** (ex. `ID0000123`) en plus des dates/service/motif ; en changer recharge tout le dossier affiché en dessous.

### 3.3 Dossier central — tableau de bord modulaire

Cinq modules, chacun en tuile ("bento") :

1. **Résumé** (pleine largeur) — motif, service, praticien référent, durée du séjour, identité patient, compteurs (documents/traitements/codes), dernières constantes et biologie clés avec pastilles de couleur (vert/orange/rouge selon des seuils).
2. **Parcours** (pleine largeur) — le trajet du patient représenté comme un **chemin de cases connectées** (une case = un mouvement/acte/consultation, colorée par type, reliée par des flèches), plus un tableau détaillé en dessous (date, type, lieu, acteur, détail).
3. **Documents** — texte intégral des courriers (pas un simple extrait), avec auteur, type et date ; le terme qui a déclenché une suggestion de code est surligné.
4. **Biologie & constantes** — tableau élargi (FC, TA, SpO2, température, poids, NT-proBNP, créatinine, DFG, CRP, K+, Hb, leucocytes, Na+, glycémie), chaque valeur avec une pastille de statut.
5. **Médicaments** — nom, dose, voie, fréquence, indication, prescripteur, statut (en cours/arrêté).

Navigation : un **rail d'icônes** à gauche (Vue d'ensemble, puis un raccourci par module) permet de passer d'un module à l'autre — cliquer un raccourci ou l'en-tête d'une tuile agrandit ce module en plein cadre et réduit les autres.

### 3.4 Panneau de droite — deux onglets

- **🩺 Codage** : liste des codes déjà validés (amendables : modifier ou retirer, avec annulation possible), et liste des suggestions générées par l'algorithme de détection, chacune avec un badge de confiance coloré, un lien cliquable vers sa source (document ou évènement du parcours), un encadré de justification avec l'extrait pertinent surligné, et les actions Valider / Modifier / Rejeter. Un code peut aussi être ajouté manuellement via un petit formulaire replié par défaut (`+ Ajouter un code`).
- **💬 Chatbot** : fenêtre de question-réponse. L'utilisateur pose une question en langage libre ; l'assistant cherche dans le séjour ouvert (documents, parcours, médicaments) par mots-clés et répond en citant ses sources sous forme de puces cliquables, qui déclenchent la même navigation contextuelle que le reste de l'app. **C'est une simulation** (recherche locale par mots-clés dans les données mock), pas un vrai appel à un LLM — elle sert à valider le principe d'interaction (poser une question, obtenir une réponse sourcée) avant de brancher un vrai agent côté serveur.

### 3.5 Navigation contextuelle croisée

Partout dans l'app (suggestion de code, résultat de recherche de contenu, réponse du chatbot, case du chemin de parcours), cliquer une référence à un document, un acte ou un médicament navigue automatiquement vers le bon module/onglet, défile jusqu'au bon endroit, et fait clignoter brièvement l'élément en jaune pour le repérer.

---

## 4. Modèle de données (mock)

```
PATIENTS
 └─ identity: { id, sexe, age }                     ← stable, indépendant des séjours
 └─ sejourOrder: [ "sej1", "sej0", ... ]
 └─ sejours:
     └─ sejX: { service, entree, sortie, motif, praticien,
                parcours: [{ id, date, heure, type, titre, detail, lieu, acteur }],
                documents: [{ id, date, type, titre, auteur, excerpt, highlight, fullText }],
                constantes: [{ date, fc, ta, spo2, temp, poids }],
                biologie:   [{ date, ntprobnp, creat, dfg, crp, k, hb, leuco, na, glycemie }],
                medicaments:[{ id, nom, dose, voie, frequence, indication, prescripteur, debut, fin, statut }],
                codesValides: [{ id, code, type, libelle, notePar, date, removed }],
                suggestions:  [{ id, code, type, libelle, confiance, source:{kind,id}, justification, status }] }
```

3 patients mock : une décompensation cardiaque (Cardiologie, 2 séjours dont un bilan coronarien antérieur), une prothèse de hanche (Chirurgie orthopédique, 2 séjours dont la consultation pré-opératoire), une pneumopathie (Pneumologie, 2 séjours dont un épisode antérieur similaire).

Chaque suggestion référence sa source via `{ kind: "document" | "parcours", id }`, ce qui permet la navigation contextuelle cliquable décrite en 3.5.

---

## 5. Portage vers Django (pistes, non implémenté dans ce prototype)

Ce prototype est un fichier HTML statique autonome (aucun backend). Les briques identifiées se transposeraient ainsi :

- **`PATIENTS` / séjours** → modèles Django (`Patient`, `Sejour`, `EvenementParcours`, `Document`, `RelevéBiologique`, `Medicament`, `CodeValide`, `SuggestionCode`), avec `Sejour` en clé étrangère vers `Patient`.
- **Panneau de codage** → vue/API dédiée par séjour (les actions Valider/Rejeter/Modifier deviennent des écritures en base plutôt que du state JS en mémoire).
- **Recherche de contenu** → recherche plein texte côté serveur (Postgres full-text search ou équivalent) au lieu du filtrage par sous-chaîne côté client.
- **Chatbot** → à remplacer par un vrai agent (appel LLM avec RAG sur les documents du séjour/dossier), en conservant le principe de réponse sourcée avec citations cliquables déjà validé ici.
- **Navigation contextuelle (goto-source)** → mécanisme d'ancre/scroll purement frontend, transposable tel quel (React/HTMX/Alpine selon la stack retenue autour de Django).
