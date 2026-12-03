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

Construire l’ensemble avant de parcourir les événements. La boucle continue à
parcourir les événements dans leur ordre d’origine, doublons compris.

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
Si un autre appel lit la liste par position ou la modifie entre deux recherches,
garder la liste et vérifier le coût et la mise à jour d’un éventuel index.
