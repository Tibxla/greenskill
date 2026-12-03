---
id: py-lecture-lignes-materialisees
langage: python
ressource: memoire
statut: non-prouvée
sources:
  - https://docs.python.org/3.14/library/io.html#io.IOBase.readlines
---

# Charger toutes les lignes avant un parcours unique

## Reconnaître

Chercher `for line in stream.readlines()` ou une affectation à `lines` suivie
d’un seul parcours. Vérifier si le traitement lit seulement la ligne courante.
Dans le corpus, chaque ligne fournit une valeur à ajouter au total.

## Pourquoi ça coûte

Sans limite, `readlines()` lit jusqu’à la fin du fichier et garde une liste
avec un objet par ligne. Le pic mémoire augmente avec la taille du fichier.
L’itération directe garde le tampon de lecture et la ligne en cours de traitement.

## Corriger

Effectuer le calcul pendant que le fichier est ouvert. Conserver le mode
d’ouverture, l’encodage et le traitement des fins de ligne.

```python
# Avant
with path.open("rb") as stream:
    total = sum(parse(line) for line in stream.readlines())

# Après
with path.open("rb") as stream:
    total = sum(parse(line) for line in stream)
```

## Quand ne pas corriger

Une opération qui trie toutes les lignes ou accède à des positions arbitraires
peut avoir besoin d’une collection. Si le traitement modifie le fichier source,
le parcours progressif risque de lire ces modifications.

Avec `readlines()`, une erreur de lecture ou de décodage empêche tout traitement.
En lecture progressive, un octet UTF-8 invalide en fin de fichier peut être
détecté après l’enregistrement des premières lignes. Si l’import doit être
publié en entier, conserver la lecture préalable, sauf si une transaction
rend tous les effets visibles ensemble et les annule en cas d’erreur.

Une seule ligne géante peut encore dominer le pic mémoire même avec une
lecture ligne par ligne.
