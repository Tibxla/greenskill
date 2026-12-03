---
id: cs-materialisation-parcours-unique
langage: csharp
ressource: memoire
statut: non-prouvée
sources:
  - https://learn.microsoft.com/en-us/dotnet/standard/linq/intermediate-materialization
---

# Tableau intermédiaire consommé une seule fois

## Reconnaître

Chercher un `ToArray()` ou un `ToList()` entre un producteur de valeurs et
un unique `foreach`. Vérifier que le tableau reste local et que le consommateur
ne lit ni indice ni longueur. Identifier aussi ce que la source conserve déjà en mémoire.

## Pourquoi ça coûte

Matérialiser une projection retient tous ses résultats à la fois, même lorsque
le calcul final se contente d’une somme. Si les valeurs arrivent au fil du parcours,
seuls l’état de l’itérateur, l’élément courant et l’accumulateur sont nécessaires.
Le pic RSS est la métrique pertinente pour un grand volume de données.

## Corriger

```csharp
// Avant
var values = samples.Select(Normalize).ToArray();
foreach (int value in values) Consume(value);

// Après
var values = samples.Select(Normalize);
foreach (int value in values) Consume(value);
```

Vérifier que la projection peut s’exécuter pendant la consommation et que
la source reste disponible jusqu’à la fin. Un tri ou un regroupement en amont
peut conserver son propre tampon malgré la suppression du tableau.

## Quand ne pas corriger

Garder la matérialisation pour figer un instantané, accéder par indice ou éviter
de recalculer une projection à chaque parcours. Si une projection peut échouer,
la version matérialisée échoue avant le premier appel au consommateur. Le parcours
direct peut avoir déjà publié des éléments lorsque l’erreur survient.

Si le temps CPU est aussi contraint, le mesurer séparément. Un tableau d’entiers
se parcourt efficacement et l’itération différée peut coûter davantage de CPU.
