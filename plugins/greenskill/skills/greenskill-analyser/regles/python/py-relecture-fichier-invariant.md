---
id: py-relecture-fichier-invariant
langage: python
ressource: es
statut: non-prouvée
sources:
  - https://docs.python.org/3.14/library/pathlib.html#pathlib.Path.read_text
---

# Relire le même fichier de configuration à chaque passage

## Reconnaître

Dans une boucle, suivre le chemin passé à `read_text()` ou à `open()` puis
`read()`. Vérifier que le chemin, le contenu et l’encodage restent identiques
pendant le traitement. Le cas piégé crée un seuil commun à toutes les stations.

## Pourquoi ça coûte

Chaque lecture rouvre le fichier, en lit le contenu puis le ferme. Même si
le système garde les données en mémoire, ces passages sollicitent le noyau.
La métrique pertinente est le nombre d’appels système d’E/S sur fichier.

## Corriger

Lire et convertir le seuil une fois pour le groupe de stations. Si la collection
peut être vide, préserver le comportement initial, y compris les erreurs de lecture.

```python
# Avant
for station in stations:
    process(station, int(path.read_text(encoding="ascii")))

# Après, pour une liste de stations
if stations:
    limit = int(path.read_text(encoding="ascii"))
    for station in stations:
        process(station, limit)
```

## Quand ne pas corriger

Une boucle de surveillance peut avoir pour fonction de prendre en compte chaque
mise à jour du fichier. Garder la lecture au point où la fraîcheur est requise.
Si le chemin dépend de la station, déplacer une lecture unique hors de la
boucle utiliserait le même seuil pour des stations configurées différemment.
