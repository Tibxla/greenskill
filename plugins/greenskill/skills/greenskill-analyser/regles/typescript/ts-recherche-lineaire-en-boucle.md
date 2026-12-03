---
id: ts-recherche-lineaire-en-boucle
langage: typescript
ressource: cpu
statut: non-prouvée
sources:
  - https://tc39.es/ecma262/multipage/keyed-collections.html#sec-set-objects
  - https://tc39.es/ecma262/multipage/indexed-collections.html#sec-array.prototype.includes
---

# Indexer les identifiants testés pour chaque mesure

## Reconnaître

Un filtre teste `allowed.includes(id)` pour chaque mesure alors que la liste
des identifiants autorisés reste la même. Vérifier qu’il s’agit d’un test de
présence et que le code n’utilise ni position, ni multiplicité, ni ordre.

## Pourquoi ça coûte

Une recherche infructueuse visite toute la liste. Son coût se répète pour
chaque mesure rejetée. Construire un ensemble une fois paie la lecture initiale
et utilise de la mémoire, puis réduit le travail de recherche dans le lot.

## Corriger

Construire le `Set` à l’entrée du filtre. Les nombres du cas piégé ont les
mêmes comparaisons d’appartenance avec `includes` et `Set.has`. Compter le
temps CPU sur tout le lot, construction de l’ensemble comprise.

```ts
// Avant
for (const id of samples) if (allowed.includes(id)) accept(id)

// Après
const index = new Set(allowed)
for (const id of samples) if (index.has(id)) accept(id)
```

## Quand ne pas corriger

Pour un test isolé ou une très petite liste, la construction peut dominer.
Si la liste évolue, mettre à jour l’index au même moment. Lors d’une substitution
à `indexOf`, vérifier les valeurs `NaN` et les emplacements vides du tableau.
Pour retrouver une position ou un objet, choisir un index qui conserve cette information.
