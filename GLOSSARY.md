# GreenSkill

Le vocabulaire du défi GreenSkill : apprendre à une IA à repérer et corriger, dans du code, ce qui consomme des ressources pour rien.

## Le défi

**Sujet national** :
L'énoncé commun à toutes les équipes de la Nuit de l'Info 2026. Le défi impose que les skills s'appliquent au code écrit pour y répondre.
_Avoid_ : sujet principal, projet national

**Code cible** :
Le code de la réponse au sujet national, sur lequel on démontre les skills.
_Avoid_ : projet de démo, application

**Défi** :
GreenSkill, l'épreuve thématique (éco-conception) que ce dépôt vise à gagner.
_Avoid_ : challenge

## Détection et correction

**Structure énergivore** :
Une forme de code qui consomme plus de CPU, de mémoire, d'E/S ou de réseau que nécessaire pour le même résultat, par exemple une concaténation de chaînes en boucle ou un appel réseau dans une boucle.
_Avoid_ : anti-pattern (seul), mauvaise pratique, code sale

**Règle** :
La description d'une structure énergivore dans un langage donné : comment la reconnaître, pourquoi elle coûte et comment la corriger.
_Avoid_ : pattern, check

**Catalogue** :
L'ensemble des règles que les skills connaissent.
_Avoid_ : référentiel (réservé aux sources externes comme le référentiel GreenIT)

**Constat** :
Une occurrence d'une règle trouvée dans un code précis, avec son emplacement et son impact estimé.
_Avoid_ : alerte, warning, finding

**Correction** :
La réécriture qui supprime une structure énergivore sans changer le comportement observable.
_Avoid_ : fix, optimisation (trop vague)

## Preuve

**Cas piégé** :
Un petit programme qui contient volontairement une structure énergivore, accompagné de sa version corrigée attendue.
_Avoid_ : fixture, exemple

**Corpus** :
L'ensemble des cas piégés.

**Banc d'essai** :
L'outil qui exécute un cas avant et après correction et en relève la consommation.
_Avoid_ : benchmark (seul), harnais

**Gain mesuré** :
L'écart de consommation relevé par le banc d'essai entre la version avant et la version après une correction.
_Avoid_ : économie, amélioration

**Énergie estimée** :
Une énergie déduite du temps CPU et de la mémoire par une méthode documentée. Ce n'est pas une mesure directe.
_Avoid_ : consommation électrique, joules mesurés

## Organisation

**Lot** :
Une unité de travail confiée à un agent, avec sa branche et sa revue, fusionnée d'un seul tenant.
_Avoid_ : tâche, ticket (le ticket est l'issue qui décrit le lot)
