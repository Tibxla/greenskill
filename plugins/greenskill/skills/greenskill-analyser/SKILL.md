---
name: greenskill-analyser
description: >-
  « réduis la consommation de … », « rends ce code plus sobre », « éco-conception du code »,
  « ce code consomme trop », /greenskill-analyser. Repère dans le code les structures
  qui surconsomment du CPU, de la mémoire, des E/S ou du réseau. Pour mesurer deux
  versions déjà disponibles, utiliser greenskill-mesurer.
---

# Analyser le code

## Délimiter la lecture

Partir du fichier, du dossier ou du dépôt désigné. Pour une fonction, lire aussi
ses appels dans la mesure nécessaire pour connaître ses entrées et sa fréquence.
Dans un dépôt, suivre les points d’entrée jusqu’au code exécuté. Distinguer les
sources du projet des dépendances vendues et des fichiers générés.
Indiquer le périmètre effectivement lu et toute partie inaccessible.
Mener toute l’analyse en lecture seule et rendre les constats dans la réponse.

## Consulter le catalogue

Partir de `${CLAUDE_PLUGIN_ROOT}/skills/greenskill-analyser/regles/`.
Pour chaque langage rencontré, consulter les fiches `<langage>/*.md` du catalogue.
Les dossiers sont `typescript` (y compris JavaScript), `python`, `java` et `csharp`.
Si un dossier manque, le signaler dans le périmètre couvert.

Pour chaque correspondance avec « Reconnaître », relire le bloc de code dans son
contexte et vérifier les conditions de « Quand ne pas corriger ».
Reprendre `id`, `ressource` et `statut` de la fiche. Une règle `prouvée` a un
gain mesuré sur son cas piégé. Le gain dans le projet reste à mesurer.

## Qualifier et classer les constats

- Localiser l’opération évitable à la ligne où elle coûte. Préciser ce qui la
  répète, la taille des données ou la durée de rétention, selon la ressource.
- Écarter les faux positifs, notamment le code froid, les petites tailles bornées
  ou une réécriture moins lisible pour un coût négligeable. Citer l’indice concret.
- Classer par impact estimé décroissant (fort, moyen, faible) à partir des appels
  et des volumes observables. Signaler toute hypothèse qui conditionne le rang.
- Pour une règle `prouvée`, proposer la correction de la fiche si elle conserve
  le comportement ici. Pour une règle `non-prouvée`, formuler un conseil à vérifier.
  En CPython 3.14, par exemple, la forme `s += x` en boucle ne justifie pas à elle
  seule un passage à `"".join` qui peut augmenter le pic mémoire (ADR 0003).

## Rendre le diagnostic

Une ligne par constat, dans cet ordre, avec le chemin relatif et la ligne réelle.

| Impact estimé | Fichier:ligne | id | Statut | Ressource | Pourquoi | Correction proposée ou conseil |
|---|---|---|---|---|---|---|
| <rang> | <chemin>:<ligne> | <id de la fiche> | <statut de la fiche> | <cpu, memoire, es ou reseau> | <opération × fréquence ou volume> | <action ou conseil> |

Si le tableau est vide, écrire « Aucun constat du catalogue ».
Ajouter « Faux positifs écartés » avec les emplacements et motifs examinés,
ou « aucun » si rien n’a été écarté. Une structure digne d’enquête sans fiche
peut figurer à part avec l’étiquette « hors catalogue, non prouvée » et sa ligne.

## Enchaîner selon la demande

Pour une analyse seule, y compris `/greenskill-analyser` sans demande de
modification, terminer au diagnostic. Pour « réduis la consommation de … » ou
« rends ce code plus sobre », confier les corrections et leur mesure au correcteur.

1. Transmettre à `greenskill:greenskill-corriger` les constats de statut `prouvée`,
   dans l’ordre du tableau. Si aucun n’est admissible, terminer au diagnostic.
2. Ajouter au tableau la décision et le verdict de mesure retournés par le
   correcteur pour chaque constat traité. Lui seul appelle le mesureur pour chaque paire.
