---
id: py-requetes-http-unitaires
langage: python
ressource: reseau
statut: non-prouvée
sources:
  - https://rweb.greenit.fr/fr/fiches/RWEB_0021-limiter-le-nombre-d-appels-aux-api-http
  - https://docs.python.org/3.14/library/urllib.request.html#urllib.request.urlopen
---

# Interroger une API identifiant par identifiant

## Reconnaître

Une boucle appelle `urlopen` sur la même route pour chaque identifiant.
Vérifier dans le contrat de l’API qu’une route groupée fournit les mêmes
champs pour plusieurs identifiants. Repérer l’ordre attendu et les doublons.

## Pourquoi ça coûte

Chaque identifiant entraîne une requête complète et une réponse avec leurs
en-têtes. Sur le serveur du banc, une requête groupée renvoie les mêmes
objets dans l’ordre demandé. Le serveur compte les requêtes qu’il reçoit.

## Corriger

Découper les identifiants en lots selon les limites de l’API et de l’URL.
Ici, `fetch` lit le JSON du serveur et les identifiants sont des entiers.

```python
# Avant
for station in stations:
    process(fetch(f"/item/{station}"))

# Après
from itertools import batched

for batch in batched(stations, 128):
    ids = ",".join(map(str, batch))
    for item in fetch(f"/items?ids={ids}"):
        process(item)
```

## Quand ne pas corriger

Vérifier les erreurs partielles, les éléments manquants et les garanties
d’ordre avant d’utiliser la route groupée. Conserver les appels unitaires si
la requête suivante dépend de la réponse précédente ou si chaque lecture doit
observer un état mis à jour par `process`. Des appels unitaires parallèles
comptent toujours pour autant de requêtes.
