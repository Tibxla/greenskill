---
id: ts-accumulateur-recopie
langage: typescript
ressource: cpu
statut: non-prouvée
sources:
  - https://tc39.es/ecma262/multipage/indexed-collections.html#sec-array.prototype.reduce
  - https://tc39.es/ecma262/multipage/indexed-collections.html#sec-array.prototype.push
---

# Remplir le tableau de sortie sans recopier son préfixe

## Reconnaître

Dans un `reduce`, repérer une expression telle que `[...acc, value]`. Suivre
l’accumulateur pour savoir si une autre partie du code conserve un résultat
intermédiaire. Ici la collection source est un tableau dense de relevés.

## Pourquoi ça coûte

Pour construire une page de n valeurs, les copies reprennent successivement
0, 1, puis jusqu’à n − 1 éléments. Le nombre d’éléments recopiés croît donc
de façon quadratique alors que chaque relevé ne contribue qu’une seule valeur.

## Corriger

Construire un tableau privé puis le publier une fois rempli. Quand chaque
relevé produit exactement une valeur, `map` exprime aussi cette projection.
Conserver l’ordre, les doublons et le résultat vide.

```ts
// Avant
const values = readings.reduce<number[]>((acc, r) => [...acc, r.value], [])

// Après
const values: number[] = []
for (const reading of readings) values.push(reading.value)
```

## Quand ne pas corriger

Une interface qui publie chaque version de l’accumulateur peut avoir besoin
de tableaux distincts. Vérifier également les tableaux creux, car `reduce`
saute les emplacements absents tandis que `for…of` peut y fournir `undefined`.
Si l’entrée change pendant le parcours, réexaminer les bornes d’itération.
