---
id: py-somme-liste-intermediaire
langage: python
ressource: memoire
statut: non-prouvée
sources:
  - https://docs.python.org/3.14/howto/functional.html#generator-expressions-and-list-comprehensions
  - https://github.com/green-code-initiative/creedengo-rules-specifications/blob/main/src/main/rules/GCI404/python/GCI404.asciidoc
---

# Construire une liste entière pour en calculer la somme

## Reconnaître

Repérer une compréhension de liste passée directement à `sum`. Vérifier que
la somme consomme les valeurs immédiatement et dans leur ordre de production.

## Pourquoi ça coûte

La liste retient simultanément les références et les résultats calculés pour
chaque élément. Leur durée de vie s’étend jusqu’à la fin de la somme.
Un générateur fournit un élément à la fois et permet de libérer le précédent.
GCI404 illustre et mesure ce mécanisme pour une boucle `for`. Cette fiche
l’adapte à `sum`, avec un cas piégé propre à la somme.

## Corriger

Passer l’expression génératrice à `sum`. Conserver les filtres et l’ordre des
boucles. Pour des entiers, une entrée vide donne toujours zéro.

```python
# Avant
total = sum([volume(sample) for sample in readings])

# Après
total = sum(volume(sample) for sample in readings)
```

## Quand ne pas corriger

Une liste peut figer les valeurs avant la somme. Avec `readings = [1, 2]`
puis `values = [v for v in readings]`, `sum(values)` vaut encore 3 après
`readings.clear()`. Un générateur consommé à cet endroit donne 0.
Garder la liste lorsque la somme est différée ou si la collection sert aussi
à calculer un percentile, à indexer les résultats ou à effectuer plusieurs
parcours. Avec des objets dont l’addition a des effets de bord, la version
progressive entrelace production et addition.
Vérifier également l’ordre des erreurs si un calcul peut échouer.
