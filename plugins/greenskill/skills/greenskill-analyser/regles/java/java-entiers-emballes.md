---
id: java-entiers-emballes
langage: java
ressource: memoire
statut: non-prouvée
sources:
  - https://docs.oracle.com/javase/specs/jls/se25/html/jls-5.html#jls-5.1.7
  - https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/ArrayList.html
---

# Stocker une série dense d’entiers dans un tableau primitif

## Reconnaître

Une `ArrayList<Integer>` accumule un nombre connu de mesures issues d’un calcul de type `int`.
Après remplissage, chaque lecture sert à un calcul ou à une comparaison numérique,
par exemple `readings.get(i) > seuil` avec un seuil de type `int`.
Chercher les usages de `null`, les ajouts tardifs et les méthodes qui exposent la liste à un appelant.

## Pourquoi ça coûte

La liste stocke des références. Lors du remplissage, l’autoboxing convertit chaque entier
en `Integer`. Hors des valeurs partagées, les objets restent vivants aussi longtemps que la liste.
Même dimensionnée exactement, la liste a besoin de son tableau de références et des objets référencés.
Un `int[]` contient directement les valeurs dans un seul tableau.

## Corriger

```java
// Avant
var readings = new ArrayList<Integer>(size);
for (int i = 0; i < size; i++) readings.add(readSensor());
long sample = readings.get(index);
```

```java
// Après
int[] readings = new int[size];
for (int i = 0; i < size; i++) readings[i] = readSensor();
long sample = readings[index];
```

Remplir tous les indices lus. Le zéro initial d’un tableau pourrait masquer une valeur manquante.

## Quand ne pas corriger

Conserver la représentation si `null` distingue une absence de la valeur zéro, ou si le contrat
public exige une liste modifiable dont la taille évolue. La conserver aussi si le code observe
l’identité des objets. Entre deux références `Integer`, `==` et `!=` comparent leur identité.
Dans un `int[]`, deux éléments de même valeur sont toujours égaux.

Si toutes les valeurs sont déjà partagées, le gain mémoire peut être plus faible.
Un accumulateur `Integer` local relève d’un autre cas :
le JIT peut éliminer certains objets temporaires. Mesurer le pic RSS sur les valeurs réellement retenues.
