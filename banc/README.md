# Banc d’essai GreenSkill

Depuis la racine du dépôt, ces commandes mesurent tout le corpus, un langage, puis un seul cas piégé.

```sh
./banc/lancer.sh
./banc/lancer.sh python
./banc/lancer.sh python py-mon-cas
```

Le lanceur lit la ressource principale dans chaque `cas.json`. À la fin d’une campagne réussie, il remplace les entrées mesurées dans `banc/resultats.json` et régénère `docs/resultats.md` pour tous les identifiants enregistrés. Pour travailler sur ses propres cas et recevoir les deux rapports ailleurs, utiliser `--corpus DOSSIER --sortie DOSSIER`. Pour augmenter la taille des séries, ajouter par exemple `--repetitions 10`.

### Mesurer deux fichiers avec le plugin seul

Depuis le projet contenant les programmes, définir `PLUGIN` comme le chemin du plugin installé. Dans ce dépôt, utiliser `PLUGIN=plugins/greenskill`.

```sh
python3 "$PLUGIN/skills/greenskill-mesurer/scripts/mesurer.py" original.py corrige.py --ressource cpu --repetitions 5 --json
```

Les chemins peuvent pointer vers deux programmes autonomes du même langage. Le cœur reconnaît `.py`, `.ts`, `.js`, `.mjs`, `.java` et `.cs`. Sans option, il mesure le CPU sur cinq répétitions et imprime un résumé texte. Le JSON expose les valeurs principales et le détail des quatre ressources dans `metriques`. Un gain indéfini ou une métrique indisponible vaut `null`.

Le banc utilise Linux, Python 3 et sa bibliothèque standard. Installer le runtime du langage à mesurer. Les versions du contrat sont CPython 3.14, Node 24 (types TypeScript effaçables), Java 25 et le SDK .NET 10. Le banc cherche `dotnet` dans le `PATH`, puis dans `$HOME/.dotnet`. Chaque fichier Java définit le point d’entrée `Main`. Le programme C# est un fichier autonome sans paquet à restaurer. Les deux versions sont compilées séparément avant le tour de chauffe. Pour C#, seul le binaire produit est chronométré.

### Interpréter une mesure

Un tour de chauffe exécute les deux versions. Le banc alterne ensuite avant et après sur au moins cinq répétitions par version. Chaque invocation démarre un nouveau processus dans un dossier vide indiqué par `BANC_DIR`. Le serveur HTTP est accessible via `BANC_URL` sur un port libre de `127.0.0.1`. Toutes les sorties standard, chauffe et traçage compris, doivent être identiques octet par octet. Une divergence ou un programme en échec interrompt la campagne. Les données de travail sont créées sous `data/tmp/` puis nettoyées.

| Ressource | Valeur relevée par exécution |
|---|---|
| CPU | Temps utilisateur et système de l’enfant, en ms, d’après `os.wait4`. |
| Mémoire | Pic RSS de l’enfant, en Ko (1 024 octets sous Linux), d’après le même appel. |
| E/S | Nombre d’appels système sur un chemin et d’opérations sur un descripteur de fichier, selon le périmètre ci-dessous. |
| Réseau | Nombre de requêtes GET reçues par le serveur factice pendant l’exécution. |

Pour les E/S, chaque répétition bénéficie de deux invocations supplémentaires par version. `strace -f -c -e trace=%file` compte les appels prenant un chemin, y compris les tentatives en échec. Un second passage avec `strace -f -yy` identifie le fichier visé par les lectures, écritures, fermetures, recherches de position, synchronisations, troncatures, lectures de répertoire et appels `fstat`. Seuls les descripteurs décodés avec un chemin absolu sont retenus. Les deux comptes sont additionnés. Cette méthode permet de distinguer, par exemple, une lecture de fichier et une lecture sur socket. Elle inclut les accès du runtime et ceux aux périphériques nommés. La mesure exclut les accès mémoire après `mmap`, les transferts par `sendfile` et les écritures de console, que le banc capture par des tubes. Le nombre d’appels ne donne ni les octets transférés ni les accès physiques au disque. En l’absence de `strace` ou de permission de traçage, les E/S sont indisponibles et les autres métriques restent exploitables.

La sortie donne les moyennes avant et après. Le gain en pourcentage est `100 × (avant − après) / avant` pour une moyenne avant positive. L’écart type retenu est le plus grand des deux écarts types d’échantillon (diviseur N − 1). La règle est prouvée si le gain est positif, avec au moins cinq répétitions et une baisse en unités de la ressource strictement supérieure à cet écart type. [Contrat du banc](CONTRAT.md)

La charge de la machine, les caches du système et le lancement du runtime contribuent à la dispersion. La chauffe prépare les caches du système, mais chaque JVM ou processus .NET recommence sa compilation à la volée. Sur un cas très court, le démarrage peut dominer le coût du programme. Un superviseur Python minimal appelle `os.wait4` pour que la taille du banc en mémoire ne fixe pas le plancher du pic RSS. Le pic décrit le processus observé, sans sommer les pics d’un arbre de processus. Les programmes doivent terminer leur travail et attendre leurs éventuels sous-processus avant de quitter. Le compteur réseau couvre exclusivement les requêtes vers le serveur du banc. Le serveur requiert l’autorisation d’écoute locale.

### Énergie estimée

Le rapport calcule l’**énergie estimée** de chaque version par `temps CPU moyen en ms × 8,125 / 1 000`, en joules. La constante de 8,125 W par cœur est une hypothèse de comparaison. Elle répartit l’enveloppe thermique de 65 W du Ryzen 7 7700 entre ses huit cœurs. La puissance réelle dépend du matériel, de la fréquence et de la charge. Ce modèle couvre le temps CPU et exclut la mémoire, le stockage, le réseau et la consommation au repos. [Fiche technique AMD Ryzen 7 7700](https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7700.html) · [ADR 0002](../docs/adr/0002-energie-estimee.md)

### Appliquer les statuts et tester le banc

```sh
python3 banc/appliquer-statuts.py --dry-run
python3 banc/appliquer-statuts.py
./banc/tests/lancer-tests.sh
```

La commande de statut recalcule le critère à partir des mesures. Une règle sans résultat devient `non-prouvée`. L’option `--dry-run` affiche les modifications proposées. Pour utiliser des copies, passer `--resultats FICHIER --regles DOSSIER`. La suite de tests utilise ses propres programmes et écrit les rapports et règles de test dans un dossier temporaire.
