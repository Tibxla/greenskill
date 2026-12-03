---
id: java-lecture-octet-par-octet
langage: java
ressource: es
statut: non-prouvée
sources:
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/io/FileInputStream.html
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/io/BufferedInputStream.html
---

# Tamponner une lecture séquentielle octet par octet

## Reconnaître

Remonter du `read()` sans argument jusqu’à l’ouverture du flux. Une boucle lit un
`FileInputStream` brut jusqu’à la fin du fichier, par exemple pour calculer une empreinte.
Vérifier les décorateurs interposés. Un flux déjà tamponné peut aussi se présenter comme un `InputStream`.

## Pourquoi ça coûte

Sur un fichier ordinaire sous Linux, lire isolément chaque octet du flux brut multiplie
les appels système. Le cache de pages du noyau peut éviter l’accès au disque tout en laissant ces appels.
Un `BufferedInputStream` remplit son tampon par blocs et sert les lectures suivantes depuis ce tampon.
La métrique pertinente est le nombre d’appels d’E/S sur le fichier.

## Corriger

```java
// Avant
try (var input = new FileInputStream(file)) {
    consumeBytes(input);
}
```

```java
// Après
try (var input = new BufferedInputStream(new FileInputStream(file))) {
    consumeBytes(input);
}
```

Garder le résultat de `read()` dans un `int` pour distinguer l’octet 255 de la fin de fichier.
Confier le flux enveloppé au lecteur pour toute la durée du parcours.

## Quand ne pas corriger

Un second tampon apporte peu si le flux est déjà tamponné ou si l’appelant lit par grands blocs.
Écarter cette correction si un autre lecteur partage la position du descripteur :
le remplissage du tampon peut avancer cette position au-delà du dernier octet consommé.
Le cas du corpus porte sur un fichier ordinaire lu de bout en bout.
