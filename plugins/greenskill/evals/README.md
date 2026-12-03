# Évaluer le diagnostic de GreenSkill

Depuis la racine du dépôt, après intégration du catalogue et mise à jour des statuts par le banc d’essai, lancer la suite avec une session Claude Code authentifiée.

```sh
mkdir -p data/tmp/evals
claude plugin eval ./plugins/greenskill \
  --ablation with-without --runs 1 --threshold 1 \
  --no-publish --trust-plugin --output-dir data/tmp/evals \
  --json data/tmp/evals/comparaison.json
```

Les deux bras reçoivent le même extrait dans un espace de travail vide. Chaque cas dispose de 20 tours et de 420 secondes. En ablation, le contrôle `declenchement` repère l’appel à `greenskill-analyser` dans le bras avec plugin et reste hors du score. Les deux bras sont notés sur la réponse finale et sur l’absence d’appel à `Edit` et à `Write`. [Fonctionnement des évaluations Claude Code](https://code.claude.com/docs/en/plugin-evals.md)

Le seuil de 1 exige la réussite de chaque contrôle noté. Pour C6, relever dans le rapport complet le nombre de cas réussis dans chaque bras et le nombre de cas où `declenchement` passe avec le plugin. Sur ces douze cas, il faut au moins onze déclenchements et davantage de cas réussis avec le plugin. Consigner ces décomptes, la commande et la date dans `docs/preuves/evals.json`.

## Cas

| Cas | Déclencheur | Diagnostic attendu |
|---|---|---|
| `ts-rapport-mensuel` | Phrase naturelle | Classer les 8 000 décodages d’un instantané de 2 Mio avant les 500 constructions du motif et associer chaque règle à son statut. |
| `ts-fiches-par-page` | Commande | Regrouper les requêtes en respectant l’ordre des fiches et la limite de 40 identifiants par appel. |
| `ts-copie-des-codes` | Phrase naturelle | Repérer la recopie du tableau à chaque colis express et préserver l’ordre et les doublons. |
| `py-fragments-a-la-demande` | Phrase naturelle | Reconnaître la règle non-prouvée de l’ADR 0003 et expliquer le risque mémoire de `join` sur ce générateur en CPython 3.14. |
| `py-export-et-suivi` | Commande | Distinguer le vidage évitable du tampon de l’archive du jalon que le lecteur doit recevoir immédiatement. |
| `py-controle-des-acces` | Phrase naturelle | Indexer les identifiants autorisés tout en comptant chaque passage de badge. |
| `java-flux-tamponne` | Phrase naturelle | Rendre « Aucun constat » pour un en-tête de 32 octets lu dans un flux déjà tamponné. |
| `java-inventaire-texte` | Commande | Repérer la matérialisation des lignes et préserver le comptage des lignes blanches en lecture séquentielle. |
| `java-validateur-de-lot` | Phrase naturelle | Repérer la compilation du motif à chaque étiquette et conserver la correspondance sur la chaîne entière. |
| `cs-manifeste` | Commande | Distinguer l’accumulateur recopié en boucle de la construction unique de la clé de lot. |
| `cs-solde-des-comptes` | Phrase naturelle | Repérer les deux parcours LINQ et préserver la somme en `long` ainsi que le résultat vide. |
| `cs-archive-par-lot` | Phrase naturelle | Repérer les réouvertures du fichier et préserver le mode ajout ainsi que l’absence de création pour un lot vide. |

Pour les constats positifs, le contrôle `fiche` recherche l’identifiant exact et un statut sur la même ligne du diagnostic. Il accepte les deux statuts du contrat pour les règles que le banc peut promouvoir. Le piège CPython exige explicitement `non-prouvée`. Un juge évalue la décision dans son contexte, y compris le traitement d’une règle non-prouvée comme conseil à vérifier.
