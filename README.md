# GreenSkill

GreenSkill repère dans le code les lectures de fichier, calculs et requêtes qui se répètent inutilement. Ce plugin Claude Code propose une correction, vérifie le comportement et mesure le gain sur la ressource visée. Sur les 33 règles du catalogue, le banc d’essai en a prouvé **32** et a écarté une réécriture Python qui augmentait le temps CPU et le pic mémoire.

Projet du défi GreenSkill de la Nuit de l’Info 2026, proposé par l’IUT de Villetaneuse / Université Sorbonne Paris Nord.

## Installation

Avec Claude Code 2.1.292 ou ultérieur, installer le plugin depuis un terminal en une commande non interactive.

```sh
claude plugin install greenskill --marketplace Tibxla/greenskill -y
```

Avec une version antérieure qui prend en charge les plugins, ajouter le marketplace puis installer le plugin par son nom qualifié.

```sh
claude plugin marketplace add Tibxla/greenskill
claude plugin install greenskill@greenskill
```

Pour installer **et tester le diagnostic en une commande**, lancer cette ligne depuis la racine du dépôt avec Claude Code 2.1.292 ou ultérieur, une fois authentifié.

```sh
claude plugin install greenskill --marketplace Tibxla/greenskill -y && \
  claude -p '/greenskill:greenskill-analyser corpus/python/py-appartenance-liste-boucle/avant.py' \
    --add-dir "${CLAUDE_CONFIG_DIR:-$HOME/.claude}"/plugins/cache/greenskill/greenskill/*/skills/greenskill-analyser/regles/python
```

Le premier geste attendu du skill est de lire les fiches du catalogue installé, dans `regles/python/`. L’option `--add-dir` donne à la session non interactive accès à ce dossier. Le diagnostic doit ensuite signaler la règle `py-appartenance-liste-boucle`, de statut `prouvée`, à la ligne 5 de `avant.py`, sur le test `category in allowed`.

Pour exécuter le banc d’essai, prévoir Linux 5.3 ou ultérieur et Python 3.9 ou ultérieur. Selon le cas mesuré, le corpus cible CPython 3.14, Node 24, Java 25 ou le SDK .NET 10. Les E/S nécessitent `strace` et la permission de tracer les processus. Le banc ouvre un serveur sur la boucle locale.

## Utilisation

Dans Claude Code, « réduis la consommation de … » enchaîne l’analyse, la correction et la mesure. Remplacer les points de suspension par un fichier ou une fonction.

- `/greenskill:greenskill-analyser` classe les constats par impact estimé et laisse les fichiers intacts.
- `/greenskill-corriger` traite les constats admissibles un par un et vérifie les tests avant et après chaque correction.
- `/greenskill-mesurer` compare deux versions sur la même entrée et indique si la baisse dépasse la dispersion.

Le nom qualifié sélectionne l’analyseur du plugin même si le projet fournit un skill homonyme, alors que la forme courte `/greenskill-analyser` convient en l’absence de ce conflit.

Exemple de constat sur le fichier Python de la commande de test.

| Impact estimé | Fichier:ligne | id | Statut | Ressource | Pourquoi | Correction proposée ou conseil |
|---|---|---|---|---|---|---|
| Fort | `corpus/python/py-appartenance-liste-boucle/avant.py:5` | `py-appartenance-liste-boucle` | prouvée | cpu | Chacun des 5 000 000 d’événements déclenche une recherche dans la même liste. | Construire un ensemble avant la boucle et conserver le comptage de chaque événement. |

Pour mesurer ce cas directement depuis la racine du dépôt, sans session Claude Code, lancer le banc sur la paire de fichiers.

```sh
python3 plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py \
  corpus/python/py-appartenance-liste-boucle/avant.py \
  corpus/python/py-appartenance-liste-boucle/apres.py \
  --ressource cpu --repetitions 7 --json
```

## Résultats

