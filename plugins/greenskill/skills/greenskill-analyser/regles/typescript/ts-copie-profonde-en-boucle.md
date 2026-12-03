---
id: ts-copie-profonde-en-boucle
langage: typescript
ressource: cpu
statut: non-prouvée
sources:
  - https://tc39.es/ecma262/multipage/structured-data.html#sec-json.stringify
  - https://tc39.es/ecma262/multipage/structured-data.html#sec-json.parse
---

# Partager les données de mesure en lecture seule

## Reconnaître

Une boucle produit un objet de présentation avec `JSON.parse(JSON.stringify(x))`
puis modifie un seul champ, par exemple l’état de sélection d’une station.
Vérifier qui détient les tableaux imbriqués et s’ils restent en lecture seule
pendant toute la durée de vie de la vue.

## Pourquoi ça coûte

La sérialisation parcourt les valeurs imbriquées et fabrique une chaîne.
Le décodage relit cette chaîne et reconstruit ces valeurs. Ce travail CPU
se répète même lorsque seule une propriété de premier niveau change.

## Corriger

Copier l’objet de premier niveau et remplacer le champ concerné. Dans cet
exemple, les mesures sont un tableau immuable de nombres finis et la station
est un objet de données ordinaire, dont tous les champs sont sérialisables.

```ts
// Avant
const view = JSON.parse(JSON.stringify(station))
view.selected = selected

// Après
const view = { ...station, selected }
```

## Quand ne pas corriger

Si une vue doit modifier ses propres mesures, copier aussi la branche concernée.
Un champ déclaré `readonly` en TypeScript peut encore être modifié par un autre
détenteur. Vérifier aussi les conversions qui font partie du comportement
attendu, par exemple les dates converties en chaînes ou les propriétés omises.
