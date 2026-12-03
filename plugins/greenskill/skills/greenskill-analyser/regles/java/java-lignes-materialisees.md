---
id: java-lignes-materialisees
langage: java
ressource: memoire
statut: non-prouvée
sources:
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/file/Files.html#readAllLines(java.nio.file.Path)
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/io/BufferedReader.html
---

# Parcourir les lignes d’un fichier au fil de la lecture

## Reconnaître

Une boucle consomme une seule fois le résultat de `Files.readAllLines(path)`.
Le résultat retourné par la méthode englobante est un compteur, une somme ou une autre valeur bornée.
Vérifier que ni le calcul ni ses appelants ne conservent les lignes ou n’y accèdent par indice.

## Pourquoi ça coûte

`readAllLines` construit la liste complète avant le premier tour de boucle.
Les chaînes et les références de la liste occupent simultanément de la mémoire.
Avec un lecteur tamponné, les lignes traitées peuvent être récupérées par le ramasse-miettes.
Le pic RSS dépend aussi de la taille des lignes, du tas de la JVM et du calcul effectué.

## Corriger

```java
// Avant
for (String line : Files.readAllLines(path, charset)) {
    if (line.endsWith(";absent")) missing++;
}
```

```java
// Après
try (var reader = Files.newBufferedReader(path, charset)) {
    String line;
    while ((line = reader.readLine()) != null) {
        if (line.endsWith(";absent")) missing++;
    }
}
```

Conserver le jeu de caractères et l’ordre de lecture. Une ligne vide doit encore être traitée.

## Quand ne pas corriger

Un tri global ou un accès aléatoire peut exiger la conservation des valeurs.

Examiner tout `break` ou `return` anticipé, même dans une recherche sans effet de bord.
Après une première correspondance, le reste du fichier peut contenir une séquence mal encodée.
Si le contrat exige une lecture intégrale comme avec `readAllLines`, mémoriser le résultat,
cesser d’évaluer le prédicat et poursuivre les appels à `readLine()` jusqu’à la fin.
Renvoyer le résultat après la fermeture du lecteur et laisser remonter les erreurs de lecture.

Si le traitement publie des résultats au fil de l’eau, une erreur de lecture tardive peut laisser
des effets partiels là où `readAllLines` aurait échoué avant la première publication.
Le compteur local du cas piégé est affiché après la fermeture du lecteur.
