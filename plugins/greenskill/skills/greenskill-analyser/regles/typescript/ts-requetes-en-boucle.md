---
id: ts-requetes-en-boucle
langage: typescript
ressource: reseau
statut: non-prouvée
sources:
  - https://github.com/cnumr/best-practices/blob/main/src/content/fiches/fr/RWEB_0021-limiter-le-nombre-d-appels-aux-api-http.mdx
  - https://fetch.spec.whatwg.org/
---

# Charger les fiches d’une page par lot

## Reconnaître

Une page connaît déjà les identifiants des fiches à afficher. Suivre la boucle
qui transforme chaque identifiant en URL puis en objet métier avec `fetch`.
Vérifier que l’API propose une lecture groupée des mêmes fiches.

## Pourquoi ça coûte

Une page de huit fiches provoque huit requêtes individuelles. Même sur une
connexion réutilisée, le serveur reçoit et traite huit demandes. Le cas piégé
compte les requêtes à la réception et consomme les fiches dans l’ordre demandé.

## Corriger

Regrouper les identifiants par page, dans la limite acceptée par l’API.
Ici, `get` vérifie le statut HTTP et l’API restitue les fiches dans l’ordre.

```ts
// Avant
const items = []
for (const id of pageIds) items.push(await get(`/item/${id}`))

// Après
const items = pageIds.length ? await get(`/items?ids=${pageIds.join(",")}`) : []
```

## Quand ne pas corriger

Une boucle peut découvrir l’identifiant suivant dans la réponse précédente.
Vérifier aussi les doublons, les fiches absentes et les erreurs partielles.
Si une fiche doit s’afficher dès sa réception, évaluer l’effet du lot sur cette
exigence. Borner sa taille pour respecter la longueur maximale des URL.
