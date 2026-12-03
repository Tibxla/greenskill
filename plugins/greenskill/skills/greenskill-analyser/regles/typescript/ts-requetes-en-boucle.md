---
id: ts-requetes-en-boucle
langage: typescript
ressource: reseau
statut: non-prouvée
sources:
  - https://github.com/cnumr/best-practices/blob/main/src/content/fiches/fr/RWEB_0021-limiter-le-nombre-d-appels-aux-api-http.mdx
  - https://fetch.spec.whatwg.org/
  - https://w3c.github.io/ServiceWorker/#request-matches-cached-item-algorithm
---

# Charger les fiches d’une page par lot

## Reconnaître

Une page connaît déjà les identifiants des fiches à afficher. Suivre la boucle
qui transforme chaque identifiant en URL puis en objet métier avec `fetch`.
Vérifier que l’API propose une lecture groupée des mêmes fiches. Suivre aussi
les requêtes dans le service worker pour savoir lesquelles atteignent le serveur.

## Pourquoi ça coûte

À cache froid, une page de huit fiches peut provoquer huit requêtes serveur.
À cache chaud, le service worker peut servir toute la page hors ligne.
Une réponse enregistrée pour `/item/1` a une autre clé que `/items?ids=1,2`.

## Corriger

Dans cet exemple, le service worker sert le cache en priorité. `readCachedItem`
et `storeItem` suivent sa politique de fraîcheur, de clés et de métadonnées
pour chaque fiche individuelle. `get` vérifie le statut HTTP et le serveur
renvoie une fiche pour chaque identifiant demandé.

```ts
// Avant
const items = []
for (const id of pageIds) items.push(await get(`/item/${id}`))

// Après
const byId = new Map<number, Item>()
const missing: number[] = []
for (const id of new Set(pageIds)) {
  const cached = await readCachedItem(id)
  if (cached) byId.set(id, cached)
  else missing.push(id)
}
if (missing.length) {
  for (const item of await get(`/items?ids=${missing.join(",")}`)) {
    await storeItem(item)
    byId.set(item.id, item)
  }
}
const items = pageIds.map(id => byId.get(id)!)
```

Tester hors ligne avec les seules réponses individuelles en cache. En ligne,
avec un cache partiel, inspecter les identifiants envoyés au serveur. Puis
rouvrir la page hors ligne pour vérifier que les nouvelles fiches y figurent.

## Quand ne pas corriger

Une boucle peut découvrir l’identifiant suivant dans la réponse précédente.
Vérifier aussi les doublons, les fiches absentes et les erreurs partielles.
Si une fiche doit s’afficher dès sa réception, évaluer l’effet du lot sur cette
exigence. Borner sa taille pour respecter la longueur maximale des URL.
Si le service worker revalide les fiches, partitionne le cache par utilisateur
ou sert un contenu de secours, conserver ces comportements avant de regrouper.
