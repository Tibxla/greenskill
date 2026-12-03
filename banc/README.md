# Banc d’essai GreenSkill

Depuis la racine du dépôt, ces commandes mesurent tout le corpus, un langage, puis un seul cas piégé.

```sh
./banc/lancer.sh
./banc/lancer.sh python
./banc/lancer.sh python py-mon-cas
```

Le lanceur lit la ressource principale dans chaque `cas.json`. Une campagne complète réussie remplace les deux rapports, `banc/resultats.json` et `docs/resultats.md`, par les résultats du corpus courant. Un filtre remplace uniquement les résultats du langage ou du cas demandé. Un langage vidé perd ainsi ses anciennes preuves. Une erreur de mesure interrompt la campagne avant publication. Pour travailler sur ses propres cas et recevoir les deux rapports ailleurs, utiliser `--corpus DOSSIER --sortie DOSSIER`. Pour augmenter la taille des séries, ajouter par exemple `--repetitions 10`.

### Mesurer deux fichiers avec le plugin seul

Depuis le projet contenant les programmes, définir `PLUGIN` comme le chemin du plugin installé. Dans ce dépôt, utiliser `PLUGIN=plugins/greenskill`.

```sh
python3 "$PLUGIN/skills/greenskill-mesurer/scripts/mesurer.py" original.py corrige.py --ressource cpu --repetitions 5 --json
```

Les chemins peuvent pointer vers deux programmes autonomes du même langage. Le cœur reconnaît `.py`, `.ts`, `.js`, `.mjs`, `.java` et `.cs`. Sans option, il mesure le CPU sur cinq répétitions et imprime un résumé texte. Le JSON expose les valeurs principales et le détail des quatre ressources dans `metriques`. Un gain indéfini ou une métrique indisponible vaut `null`.

Le banc utilise Linux 5.3 ou ultérieur et Python 3.9 ou ultérieur pour surveiller chaque processus par son descripteur de PID (`pidfd`). Le cœur utilise la bibliothèque standard. Installer le runtime du langage à mesurer. Les versions du contrat sont CPython 3.14, Node 24 (types TypeScript effaçables), Java 25 et le SDK .NET 10. Le banc cherche `dotnet` dans le `PATH`, puis dans `$HOME/.dotnet`. Chaque fichier Java définit le point d’entrée `Main`. Le programme C# est un fichier autonome. La restauration NuGet utilise une source locale vide et les composants livrés avec le SDK. Les deux versions sont compilées séparément avant le tour de chauffe. Pour C#, seul le binaire produit est chronométré.

Pour une campagne isolée du réseau de la machine, utiliser `./banc/lancer.sh --hors-ligne`. Le cœur accepte la même option. Le serveur et ses clients partagent alors un espace réseau Linux dont la seule interface est la boucle locale. Sur une machine connectée, ce mode requiert `unshare`, `ip` et la permission de créer un espace utilisateur et réseau. Un refus arrête la commande avant la compilation. En mode ordinaire, les programmes doivent respecter la destination `BANC_URL` du contrat. Dans les deux modes, le banc retire les variables de proxy et configure une connexion directe.

### Interpréter une mesure

Un tour de chauffe exécute les deux versions. Le banc alterne ensuite avant et après sur au moins cinq répétitions par version. Chaque invocation démarre un nouveau processus dans un dossier vide indiqué par `BANC_DIR`. Le serveur HTTP est accessible via `BANC_URL` sur un port libre de `127.0.0.1`. Toutes les sorties standard, chauffe et traçage compris, doivent être identiques octet par octet. Une divergence ou un programme en échec interrompt la campagne. Le délai par défaut est de 60 secondes pour chaque compilation, sonde, exécution ou passage sous trace. L’option `--delai SECONDES` le règle sur les deux commandes. Il couvre la lecture des sorties, y compris si un descendant garde un tube ouvert. À expiration, le banc arrête le groupe de processus et attend sa terminaison avant de fermer le serveur et de nettoyer les données sous `data/tmp/`.

| Ressource | Valeur relevée par exécution |
|---|---|
| CPU | Temps utilisateur et système de l’enfant, en ms, d’après `os.wait4`. |
| Mémoire | Pic RSS de l’enfant, en Ko (1 024 octets sous Linux), d’après le même appel. |
| E/S | Nombre d’appels système sur un chemin et d’opérations sur un descripteur de fichier, selon le périmètre ci-dessous. |
| Réseau | Nombre de requêtes HTTP reconnues par le serveur factice, quelle que soit la méthode. Une requête HEAD qui reçoit une réponse 501 compte pour une requête. |

Pour les E/S, chaque répétition bénéficie de deux invocations supplémentaires par version. `strace -f -c -e trace=%file` compte les appels prenant un chemin, y compris les tentatives en échec. Un second passage avec `strace -f -y` identifie le fichier visé par les lectures, écritures, fermetures, recherches de position, synchronisations, troncatures, lectures de répertoire et appels `fstat`. Les transferts par `copy_file_range`, `sendfile` et `splice` comptent une fois dès qu’au moins un des deux descripteurs est associé à un chemin absolu. Les opérations sur un seul descripteur suivent le même critère. Les deux comptes sont additionnés. Cette méthode permet de distinguer, par exemple, une lecture de fichier et une lecture sur socket. Elle inclut les accès du runtime et ceux aux périphériques nommés. La mesure exclut les accès mémoire après `mmap` et les écritures de console, que le banc capture par des tubes. Le nombre d’appels ne donne ni les octets transférés ni les accès physiques au disque. En l’absence de `strace` ou de permission de traçage, les E/S sont indisponibles et les autres métriques restent exploitables.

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

La commande vérifie l’identifiant, le langage et la ressource déclarés dans le frontmatter avant de modifier les fichiers. En cas de discordance, elle indique la règle concernée et interrompt la mise à jour. Elle recalcule le critère à partir des mesures et du champ `runtime`, également publié dans le rapport Markdown. Une règle sans mesure, sans version enregistrée ou avec une version hors contrat devient `non-prouvée`. Pour C#, le rapport indique le SDK et la version de .NET effectivement chargée par les deux binaires à la chauffe. L’option `--dry-run` affiche les modifications proposées. Pour utiliser des copies, passer `--resultats FICHIER --regles DOSSIER`. La suite de tests utilise ses propres programmes et écrit les rapports et règles de test dans un dossier temporaire.
