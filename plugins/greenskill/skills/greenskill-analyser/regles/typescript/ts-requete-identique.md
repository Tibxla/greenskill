---
id: ts-requete-identique
langage: typescript
ressource: reseau
statut: non-prouvée
sources:
  - https://github.com/cnumr/best-practices/blob/main/src/content/fiches/fr/RWEB_0072-mettre-en-cache-les-reponses-ajax.mdx
  - https://fetch.spec.whatwg.org/
---

# Réutiliser une fiche pendant la construction d’un rapport

## Reconnaître

Plusieurs vues d’un même rapport appellent le même chargeur de fiches.
Comparer l’URL, les paramètres, la version des données, la langue et le contexte
d’authentification. Vérifier si une deuxième lecture atteint vraiment le réseau.

## Pourquoi ça coûte

Si trois vues affichent la même fiche immuable, chacune télécharge et décode
la même réponse. Le nombre de requêtes dépend alors du nombre d’affichages
alors qu’un seul résultat suffit pour les trois.

## Corriger

Créer le cache à l’entrée du rapport. Dans cette boucle séquentielle, mémoriser
la fiche décodée après une réponse réussie. Le cache devient libérable à la fin
du rapport. Ici, tous les identifiants désignent des fiches du même catalogue.

```ts
// Avant
for (const id of ids) display(await load(id))

// Après
const items = new Map<number, Item>()
for (const id of ids) {
  let item = items.get(id)
  if (item === undefined) {
    item = await load(id)
    items.set(id, item)
  }
  display(item)
}
```

## Quand ne pas corriger

Une lecture qui doit voir les dernières modifications exige une stratégie
d’invalidation. Un cache partagé entre utilisateurs exige une clé adaptée.
Vérifier aussi que les vues ne modifient pas la fiche partagée. Pour des appels
concurrents, mutualiser la promesse en vol et permettre un nouvel essai après échec.
