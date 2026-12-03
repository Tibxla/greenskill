---
id: java-motif-recompile
langage: java
ressource: cpu
statut: non-prouvée
sources:
  - https://github.com/green-code-initiative/creedengo-rules-specifications/blob/main/src/main/rules/GCI77/java/GCI77.asciidoc
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/regex/Pattern.html
---

# Compiler une expression régulière une fois par série

## Reconnaître

Dans une boucle de validation, repérer `value.matches(regex)`, `Pattern.matches(regex, value)`
ou `Pattern.compile(regex, flags)`. Remonter à la définition du motif et des drapeaux.
Le signal est la compilation répétée du même motif pour des entrées différentes.

## Pourquoi ça coûte

`String.matches` a la sémantique de `Pattern.matches` et compile le motif à chaque appel.
Cette préparation ajoute du temps CPU au parcours nécessaire de chaque chaîne.
Un `Pattern` compilé est immuable et peut servir à plusieurs validations.

## Corriger

```java
// Avant
for (String value : values) {
    if (value.matches("[A-Z]{2}-[0-9]+")) accept(value);
}
```

```java
// Après
var pattern = Pattern.compile("[A-Z]{2}-[0-9]+");
for (String value : values) {
    if (pattern.matcher(value).matches()) accept(value);
}
```

Conserver les drapeaux et la correspondance sur toute l’entrée. Un `Matcher` porte l’état
de la recherche. Créer un matcher par valeur évite le partage de cet état entre threads.

## Quand ne pas corriger

Le coût de compilation est déjà payé une seule fois si le code reçoit un `Pattern`.
Si le motif varie par enregistrement, le déplacer tel quel changerait le résultat.
Pour un motif fourni à l’exécution, vérifier aussi quand une syntaxe invalide doit échouer :
sortir la compilation de la boucle peut lever une exception même si la collection est vide.
