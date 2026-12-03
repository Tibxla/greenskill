---
id: java-appartenance-en-boucle
langage: java
ressource: cpu
statut: non-prouvée
sources:
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayList.html
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/HashSet.html
---

# Indexer les tests d’appartenance répétés

## Reconnaître

Une boucle filtre des relevés avec `allowed.contains(station)`, où `allowed` est une `ArrayList`.
Vérifier le type concret, y compris si le paramètre est déclaré `Collection`.
Suivre les écritures sur la liste. Ici, les stations autorisées sont fixées avant le premier relevé.

## Pourquoi ça coûte

Pour une station absente, la liste compare la clé à chaque élément. Pour une station présente,
elle s’arrête au premier succès. Le coût CPU dépend donc aussi de la fréquence des absences.
Un `HashSet` calcule le hachage de la clé et limite les comparaisons si les clés sont bien réparties.

## Corriger

Construire l’ensemble une seule fois. Si la liste sert aussi à l’affichage, la garder pour cet usage.

```java
// Avant
for (String station : samples) {
    if (stations.contains(station)) accept(station);
}
```

```java
// Après
var allowed = new HashSet<>(stations);
for (String station : samples) {
    if (allowed.contains(station)) accept(station);
}
```

Si le test d’appartenance est le seul usage, remplir directement le `HashSet`.

## Quand ne pas corriger

Une seule recherche ou une liste de quelques entrées peut coûter moins cher que la construction de l’index.
Vérifier le contrat `equals`/`hashCode` et la stabilité des clés après insertion.
Une copie cesse de refléter les mutations de la liste. Un remplacement direct change l’ordre
d’itération et élimine les doublons. Contrôler aussi le surcoût mémoire de la table.
