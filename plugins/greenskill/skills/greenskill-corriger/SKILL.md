---
name: greenskill-corriger
description: >-
  « applique les corrections prouvées », « corrige ce constat », /greenskill-corriger.
  Corrige le code qui surconsomme du CPU, de la mémoire, des E/S ou du réseau
  et vérifie son comportement. Pour un diagnostic en lecture seule, utiliser
  greenskill-analyser.
---

# Corriger un constat à la fois

Dans « réduis la consommation de … », cette étape suit l’analyse de
`greenskill-analyser` et fournit à `greenskill-mesurer` les corrections conservées.

## Choisir le prochain constat

Prendre le premier constat admissible par impact estimé décroissant.
Si la demande ne fournit aucun constat, faire analyser le périmètre demandé.
Retrouver sa ligne et sa fiche dans le catalogue installé sous
`${CLAUDE_PLUGIN_ROOT}/skills/greenskill-analyser/regles/<langage>/<id>.md`.
Relire la condition et le statut, même si le rapport les indique déjà.

- `prouvée` et toujours applicable à cet endroit → traiter ce constat.
- `non-prouvée` → laisser le conseil en l’état, sauf accord explicite de
  l’utilisateur pour essayer cette règle. Consigner alors l’essai comme tel.
- Hors catalogue, fiche absente ou condition disparue → écarter le constat
  en précisant le motif.

## Établir le comportement avant la correction

1. Repérer la commande de tests documentée par le projet. Identifier les
   résultats observables touchés (valeur, ordre, erreurs ou effets de bord).
2. Si aucun test ne couvre ce comportement, écrire d’abord un test de
   caractérisation sur la version actuelle, ou exécuter des entrées représentatives
   et garder les sorties attendues pour une comparaison à l’identique.
3. Avant cette correction, exécuter les tests du projet lorsqu’ils existent
   ainsi que la vérification choisie. En cas d’échec initial, arrêter et
   rendre la commande et l’échec.
4. Garder la version exacte du code concerné à ce point, y compris les
   modifications préexistantes de l’utilisateur. Elle servira d’« avant »
   pour l’annulation éventuelle et la mesure de cette seule correction.

## Appliquer et vérifier

Modifier uniquement les lignes nécessaires à la correction de ce constat.
Préserver le style environnant et les changements sans rapport.
Relancer les mêmes tests et, le cas échéant, comparer les sorties et les
effets observables avec les mêmes entrées. Examiner le diff de cette étape.

Si le comportement change, qu’un test échoue ou que la vérification après
correction est impossible, arrêter la série. Annuler uniquement la modification
de code de cette étape, en préservant les corrections précédentes et les
changements de l’utilisateur. Rejouer la vérification sur l’état restauré
et signaler le premier écart ainsi que le résultat après annulation.

Si les vérifications passent, garder la version « après » et les entrées
correspondantes avant de passer au constat suivant. Reprendre le protocole
avant/après pour chaque correction, même si deux constats touchent le même fichier.

## Rendre le résultat

Une ligne par constat traité ou écarté, en conservant son identifiant et son statut.

| Fichier:ligne | id | Statut de la règle | Décision | Tests avant / après |
|---|---|---|---|---|
| <emplacement du constat> | <id> | <statut> | <conservée, annulée ou écartée et motif> | <commande et résultats, ou sans objet> |

Pour une demande de réduction, transmettre à `greenskill-mesurer` chaque paire
conservée avec sa ressource et son entrée représentative. Rattacher le gain
mesuré ou le motif d’absence de preuve à la ligne du constat.
