# Génération paresseuse et idempotente des `SuggestionCode`

Le statut d'une `SuggestionCode` (`en_attente`/`validee`/`rejetee`, voir [ADR précédente sur le glossaire](../../CONTEXT.md)) doit persister en Postgres, ce qui veut dire que le détecteur à base de règles doit matérialiser des lignes à un moment donné plutôt que d'être recalculé à chaque affichage.

Décision : à la première ouverture de l'onglet Codage d'un séjour, l'application vérifie si des `SuggestionCode` existent déjà pour ce séjour ; si non, elle fait tourner le détecteur sur les documents du séjour et crée les lignes en base. Les ouvertures suivantes ne régénèrent rien. Écarté : une commande de management à lancer manuellement après chaque import de données — ça ajoute une étape à ne pas oublier, alors que le reste de l'app (parquet, voir [ADR-0003](0003-hybrid-parquet-postgres-storage.md)) est pensé pour qu'un remplacement de données prenne effet sans étape manuelle.
