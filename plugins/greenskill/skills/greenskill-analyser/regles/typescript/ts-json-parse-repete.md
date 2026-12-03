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

Si les appels à `JSON.parse(raw)` portent sur une chaîne déjà capturée, la
décoder au premier usage suffit. Transmettre les valeurs aux lecteurs sans
relire le stockage. Garder la portée de la valeur décodée limitée à cet instantané.
Ici les indices sont valides et la liste contient au moins un élément.

```ts
// Avant
for (const index of indices) show(JSON.parse(raw)[index])

// Après
const values = JSON.parse(raw)
for (const index of indices) show(values[index])
```

## Quand ne pas corriger

Dans un cycle lire-modifier-écrire, conserver la relecture précédant l’écriture
dès qu’une des conditions suivantes est remplie.

- Une modification depuis la première lecture peut avoir changé la valeur à mettre à jour.
- Le succès ou l’échec de la relecture détermine si le programme écrit ou signale
  une erreur, même avec un seul rédacteur.

Pour réutiliser un décodage entre deux lectures distinctes, comparer les chaînes
brutes après la réussite des deux lectures. Si elles diffèrent, décoder la nouvelle.

Dans Cockpit Namib (`liaison.ts`), supprimer la relecture dans `save` pouvait
écraser un accusé enregistré par un autre onglet. Même avec un seul QG, si la
seconde lecture échoue, `save` appelle `report` et renonce à écrire.

Si les consommateurs modifient l’objet, leur donner le même exemplaire change
leur comportement. Vérifier aussi les effets d’un éventuel `reviver` et le
moment où une entrée invalide déclenche une erreur, notamment pour une liste vide.
