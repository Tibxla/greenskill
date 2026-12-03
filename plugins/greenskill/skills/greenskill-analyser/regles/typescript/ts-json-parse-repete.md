---
id: ts-json-parse-repete
langage: typescript
ressource: cpu
statut: prouvée
sources:
  - https://tc39.es/ecma262/multipage/structured-data.html#sec-json.parse
  - https://github.com/cnumr/best-practices/blob/main/src/content/fiches/fr/RWEB_0016-mettre-en-cache-les-donnees-calculees-souvent-utilisees.mdx
---

# Décoder un instantané JSON une fois par lecture

## Reconnaître

Suivre une chaîne JSON depuis sa lecture, par exemple depuis `localStorage`.
Plusieurs lignes d’une vue appellent `JSON.parse(raw)` sur la même valeur
pour en extraire chacune un élément. Vérifier où cette valeur peut changer.

## Pourquoi ça coûte

Le parseur doit parcourir la chaîne et construire les tableaux et objets
pour chaque extraction. Dans le cas piégé, les 32 accès d’un instantané
relisent les mêmes nombres. Le coût suivi est le temps CPU du processus.

## Corriger

Décoder au premier usage de l’instantané, puis transmettre les valeurs aux
lecteurs. Garder la portée de la valeur décodée limitée à cet instantané.
Ici les indices sont valides et la liste contient au moins un élément.

```ts
// Avant
for (const index of indices) show(JSON.parse(raw)[index])

// Après
const values = JSON.parse(raw)
for (const index of indices) show(values[index])
```

## Quand ne pas corriger

Deux lectures du stockage séparées par une modification donnent deux instantanés.

Dans un cycle lire-modifier-écrire, conserver la relecture effectuée juste avant
l’écriture si plusieurs onglets, processus ou fils d’exécution partagent le
stockage (`localStorage`, IndexedDB ou fichier). Cette relecture contrôle la
fraîcheur de la valeur à modifier et peut aussi déterminer si l’écriture a lieu.
Réutiliser un décodage suppose d’avoir relu la valeur brute avec succès et
vérifié qu’elle est identique.

Dans Cockpit Namib (`liaison.ts`), la revue a écarté le constat pour cette
raison. En supprimant la relecture dans `save`, une émission pouvait écraser
un accusé qu’un autre onglet venait d’enregistrer.

Si les consommateurs modifient l’objet, leur donner le même exemplaire change
leur comportement. Vérifier aussi les effets d’un éventuel `reviver` et le
moment où une entrée invalide déclenche une erreur, notamment pour une liste vide.
