---
id: cs-enumeration-linq-repetee
langage: csharp
ressource: cpu
statut: non-prouvée
sources:
  - https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca1851
---

# Agrégats successifs sur une même requête LINQ

## Reconnaître

Suivre un `IEnumerable<T>` issu par exemple de `Where` ou d’un itérateur `yield`.
Repérer plusieurs opérations terminales telles que `Count()`, `Sum()` ou `Max()`
sur cette même variable. Vérifier si chacune parcourt réellement toute la source.

## Pourquoi ça coûte

En LINQ sur des objets, une variable peut désigner la recette d’un parcours.
Chaque agrégat réclame alors un nouvel énumérateur et réexécute le filtre
sur toutes les entrées. Conserver la variable ne mémorise pas ses résultats.

## Corriger

```csharp
// Avant
int count = readings.Count();
long total = readings.Sum(value => (long)value);

// Après
int count = 0;
long total = 0;
foreach (int value in readings)
{
    checked { count++; total += value; }
}
```

Calculer les agrégats dans un seul passage. Reproduire les types, les règles de
débordement et le comportement sur une séquence vide. Par exemple, `Max()`
sur des entiers non nullables lève une exception si la séquence est vide.

## Quand ne pas corriger

Une propriété `Count` sur une liste donne déjà la taille directement.
Si le filtre produit des effets de bord ou si la source change entre les lectures,
fusionner les parcours change le comportement. Sur un `IQueryable<T>`, examiner
la requête exécutée par le fournisseur avant de déplacer le calcul côté client.
