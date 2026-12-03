---
id: cs-recherche-lineaire-boucle
langage: csharp
ressource: cpu
statut: non-prouvée
sources:
  - https://learn.microsoft.com/en-us/visualstudio/profiling/perf-insights-contains
  - https://learn.microsoft.com/dotnet/api/System.Collections.Generic.HashSet-1.Contains
---

# Recherches répétées dans une liste

## Reconnaître

Dans une boucle sur des relevés, retrouver la collection interrogée par `Contains`.
Vérifier son type concret, sa taille et le nombre de recherches entre deux modifications.
Le cas courant est une `List<T>` de clés autorisées dont on ne demande que l’appartenance.

## Pourquoi ça coûte

`List<T>.Contains` inspecte les éléments jusqu’à la première correspondance.
Une clé absente oblige à examiner toute la liste. Avec deux grandes collections,
le nombre de comparaisons peut croître comme le produit de leurs tailles.

## Corriger

```csharp
// Avant
var keys = allowedIds.ToList();
foreach (int id in readings)
    if (keys.Contains(id)) Accept(id);

// Après
var keys = allowedIds.ToHashSet();
foreach (int id in readings)
    if (keys.Contains(id)) Accept(id);
```

Construire l’ensemble une seule fois. La recherche par hachage a un coût moyen
constant si les clés se répartissent bien. Garder le même comparateur d’égalité.
La boucle parcourt toujours les relevés dans leur ordre d’origine, doublons compris.

## Quand ne pas corriger

Pour quelques recherches sur une petite liste, la construction de l’ensemble peut dominer.
Conserver la liste si la suite du traitement exploite ses indices, son ordre ou ses doublons.
Un index séparé prend de la mémoire et doit suivre les mutations. Une clé dont le hachage
change après insertion peut devenir introuvable.