Après chauffe, le banc a recueilli **7 échantillons par métrique et par version**. Chaque version a été exécutée 21 fois pour ces mesures, avec 7 passages ordinaires et 14 passages sous `strace`, sur la même machine Linux, sans autre campagne de mesure simultanée. Le tableau donne les gains extrêmes sur la ressource principale des **règles prouvées**, pour chaque moteur testé. [Rapport du banc](docs/resultats.md) · [Données JSON](banc/resultats.json) · [Journal de la campagne](JOURNAL.md)

| Langage et moteur | Règles | Prouvées | Plage de gains prouvés |
|---|---:|---:|---:|
| C# (.NET 10.0.15, SDK 10.0.404) | 6 | 6 | 46,721 à 91,824 % |
| Java 25.0.5.1 | 6 | 6 | 34,713 à 95,833 % |
| Python (CPython 3.14.4) | 8 | 7 | 67,395 à 99,219 % |
| TypeScript / JavaScript (Node 24.22.3) | 13 | 13 | 34,083 à 99,727 % |

**Une correction refusée.** Sur `py-concatenation-chaine-boucle`, remplacer `+=` par `join` porte le temps CPU de 262,960 à 288,706 ms et multiplie le pic mémoire par 2,99. Le gain CPU est négatif. Le plugin garde cette règle comme conseil et ne l’applique que sur demande explicite. [ADR 0003](docs/adr/0003-regle-prouvee-par-mesure.md)

**Un gain peut avoir un coût.** En C#, parcourir une séquence sans la matérialiser réduit le pic mémoire de 85,031 %, mais augmente le temps CPU de 63,8 %. Le détail ci-dessous signale les hausses secondaires supérieures à la fois à 5 % de leur moyenne initiale et à leur propre écart type.

[Application au code cible](docs/application-cockpit.md) · [Preuves des évaluations et du test d’installation vierge](docs/preuves/)

Sur trois dépôts d’autres équipes, la relecture a confirmé un constat du catalogue et classé les trois autres comme discutables, soit 0 % de faux positifs stricts (0/4). Hors catalogue, une piste sur quinze est un faux positif (6,7 %). [Vérification sur du code inconnu](docs/preuves/code-inconnu.md)

<details>
<summary>Détail des 33 règles, avec moyennes avant et après, gain et compromis</summary>

