---
id: ts-regexp-dans-boucle
langage: typescript
ressource: cpu
statut: non-prouvée
sources:
  - https://tc39.es/ecma262/multipage/text-processing.html#sec-regexp-pattern-flags
  - https://tc39.es/ecma262/multipage/text-processing.html#sec-regexpbuiltinexec
---

# Réutiliser le motif de validation d’une série

## Reconnaître

Dans une boucle de validation, comparer le motif et les drapeaux passés à
`new RegExp`. S’ils viennent des paramètres du lot et restent stables pour
toute la série, repérer qui lit ou modifie l’instance entre deux tests.

## Pourquoi ça coûte

Chaque passage redemande une instance de l’expression régulière. Un moteur
peut partager son code compilé entre instances. Le coût de construction qui
subsiste se vérifie sur le temps CPU de la série complète.

## Corriger

Construire le motif à la portée où ses paramètres changent. L’exemple utilise
un motif valide, sans drapeau global ou adhérent, dans un lot non vide.
Le test de chaque code reste le même.

```ts
// Avant
for (const code of codes) check(new RegExp(pattern).test(code))

// Après
const matcher = new RegExp(pattern)
for (const code of codes) check(matcher.test(code))
```

## Quand ne pas corriger

Avec `g` ou `y`, les appels à `test` peuvent faire avancer `lastIndex`.
Reprendre une instance dans cet état peut ignorer le début du code suivant.
Si le motif varie, ou si la construction doit échouer seulement au premier
élément, traiter ces conditions avant de déplacer le constructeur.
