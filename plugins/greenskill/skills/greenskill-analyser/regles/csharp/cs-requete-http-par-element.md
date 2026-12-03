---
id: cs-requete-http-par-element
langage: csharp
ressource: reseau
statut: non-prouvée
sources:
  - https://learn.microsoft.com/en-us/azure/architecture/antipatterns/chatty-io/
  - https://rweb.greenit.fr/fr/fiches/RWEB_0021-limiter-le-nombre-d-appels-aux-api-http
---

# Une requête HTTP par élément d’une collection

## Reconnaître

Suivre les appels d’un même `HttpClient` dans une boucle sur des identifiants.
Rechercher dans le contrat de l’API un point d’accès qui accepte plusieurs clés
et renvoie les mêmes champs, avec les mêmes droits d’accès.

## Pourquoi ça coûte

Chaque élément entraîne une requête et une réponse avec leurs en-têtes.
Réutiliser la connexion évite certaines ouvertures de socket, mais laisse
le nombre de requêtes intact. Le serveur du banc compte les requêtes reçues.

## Corriger

```csharp
// Avant
foreach (int id in ids)
    Consume(await ReadItem(client, id));

// Après
foreach (int[] batch in ids.Chunk(5))
{
    var items = await ReadItems(client, batch);
    foreach (var item in items) Consume(item);
}
```

Ici, `ReadItem` lit `/item/7` et `ReadItems` lit par exemple `/items?ids=7,9`.
Le serveur du banc conserve l’ordre et la multiplicité des clés. Avec une autre API,
vérifier le traitement des doublons, des résultats manquants et du dernier lot incomplet.
Borner chaque lot selon la taille de l’URL et la limite annoncée par le serveur.

## Quand ne pas corriger

Conserver la lecture individuelle si l’identifiant suivant dépend de la réponse
précédente ou si l’API ne fournit aucune lecture groupée équivalente. Une panne
partielle peut aussi changer les éléments déjà livrés et ceux à réessayer.
Lancer les appels unitaires en parallèle conserve une requête par élément.
