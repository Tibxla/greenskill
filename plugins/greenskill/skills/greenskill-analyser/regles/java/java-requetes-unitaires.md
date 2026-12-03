---
id: java-requetes-unitaires
langage: java
ressource: reseau
statut: non-prouvée
sources:
  - https://rweb.greenit.fr/fr/fiches/RWEB_0047-limiter-le-nombre-de-requetes-http
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpClient.html
---

# Grouper les lectures HTTP par identifiant

## Reconnaître

Une boucle envoie un GET par identifiant au même service, avec les mêmes droits.
Les identifiants sont déjà disponibles et chaque requête lit une donnée indépendante.
Rechercher dans le contrat de l’API une lecture groupée qui rend les mêmes éléments.

## Pourquoi ça coûte

Chaque envoi compte pour une requête reçue par le serveur, même quand `HttpClient` réutilise
la connexion. Lancer les envois en parallèle peut réduire l’attente tout en gardant ce nombre.
Le serveur du banc accepte plusieurs identifiants dans un GET et respecte l’ordre demandé.

## Corriger

```java
// Avant, pour des identifiants entiers
for (int id : ids) consumeItem(get("/item/" + id));
```

```java
// Après, pour un lot non vide accepté par l’API
var query = new StringJoiner(",");
for (int id : ids) query.add(Integer.toString(id));
consumeItems(get("/items?ids=" + query));
```

Lire les valeurs du tableau renvoyé. Si le service réordonne les réponses, rétablir
l’ordre, y compris les occurrences multiples d’un identifiant, avant de les transmettre.
Pour une entrée vide, conserver le comportement de la boucle qui n’envoie rien.
Découper les grandes collections selon la limite d’éléments et la longueur d’URL admises.

## Quand ne pas corriger

Écarter le regroupement si l’API ne le prend pas en charge, si les droits varient par élément
ou si la requête suivante dépend de la réponse précédente. Vérifier les garanties
en cas d’identifiant absent, d’échec partiel ou de données modifiées entre deux lectures.
Le nombre de requêtes se vérifie côté serveur, indépendamment du temps d’attente du client.
