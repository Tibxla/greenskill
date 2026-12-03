---
id: py-concatenation-chaine-boucle
langage: python
ressource: cpu
statut: non-prouvée
sources:
  - https://github.com/green-code-initiative/creedengo-rules-specifications/tree/main/src/main/rules/GCI105
  - https://docs.python.org/3.14/library/stdtypes.html#str.join
  - https://github.com/python/cpython/blob/v3.14.4/Python/bytecodes.c
---

# Assembler des fragments de texte avec un accumulateur local

## Reconnaître

Une boucle fait `text += fragment` sur une chaîne initialement vide. Identifier
la provenance des fragments (liste existante ou génération à la demande) et
chercher si une autre variable conserve le préfixe courant.

## Pourquoi ça coûte

Si chaque ajout doit recopier le préfixe, la quantité de caractères copiés peut
croître quadratiquement. CPython 3.14 peut toutefois prolonger l’accumulateur
local lorsque personne d’autre ne référence sa valeur. À l’inverse, `join`
appliqué à un générateur retient les fragments pour assembler la chaîne finale.

## Corriger

Pour des fragments déjà disponibles, comparer les deux formes sur l’interpréteur
cible. Conserver le séparateur vide, l’ordre des fragments et le résultat vide
lorsque l’entrée est vide.

```python
# Avant
def render(parts):
    text = ""
    for part in parts:
        text += part
    return text

# Variante à mesurer
def render(parts):
    return "".join(parts)
```

## Quand ne pas corriger

Sur le cas piégé, CPython 3.14.4 assemble 1,8 million de fragments produits à
la demande. Sur cinq répétitions, `join` porte le temps CPU moyen de 252 à
276 ms et multiplie le pic mémoire par 2,98. Conserver ici la boucle locale.
L’ADR 0003 décrit un autre essai avec un surcoût mémoire différent. Refaire la
mesure si les fragments sont déjà stockés ou si un autre interpréteur est utilisé.
