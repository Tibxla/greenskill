---
id: py-calcul-pur-repete
langage: python
ressource: cpu
statut: non-prouvée
sources:
  - https://docs.python.org/3.14/library/functools.html#functools.cache
---

# Recalculer une fonction pure pour les mêmes arguments

## Reconnaître

Une boucle appelle une fonction coûteuse dont les mêmes arguments reviennent.
Dans le cas piégé, quatre lots demandent les agencements des mêmes surfaces
entières. Le résultat dépend seulement de la surface et tient dans un entier.

## Pourquoi ça coûte

Chaque appel reparcourt les largeurs possibles jusqu’à la racine de la surface.
Un cache conserve le premier résultat pour que les appels suivants se résument à
une recherche. La mémoire retenue croît avec le nombre d’arguments distincts.

## Corriger

Mémoriser au niveau de la fonction pure. Dans cet exemple, `count_layouts`
effectue le calcul et renvoie un entier immuable.

```python
# Avant
def layouts(area):
    return count_layouts(area)

# Après
from functools import cache

@cache
def layouts(area):
    return count_layouts(area)
```

## Quand ne pas corriger

Tous les arguments doivent être hachables. Une liste passée en argument
provoquerait une erreur dès la recherche dans le cache.
Deux appels dont les clés de cache sont égales doivent aussi produire des
résultats interchangeables. Ainsi, `Decimal('1.0')` et `Decimal('1.00')`
sont égaux, mais `format(x, 'f')` renvoie respectivement `'1.0'` et `'1.00'`.
Avec `@cache`, le second appel réutiliserait `'1.0'`. Si le résultat dépend
de la représentation, l’inclure dans la clé ou conserver le calcul initial.

Écarter les appels qui lisent l’heure, consultent des données changeantes ou
produisent un effet attendu à chaque passage. Renvoyer le même objet mutable à
plusieurs appelants peut aussi changer le résultat. Des clés presque toujours
uniques remplissent le cache. Pour un service de longue durée, vérifier le taux
de réutilisation et envisager un `lru_cache(maxsize=…)` de taille mesurée.
