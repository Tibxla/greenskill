---
name: greenskill-mesurer
description: >-
  « mesure le gain de cette correction », « compare ces deux versions du code »,
  /greenskill-mesurer. Exécute un avant/après pour le CPU, la mémoire, les E/S
  ou le réseau. Pour repérer quoi corriger dans une seule version du code,
  utiliser greenskill-analyser.
---

# Mesurer le gain d’une correction

Pour « réduis la consommation de … », mesurer la paire transmise par le
correcteur après les tests et lui retourner le verdict pour ce constat.
En invocation directe, partir des deux versions fournies et de la ressource visée.

## Préparer deux programmes comparables

Si les deux fichiers sont déjà exécutables par le banc d’essai, vérifier leur
entrée et leur sortie. Sinon, extraire le code concerné des versions exactes
avant et après la correction et construire deux petits programmes autonomes.

1. Employer le même programme appelant des deux côtés. Reproduire une entrée
   représentative du projet (taille, distribution, nombre d’appels), générée de
   façon déterministe. Viser environ 0,2 à 3 s par exécution et un pic mémoire
   inférieur à 1 Go. Seule l’implémentation concernée doit varier.
2. Appeler réellement la fonction et utiliser son résultat. Par exemple, pour
   une fonction qui rend des lignes triées, afficher une empreinte stable de la
   séquence complète afin qu’une inversion soit visible dans la sortie.
3. Vérifier les effets observables par les tests du projet. Le banc compare les
   sorties standard **octet par octet**. Une divergence invalide la comparaison.
4. Employer la bibliothèque standard. Pour les fichiers, utiliser le dossier
   de travail vide fourni dans `BANC_DIR`. Pour le réseau, adresser les requêtes
   au serveur factice local fourni dans `BANC_URL`.
5. Indiquer ce que reproduit l’extrait (par exemple des lectures en boucle sur
   un lot donné). Un gain sur cette charge ne chiffre pas le gain du projet entier.

## Lancer le banc d’essai

Le langage est déduit de l’extension commune aux deux fichiers. Utiliser
`.ts` (syntaxe effaçable), `.js`, `.mjs`, `.py`, `.java` (classe `Main` non
publique) ou `.cs` (instructions de premier niveau). Le banc compile au besoin
hors mesure. Adapter les chemins et la ressource dans cet exemple exécutable.

```sh
python3 "${CLAUDE_PLUGIN_ROOT}/skills/greenskill-mesurer/scripts/mesurer.py" \
  avant.py apres.py --ressource cpu --repetitions 5 --json
```

Les deux chemins sont obligatoires. Les options sont `--ressource`
(`cpu`, `memoire`, `es`, `reseau`), `--repetitions N` et `--json`.
Choisir la ressource du constat ou celle demandée. Utiliser la sortie JSON pour
reprendre les valeurs du banc. Si les sorties divergent, retourner « sorties
divergentes » avec la commande, l’entrée et le diagnostic du banc pour permettre
le rejeu sur les versions exactes. Une métrique manquante se traite ci-dessous.
Pour tout autre échec, indiquer la commande et la cause observée et rendre
« gain non établi » sans produire de chiffres de substitution.

## Interpréter le résultat

Le JSON contient `id`, `langage`, `ressource`, `mesure_avant`, `mesure_apres`,
`unite`, `gain_pct`, `repetitions`, `ecart_type` et `prouve`.
Les deux mesures sont les moyennes des exécutions alternées après chauffe.

| Ressource | Mesure principale |
|---|---|
| `cpu` | Temps CPU utilisateur et système, en ms |
| `memoire` | Pic de mémoire résidente, en Ko |
| `es` | Nombre d’appels système d’E/S sur fichier |
| `reseau` | Nombre de requêtes reçues par le serveur factice |

Rendre une ligne par paire avec l’emplacement ou l’identifiant du constat,
la charge, la ressource, les moyennes avant et après avec leur unité, le gain
en % lorsqu’il est défini, le nombre de répétitions, l’écart type et le verdict.

- Si la métrique manque avant ou après (valeur `null`, par exemple en l’absence
  de `strace` pour les E/S), rendre « mesure indisponible » avec le diagnostic du banc.
- Si les deux mesures sont disponibles et que `mesure_avant` vaut zéro, rendre
  les deux valeurs absolues avec leur unité et « gain relatif indéfini ».

Lorsque les deux mesures sont disponibles et la référence strictement positive,
interpréter le verdict du banc.

- `prouve: true` signifie « gain prouvé sur cette charge ». Il faut au moins
  cinq répétitions, un gain strictement positif et une différence de moyennes
  supérieure au plus grand des deux écarts types, exprimé dans la même unité.
- `prouve: false` signifie « gain non prouvé ». Préciser si la ressource
  augmente, si l’écart reste dans la dispersion ou si les répétitions manquent.
  Conserver le signe de `gain_pct` et le statut de la règle dans le catalogue.

Le banc mesure des ressources. L’énergie est estimée, jamais mesurée (ADR 0002).
Si une méthode de conversion documentée est disponible, citer ses hypothèses
et étiqueter le résultat « énergie estimée ». Sinon, s’en tenir aux métriques du banc.
