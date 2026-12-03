---
id: py-appartenance-liste-boucle
langage: python
ressource: cpu
statut: non-prouvée
sources:
  - https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset
---

# Tester l’appartenance à une liste dans une boucle

## Reconnaître

Une boucle filtre un flux avec `if code in allowed`. Remonter à la création de
`allowed` pour vérifier que c’est une liste et que son contenu reste fixe.
Compter les recherches, y compris celles qui échouent.

## Pourquoi ça coûte

Pour une valeur absente, la liste compare successivement tous ses éléments.
Un ensemble utilise le hachage pour trouver une valeur en temps constant en
moyenne. Sa construction consomme du CPU et de la mémoire une seule fois.

## Corriger

Si tous les consommateurs de `allowed` s’en servent uniquement pour tester
l’appartenance, construire l’ensemble avant de parcourir les événements.
La boucle parcourt toujours les événements dans leur ordre d’origine,
doublons compris.

```python
# Avant
allowed = list(codes)
matches = sum(event in allowed for event in events)

# Après
allowed = set(codes)
matches = sum(event in allowed for event in events)
```

## Quand ne pas corriger

Une liste de deux éléments ou une seule recherche amortit rarement l’index.
Les clés doivent être hachables et conserver une égalité et un hachage cohérents.
Avec `allowed = [7, 3, 7]`, `len(allowed)` vaut trois et un export par
itération écrit les trois entrées dans l’ordre. L’ensemble ne contient que
deux clés. Si la liste a d’autres usages, la conserver et créer
un index distinct avec `allowed_set = set(allowed)` pour les recherches.
Si la liste change, utiliser cet index seulement s’il reflète chaque modification
avant la recherche suivante.
