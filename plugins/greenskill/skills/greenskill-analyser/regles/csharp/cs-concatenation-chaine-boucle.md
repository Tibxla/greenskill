---
id: cs-concatenation-chaine-boucle
langage: csharp
ressource: cpu
statut: non-prouvée
sources:
  - https://learn.microsoft.com/en-us/dotnet/standard/base-types/stringbuilder
  - https://github.com/green-code-initiative/creedengo-rules-specifications/tree/main/src/main/rules/GCI75
---

# Concaténation d’une chaîne en boucle

## Reconnaître

Repérer un accumulateur de type `string` initialisé avant une boucle.
À chaque tour, `+=` ou `texte = texte + fragment` reprend tout le texte précédent.
Suivre les usages de l’accumulateur pour vérifier que seul le résultat final est transmis au consommateur.
Vérifier que le fragment a le type statique `string` avant de remplacer directement
la concaténation par `Append(fragment)`.

## Pourquoi ça coûte

Les chaînes .NET sont immuables. Ajouter un fragment à un préfixe non vide
recopie le préfixe dans une nouvelle chaîne. Pour des fragments de taille
constante, doubler leur nombre multiplie approximativement par quatre le volume copié.
Le temps CPU comprend ces copies et le travail du ramasse-miettes.

## Corriger

```csharp
// Avant
string row = "";
foreach (string field in fields) row += field;
Export(row);

// Après
var builder = new System.Text.StringBuilder();
foreach (string field in fields) builder.Append(field);
Export(builder.ToString());
```

Effectuer la conversion finale une fois. Reprendre le préfixe initial s’il est non vide
et conserver les séparateurs, la culture de formatage et l’ordre des fragments.

## Quand ne pas corriger

Pour un fragment d’un autre type, vérifier que l’opérateur `+` et la surcharge
d’`Append` sélectionnés produisent le même texte. Par exemple, avec
`char[] fragment = ['a', 'b']`, `texte += fragment` ajoute `System.Char[]`.
L’appel à `Append(fragment)` ajoute les deux caractères `ab`.

Une expression isolée comme `first + "/" + last` a un nombre fixe d’opérandes.
Quelqu’un qui mémorise chaque préfixe a besoin de chaînes distinctes. Dans ce cas,
appeler `ToString()` à chaque tour réintroduit le travail de copie.
