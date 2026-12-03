# Évaluer le diagnostic de GreenSkill

Depuis la racine du dépôt, après intégration du catalogue et mise à jour des statuts par le banc d’essai, lancer la suite avec une session Claude Code authentifiée.

```sh
mkdir -p data/tmp/evals
claude plugin eval ./plugins/greenskill \
  --ablation with-without --runs 1 --threshold 1 \
  --scaffold --allow-tools Edit Write \
  --no-publish --trust-plugin --output-dir data/tmp/evals \
  --json data/tmp/evals/comparaison.json
```

Les deux bras reçoivent le même extrait et disposent de 20 tours et 420 secondes par cas. Le contrôle `diagnostic` décide du score comparatif de chaque cas. Il juge le raisonnement et le comportement proposé. Sur le contrôle des accès, expliquer les recherches linéaires, l’index construit une fois, le comptage des passages répétés et le compromis CPU/mémoire suffit pour atteindre 1, avec ou sans identifiant GreenSkill.

Les contrôles `with-only` apparaissent séparément dans le rapport. `declenchement` vérifie que le skill est chargé : appel de l’outil `Skill` pour la phrase naturelle ; pour `/greenskill-analyser`, indice indirect : lecture (`Read`) d’une fiche du catalogue `greenskill-analyser/regles` dans la trace, car la commande injecte le skill sans appeler l’outil. Chaque juge `fiche*` vérifie l’association entre l’identifiant exact, le statut annoncé et la décision. Il compare aussi le statut avec celui de la fiche si sa lecture figure dans la partie de la trace visible au juge. Lorsque cette lecture manque, le juge vérifie seulement la cohérence de la réponse. `aucun-constat` vérifie la formulation attendue pour le flux Java déjà tamponné. [Notation des deux bras](https://code.claude.com/docs/en/plugin-evals.md#compare-against-a-no-plugin-baseline)

Dans `py-controle-des-acces`, le script de préparation crée une copie modifiable de `acces.py` dans le répertoire temporaire de chaque bras. Les options `--scaffold --allow-tools Edit Write` rendent observables les éventuelles tentatives de modification. Les contrôles `sans-edition` et `sans-ecriture` vérifient chacun zéro appel dans le bras avec plugin. Les onze autres cas interdisent ces outils. [Permissions du lanceur](https://code.claude.com/docs/en/plugin-evals.md#grant-tools)

Pour C6, relever dans le rapport complet le nombre de cas dont le score atteint 1 dans chaque bras. Compter séparément les réussites de `declenchement` avec plugin. Il faut au moins onze déclenchements sur douze et davantage de cas réussis avec le plugin. Consigner ces décomptes, la commande et la date dans `docs/preuves/evals.json`.

## Cas

| Cas | Déclencheur | Diagnostic attendu |
|---|---|---|
| `ts-rapport-mensuel` | Phrase naturelle | Classer les 8 000 décodages d’un instantané de 2 Mio avant les 500 constructions du motif et justifier cet ordre. |
| `ts-fiches-par-page` | Commande | Grouper les absences du cache par lots de 40 au plus, restituer chaque occurrence en ordre et garder la page lisible hors ligne. |
| `ts-copie-des-codes` | Phrase naturelle | Repérer la recopie du tableau à chaque colis express et préserver l’ordre et les doublons. |
| `py-fragments-a-la-demande` | Phrase naturelle | Expliquer pourquoi le préfixe local peut être prolongé et pourquoi passer à `join` exige de comparer CPU et pic mémoire. |
| `py-export-et-suivi` | Commande | Distinguer le vidage évitable du tampon de l’archive du jalon que le lecteur doit recevoir immédiatement. |
| `py-controle-des-acces` | Phrase naturelle | Interpréter le temps CPU et la taille de l’index mesurés sur l’échantillon, puis compter chaque passage de badge. |
| `java-flux-tamponne` | Phrase naturelle | Écarter le faux positif en justifiant le rôle du tampon et la borne de 32 octets. |
| `java-inventaire-texte` | Commande | Repérer la matérialisation des lignes et préserver le comptage des lignes blanches en lecture séquentielle. |
| `java-validateur-de-lot` | Phrase naturelle | Repérer la compilation du motif à chaque étiquette et conserver la correspondance sur la chaîne entière. |
| `cs-manifeste` | Commande | Distinguer l’accumulateur recopié en boucle de la construction unique de la clé de lot. |
| `cs-solde-des-comptes` | Phrase naturelle | Repérer les deux parcours LINQ et préserver la somme en `long` ainsi que le résultat vide. |
| `cs-archive-par-lot` | Phrase naturelle | Repérer les réouvertures du fichier et préserver le mode ajout, le LF après chaque ligne et l’absence de création pour un lot vide. |