| Règle | Ressource (unité) | Avant → après | Gain (%) | Statut | Compromis |
|---|---|---:|---:|---|---|
| `cs-concatenation-chaine-boucle` | CPU (ms) | 825,283 → 393,861 | 52,276 | prouvée | aucun |
| `cs-enumeration-linq-repetee` | CPU (ms) | 533,802 → 284,404 | 46,721 | prouvée | aucun |
| `cs-materialisation-parcours-unique` | Mémoire (Ko) | 221424,571 → 33144,000 | 85,031 | prouvée | temps CPU +63,8 % |
| `cs-ouverture-fichier-par-ligne` | E/S (appels) | 263210,000 → 21521,286 | 91,824 | prouvée | aucun |
| `cs-recherche-lineaire-boucle` | CPU (ms) | 709,714 → 232,630 | 67,222 | prouvée | aucun |
| `cs-requete-http-par-element` | Réseau (requêtes) | 4099,000 → 820,000 | 79,995 | prouvée | aucun |
| `java-appartenance-en-boucle` | CPU (ms) | 1886,741 → 282,346 | 85,035 | prouvée | pic mémoire +10,4 % |
| `java-entiers-emballes` | Mémoire (Ko) | 166448,000 → 67884,571 | 59,216 | prouvée | aucun |
| `java-lecture-octet-par-octet` | E/S (appels) | 34321,286 → 1557,571 | 95,462 | prouvée | aucun |
| `java-lignes-materialisees` | Mémoire (Ko) | 259670,857 → 168184,000 | 35,232 | prouvée | aucun |
| `java-motif-recompile` | CPU (ms) | 842,457 → 550,019 | 34,713 | prouvée | aucun |
| `java-requetes-unitaires` | Réseau (requêtes) | 24,000 → 1,000 | 95,833 | prouvée | aucun |
| `py-appartenance-liste-boucle` | CPU (ms) | 864,267 → 281,795 | 67,395 | prouvée | aucun |
| `py-calcul-pur-repete` | CPU (ms) | 919,705 → 241,898 | 73,698 | prouvée | pic mémoire +37,2 %, appels d’E/S +24,1 % |
| `py-concatenation-chaine-boucle` | CPU (ms) | 262,960 → 288,706 | -9,791 | non-prouvée | pic mémoire ×2,99 |
| `py-lecture-lignes-materialisees` | Mémoire (Ko) | 155808,571 → 12128,000 | 92,216 | prouvée | aucun |
| `py-relecture-fichier-invariant` | E/S (appels) | 36526,000 → 532,000 | 98,544 | prouvée | aucun |
| `py-requetes-http-unitaires` | Réseau (requêtes) | 2048,000 → 16,000 | 99,219 | prouvée | aucun |
| `py-somme-liste-intermediaire` | Mémoire (Ko) | 270133,714 → 9461,143 | 96,498 | prouvée | aucun |
| `py-vidage-tampon-par-ligne` | E/S (appels) | 28622,000 → 724,000 | 97,470 | prouvée | aucun |
| `ts-accumulateur-recopie` | CPU (ms) | 1978,534 → 223,680 | 88,695 | prouvée | aucun |
| `ts-copie-profonde-en-boucle` | CPU (ms) | 363,037 → 239,301 | 34,083 | prouvée | aucun |
| `ts-ecouteur-apres-demontage` | Mémoire (Ko) | 460240,571 → 72756,000 | 84,192 | prouvée | aucun |
| `ts-ecriture-ligne-par-ligne` | E/S (appels) | 144130,286 → 694,429 | 99,518 | prouvée | aucun |
| `ts-fichier-entier-en-memoire` | Mémoire (Ko) | 266188,571 → 107047,429 | 59,785 | prouvée | temps CPU +9,5 %, appels d’E/S ×10,52 |
| `ts-json-parse-repete` | CPU (ms) | 1147,408 → 238,038 | 79,254 | prouvée | aucun |
| `ts-lecture-fichier-repetee` | E/S (appels) | 48127,571 → 131,571 | 99,727 | prouvée | aucun |
| `ts-liste-rendue-en-entier` | CPU (ms) | 1005,213 → 334,666 | 66,707 | prouvée | aucun |
| `ts-polling-page-masquee` | Réseau (requêtes) | 960,000 → 480,000 | 50,000 | prouvée | aucun |
| `ts-recherche-lineaire-en-boucle` | CPU (ms) | 2252,045 → 211,297 | 90,618 | prouvée | aucun |
| `ts-regexp-dans-boucle` | CPU (ms) | 1079,975 → 218,940 | 79,727 | prouvée | aucun |
| `ts-requete-identique` | Réseau (requêtes) | 1152,000 → 384,000 | 66,667 | prouvée | aucun |
| `ts-requetes-en-boucle` | Réseau (requêtes) | 1440,000 → 240,000 | 83,333 | prouvée | aucun |

</details>

## Méthode

Les sources du catalogue indiquent où chercher du travail évitable.
Chaque règle précise aussi quand la correction changerait le résultat ou coûterait davantage.
Un cas piégé associe deux programmes qui traitent les mêmes données. Le banc compare leurs sorties octet par octet.

Après chauffe, le banc alterne les deux versions et compare leurs moyennes sur la ressource annoncée.
Il faut au moins cinq répétitions et une baisse supérieure au plus grand écart type des deux séries pour prouver une règle.
Les autres métriques révèlent les compromis.
Pour exprimer l’énergie estimée en joules, le banc multiplie le temps CPU par une puissance supposée constante.

Sur le code cible, le correcteur rejoue les tests et le mesureur évalue chaque changement sur une charge représentative.
Une évaluation avec et sans plugin juge la qualité du diagnostic sur les mêmes extraits.
La méthode détaille les conditions de reproduction et les limites de ces mesures. [Méthode](docs/methode.md) · [Glossaire](GLOSSARY.md)

## Licence

[MIT](LICENSE)
