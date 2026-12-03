---
id: py-somme-liste-intermediaire
langage: python
ressource: memoire
statut: non-prouvée
sources:
  - https://docs.python.org/3.14/howto/functional.html#generator-expressions-and-list-comprehensions
  - https://github.com/green-code-initiative/creedengo-rules-specifications/tree/main/src/main/rules/GCI404
---

# Construire une liste entière pour en calculer la somme

## Reconnaître

Repérer une compréhension de liste passée à `sum`, ou une variable locale qui
contient cette liste et n’a que cette somme pour lecteur. Vérifier que les
valeurs sont produites dans l’ordre et que personne ne conserve la collection.

## Pourquoi ça coûte

La liste retient simultanément les références et les résultats calculés pour
chaque élément. Leur durée de vie s’étend jusqu’à la fin de la somme.
Un générateur fournit un élément à la fois et permet de libérer le précédent.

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

Garder la liste si elle sert aussi à calculer un percentile, à indexer les
résultats ou à effectuer plusieurs parcours. Avec des objets dont l’addition a
des effets de bord, la version progressive entrelace production et addition.
Vérifier également l’ordre des erreurs si un calcul peut échouer.
