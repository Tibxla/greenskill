# GreenSkill sur le code de trois autres équipes

Que vaut un constat du plugin quand l’équipe n’a choisi ni le code ni la structure à trouver ?
Nous avons confronté les rapports de GreenSkill 1.0.0 aux sources de trois dépôts publics de la Nuit de l’Info 2026.
Sur quatre constats du catalogue, un est confirmé et trois sont discutables, soit 0 % de faux positifs stricts (0/4). Hors catalogue, une des quinze pistes est un faux positif (6,7 %).
La relecture a aussi trouvé un rendu intégral que le plugin avait manqué.

## Protocole et périmètre

Les trois projets ont été retenus pour leur code applicatif TypeScript ou Python et leur appartenance à d’autres équipes de la Nuit.
Le script a cloné chaque dépôt dans un bac hors de GreenSkill. Claude Code 2.1.336 disposait d’un répertoire utilisateur et d’une configuration neufs.
L’installation venait de GitHub, avec les commandes suivantes.

```sh
claude plugin marketplace add Tibxla/greenskill
claude plugin install greenskill@greenskill
claude plugin list
```

La dernière commande indiquait la version 1.0.0 installée pour l’utilisateur. Voici l’appel utilisé depuis la racine de chaque clone lors de la campagne publiée.
La séquence Unicode du `printf` restitue le caractère de ponctuation de la consigne enregistrée.

```bash
consigne=$(printf '%s \u2014 %s' '/greenskill:greenskill-analyser .' 'analyse en lecture seule tout le code applicatif de ce dépôt (sources, hors dépendances, fichiers générés et tests). Rends le tableau des constats classés par impact, les faux positifs écartés et les pistes hors catalogue.')
claude -p "$consigne" --allowedTools "Read Glob Grep Skill" \
  --permission-mode dontAsk --output-format text
```

Le skill pouvait lire, lister et rechercher avec Read, Glob, Grep et Skill. Bash lui était refusé.
Il n’a exécuté ni application, ni test, ni mesure. Aucune PR ni issue n’a été ouverte chez ces équipes. [Script du protocole](../../scripts/analyser-code-inconnu.sh)

La vérification des quatre clones, Cockpit Namib compris, a confirmé l’absence de réglages de projet Claude Code, de hooks de projet et de fichier `.mcp.json`. Seul Archive 2046 contenait des skills dans `.claude/skills/`. Les analyses publiées n’ont donc été exposées à aucun hook ni serveur MCP configuré par ces dépôts.
Pour les campagnes suivantes, le script retire du clone les répertoires `.claude/` et les fichiers `.mcp.json`, `CLAUDE.md` et `AGENTS.md` avant l’analyse, puis passe `--setting-sources user` à `claude -p`.

| Dépôt et sources au commit analysé | Commit | Langage | Périmètre du rapport, lignes physiques approximatives |
|---|---|---|---|
| [Koudous13/archive-2046-ndi2026](https://github.com/Koudous13/archive-2046-ndi2026/tree/813d36d2065959214c568052a27cacecac7c7a5b) | `813d36d` | TypeScript et TSX | 3 472 lignes, 21 fichiers de `src/` hors déclarations de `types.ts`, plus `next.config.ts` |
| [ghassenellili/ndi-2026-toyota-tps](https://github.com/ghassenellili/ndi-2026-toyota-tps/tree/eab6c196bf73961b02cb794dc1300b6c4559887c) | `eab6c19` | TypeScript | 1 129 lignes, les 14 fichiers de `src/` |
| [localhost-nuitinfo26/nuitinfo26-g3-s5](https://github.com/localhost-nuitinfo26/nuitinfo26-g3-s5/tree/cd99832fd09677d4f3339111fa40359f65657aab) | `cd99832` | Python et JavaScript | 986 lignes dans neuf modules Python, plus les 395 lignes de `backend/static/app.js` |

Les lignes comprennent commentaires et blancs. Les données, dépendances, fichiers générés et tests sont hors décompte.
Le HEAD de notre propre code cible a suivi le même protocole et fait l’objet d’un bilan distinct. [Application à Cockpit Namib](../application-cockpit.md#nouvelle-analyse-du-head-198f26f)

## Comment lire les verdicts

Nous avons vérifié les commits, ouvert chaque emplacement, suivi ses appelants et confronté les corrections aux conditions de chaque fiche.
Pour chercher les oublis, nous avons recherché les motifs des 13 fiches TypeScript dans les sources TS, TSX et JS, et ceux des huit fiches Python dans le backend.
La lecture autour des résultats permet par exemple de distinguer deux commandes Redis de deux requêtes HTTP, ou un minuteur local d’une interrogation du réseau. [Catalogue TypeScript](../../plugins/greenskill/skills/greenskill-analyser/regles/typescript/) · [Catalogue Python](../../plugins/greenskill/skills/greenskill-analyser/regles/python/)

- Un **vrai positif** désigne un travail répété dont la correction préserve le résultat dans les conditions précisées.
- Un **faux positif** annonce un coût que le code contredit ou propose une correction qui rompt le contrat de l’application.
- Un constat reste **discutable** si la structure existe mais que son coût est surestimé ou minime dans l’usage examiné, ou si l’équivalence dépend d’une condition non établie.

## Archive 2046

### Constats du catalogue

Les trois lignes portent la règle `ts-requete-identique`. Les lectures passent par `src/lib/store.ts:66` si Upstash est configuré, avec repli en mémoire en cas d’échec.
Chaque ligne du rapport reçoit un verdict, même quand deux lignes décrivent une partie du même appel.

| Emplacement | Verdict | Vérification |
|---|---|---|
| `src/lib/groq.ts:90`, `:92`, `:96`, `:149` | Discutable | La dernière lecture est évitable quand des fiches pertinentes sont déjà disponibles, mais figer toutes les lectures séquentielles peut masquer un ajout concurrent ou prolonger un repli transitoire en mémoire. |
| `src/app/page.tsx:8`, `src/lib/audit-service.ts:98` | Discutable | Les deux GET lisent la même clé. Le client Upstash les regroupe en une seule requête HTTP. Partager la lecture éviterait seulement la seconde commande Redis et sa réponse. |
| `src/lib/museum-service.ts:95` et `:101` | Discutable | Si la recherche donne moins de trois candidats, la visite relit effectivement les fiches et enrichit une copie filtrée, mais réutiliser la première lecture change les fiches disponibles si le stockage s’est rétabli ou a changé entre-temps. |

Le client Redis est créé sans option de regroupement particulière (`src/lib/store.ts:46`), en version 1.41.1 (`package-lock.json:1757`). Upstash regroupe par défaut les commandes concurrentes et expédie séparément les commandes attendues successivement. [Regroupement automatique Upstash](https://upstash.com/docs/redis/sdks/ts/pipelining/auto-pipeline)
Les 16 fiches initiales comptent au moins trois œuvres dans chacune des quatre salles (`src/data/exhibits.json`). Après le repli par salle, le test « moins de trois » échoue.
Le maximum par question sur la branche Groq est donc de quatre lectures de fiches, au lieu des cinq annoncées. La troisième ligne couvre également l’appel MCP de `src/app/api/mcp/route.ts:124`.

### Pistes hors catalogue

| Emplacement | Verdict | Vérification |
|---|---|---|
| `src/lib/groq.ts:174` | Discutable | Les deux exemples ordinaires peuvent chacun solliciter Groq si le mode IA est actif, mais cacher la réponse fige un texte généré à température 0,2 et change les statistiques d’appels affichées. |
| `src/app/page.tsx:5` | Discutable | Le rendu dynamique relit bien les données à chaque visite, mais une invalidation doit rendre immédiatement visibles les contributions MCP et les décisions d’audit, y compris après un repli temporaire en mémoire. |
| `src/lib/groq.ts:87` à `:102` | Vrai positif | Le refus renvoie une réponse fixe sans citation et peut précéder jusqu’à trois lectures de fiches en conservant la mise à jour des compteurs. |
| `src/lib/store.ts:128` à `:149` | Discutable | Les trois GET ou INCR sont attendus successivement, mais un lot peut exécuter des incréments après la première erreur alors que le chemin actuel passe immédiatement au repli en mémoire. |
| `src/app/api/mcp/route.ts:48`, `:96`, `:126`, `:179` | Discutable | L’indentation ajoute bien des octets au texte MCP et peut être réduite en gardant les valeurs JSON, mais retirer le champ `story` enlèverait une donnée accessible au client et le coût en jetons dépend du lecteur. |
| `src/lib/store.ts:79` à `:81`, `:107` à `:111` | Discutable | La réécriture du tableau peut perdre un ajout concurrent, mais deux commandes de liste seules ne migrent ni les clés JSON existantes ni les lecteurs, et doivent préserver l’ordre des fiches et le journal renvoyé. |
| `src/components/DataDetectiveDrawer.tsx:113` et `:125`, `src/components/MuseumHome.tsx:321` | Vrai positif | Un nouveau rendu du parent recrée le rappel de fermeture et relance le GET pendant l’ouverture du tiroir. Séparer le chargement du rappel garde la lecture fraîche à chaque ouverture. |
| `src/components/CasseSiteCanvas.tsx:139` et `:164` | Vrai positif | Pendant le jeu, chaque image redessine le même quadrillage et recalcule le même extrait pour chaque brique vivante. Les préparer pour les dimensions du fond et les données de chaque brique conserve le dessin. |

### Exclusions et oublis

- **Rendu intégral oublié.** Dans `src/components/CopilotWidget.tsx:278`, chaque frappe modifie l’état du composant. La ligne 215 reconstruit alors les éléments React de tout l’historique, de longueur non bornée. Les clés permettent de réutiliser les nœuds DOM, mais la construction du JSX se répète. Isoler la liste pour réutiliser son rendu tant que les messages sont identiques relève de `ts-liste-rendue-en-entier`.
- **Mauvais classement.** Le GET du tiroir, repéré hors catalogue, relève de `ts-requete-identique` entre deux rendus du parent sans changement des données. Le GET à l’ouverture assure la fraîcheur des décisions.
- **Recherches et rendus écartés.** Les quatre recherches mémorisées dans `MuseumHome.tsx:53` portent sur au plus 31 fiches, les collisions de `CasseSiteCanvas.tsx:335` et `:387` sur 12 briques. La recherche d’une anomalie (`audit-service.ts:33`) est isolée et `museum-service.ts:76` cherche une sous-chaîne. Un filtre peut changer toute la grille du musée (`MuseumHome.tsx:272`). L’ouverture d’une fiche à la ligne 278 refait aussi le JSX de la grille sans changer le filtre, mais sur 31 fiches au plus.
- **Copies et caches.** Les ajouts de messages (`CopilotWidget.tsx:80` et `:94`) publient un nouvel état React. Les tableaux du stockage sont bornés à 15 ou 30 entrées (`store.ts:80` et `:109`). Le cache des textes normalisés est déjà borné (`museum-service.ts:45` à `:56`).
- **Cycle de vie et autres règles.** Les écouteurs sont retirés dans `CopilotWidget.tsx:53` et `:63`, `ExhibitModal.tsx:19`, `DataDetectiveDrawer.tsx:123` et `CasseSiteCanvas.tsx:258` à `:263`. Ce dernier libère aussi son minuteur, son contexte audio et l’animation. La boucle graphique ne lit pas le réseau. Les motifs sont littéraux, le JSON de `src/app/mcp/page.tsx:57` est formaté une fois par clic et les données locales sont importées. Les trois GET de compteurs à `store.ts:161` sont déjà groupés.

## Toyota TPS

### Constats du catalogue

| Rapport | Vérification |
|---|---|
| Aucun constat | Le point d’entrée de démonstration effectue une inspection. La recherche des 13 motifs dans les 14 fichiers n’a livré qu’une réserve sur les entrées acceptées par la bibliothèque. |

### Pistes hors catalogue

| Emplacement | Verdict | Vérification |
|---|---|---|
| `src/interface/andon-controller.ts:33`, `src/services/kaizen-inspection.service.ts:66` | Vrai positif | Réutiliser le contrôleur pour n inspections d’une ligne entraîne des parcours cumulés quadratiques. Des agrégats tenus à chaque sauvegarde peuvent fournir la même synthèse tout en conservant les rapports, sans bénéfice attendu pour la démonstration à une inspection. |
| `src/services/in-memory-inspection.repository.ts:19` | Faux positif | Les rapports s’accumulent bien, mais les purger ou ne garder que les agrégats prive `findAll` et `findByLine` de résultats attendus, dont deux inspections de la même ligne dans `tests/services/in-memory-inspection.repository.test.ts:49`. |
| `src/services/museum/museum-curator.service.ts:123` et `:143`, `src/domain/museum/guided-tour.ts:99` | Discutable | Le parcours trie deux fois par année et identifiant. Transmettre les œuvres directement au constructeur de visite conserverait son tri public, pour seulement cinq œuvres par défaut. |

Le rapport ajoute deux observations sans conseiller de correction. Nous les avons vérifiées séparément.

| Observation | Verdict | Vérification |
|---|---|---|
| `src/domain/quality-gate.ts:157`, `src/services/kaizen-inspection.service.ts:45` | Discutable | Trois seuils déjà contrôlés à la construction sont revérifiés, mais la fonction est publique et le service conserve la référence aux seuils injectés. |
| `src/domain/quality-gate.ts:173` à `:180` | Discutable | Les mêmes deux chaînes sont nettoyées pour le rapport et pour les métriques imbriquées. Réutiliser les valeurs éviterait deux petits appels à `trim`. |

### Exclusions et oublis

- **Limite de l’exclusion des petites listes.** Dans `src/domain/museum/guided-tour.ts:36` et `:56`, le filtre répète `includes` pour chaque œuvre. Les cinq salles et les quatre dispositifs possibles bornent les **valeurs distinctes**. Les tableaux de préférences publics aux lignes 12 et 15 acceptent les doublons et peuvent être longs.
- Pour une collection importante et des préférences longues, `ts-recherche-lineaire-en-boucle` mérite donc un constat conditionnel. Les exemples livrés justifient le rejet sur leur propre charge.
- `src/services/museum/museum-analytics.service.ts:26` à `:27` fait quatre tests par œuvre. Le parcours ordinaire déduplique ses dispositifs à `src/domain/museum/exhibit.ts:94`. Un appel direct avec des œuvres non normalisées n’a pas cette borne.
- Les recherches sur les copies, le JSON, les expressions régulières, les fichiers, le réseau et le cycle de vie du DOM n’ont donné aucun autre oubli du catalogue. Le calcul de synthèse doit retrouver tous les rapports de la ligne, ce qu’un simple test de présence ne procure pas.

## Nuitinfo26 G3 S5

### Constats du catalogue

| Règle et emplacement | Verdict | Vérification |
|---|---|---|
| `ts-liste-rendue-en-entier`, `backend/static/app.js:210` et `:362` | Vrai positif | Après le PATCH réussi, un seul état de lecture change et toute la boîte est reconstruite. Remplacer la ligne par identifiant de notification conserve l’ordre et l’échappement, à condition d’actualiser le compteur et son libellé accessible puis de remettre le focus sur « Voir le dossier » dans cette ligne. |

### Pistes hors catalogue

| Emplacement | Verdict | Vérification |
|---|---|---|
| `backend/static/app.js:145`, `:282`, `:355` | Discutable | Boîte masquée, charger toutes les pages filtrées par `unread=true` suffit au badge exact (`backend/routes.py:204`, `app.js:207`). L’ouverture recharge tout l’historique (`app.js:357`). Remplacer aussi la chronologie du dossier par la seule réponse du POST ferait perdre le journal complet et les actions en attente (`backend/routes.py:140`). |
| `backend/workflow_engine.py:39`, `:185`, `:188` | Vrai positif | Chaque rappel dû refait la requête SQL des agents IT actifs. Sur le même état transactionnel, la charger au premier rappel conserve les destinataires, sans requête à vide ni changement du manager propre à chaque dossier. |
| `backend/static/app.js:167`, `:202`, `:210` | Vrai positif | Les deux listes reconstruisent le même formateur de dates par ligne. Le réutiliser pour la langue et le fuseau courants conserve le texte affiché. |
| `backend/workflow_engine.py:66` à `:94` | Vrai positif | Chaque destinataire déclenche la construction de quatorze messages et deux appels de formatage de date. Sélectionner d’abord l’événement et la langue permet de ne produire que le message enregistré. |

Pour exactement 1 000 notifications, `backend/static/app.js:80` à `:83` demande cinq pages pleines de 200 **puis une sixième, vide**. Le rapport en comptait cinq. Les requêtes d’utilisateurs et de chronologie s’y ajoutent.

### Exclusions et oublis

- **Calcul pur écarté trop vite.** Dans `backend/workflow_engine.py:63` et `:68`, le cache de `ZoneInfo` dispense de reconstruire le fuseau. La conversion et le formatage de la même date se répètent toutefois si plusieurs destinataires partagent ce fuseau. `py-calcul-pur-repete` s’applique alors avec un cache limité à un appel de `notify`, partagé entre ses destinataires pour les dates effectivement utilisées. La fréquence reste inconnue.
- **Rendu hors catalogue oublié.** À la connexion, `backend/static/app.js:147` et `:304` construisent toute la boîte pendant l’affichage du tableau de bord. Son ouverture à la ligne 357 recharge les données et la reconstruit. Le badge des non-lues doit rester à jour même lorsque la liste est cachée.
- **Affichage et recherches.** Les filtres et le tri (`app.js:180` à `:184`) ou la langue (`:18` à `:33`) peuvent modifier toutes les lignes. Les tests de statut portent sur deux ou trois constantes (`:154` à `:201`). Les recherches à `:194` et `:360` ne sont pas imbriquées. À `:360` et `:361`, le même identifiant est néanmoins recherché deux fois.
- **Réseau et navigateur.** La pagination s’arrête d’après la dernière réponse et l’API limite la taille à 200 (`backend/schemas.py:57`). Après une écriture ou une demande explicite, la fraîcheur justifie une relecture. Le minuteur de session (`app.js:388`) ne fait aucun appel réseau. Les écouteurs aux lignes 222, 309 à 325 et 376 à 387 vivent avec la page, et les expressions régulières aux lignes 5 et 184 sont littérales.
- **Backend.** Les appartenances de `backend/routes.py:20`, `:41` et `:55` portent sur des ensembles. `backend/seed.py:17` à `:67` initialise une base vide et écrit son fichier une fois. Les appels à `db.flush()` concernent la base. Aucun autre motif confirmé de lecture de lignes, requêtes HTTP unitaires, concaténation en boucle, somme intermédiaire, décodage JSON répété ou E/S fichier côté navigateur.

## Taux de faux positifs et limites

Chaque ligne d’origine compte une fois dans sa catégorie. Les exclusions, les oublis trouvés à la main et Cockpit Namib restent hors dénominateur.
Ici, le « taux de faux positifs » désigne la part des signalements émis qui sont faux. Les cas discutables figurent au dénominateur et n’entrent ni dans les faux positifs stricts ni dans les vrais positifs.

| Signalements des trois équipes | Vrais positifs | Faux positifs | Discutables | Part de faux positifs |
|---|---:|---:|---:|---:|
| Constats du catalogue (3 + 0 + 1) | 1 | 0 | 3 | 0/4 = 0 % |
| Pistes hors catalogue présentées comme telles (8 + 3 + 4) | 7 | 1 | 7 | 1/15 = 6,7 % |
| Hors catalogue en incluant aussi les deux remarques sans action de Toyota | 7 | 1 | 9 | 1/17 = 5,9 % |

L’unité de compte est la ligne du rapport. Les deux constats imbriqués du copilote peuvent donc désigner une même lecture et leurs gains éventuels ne s’additionnent pas.
Ces proportions décrivent trois dépôts, avec un seul passage valide par dépôt. La vérification est statique. Aucun gain n’a été mesuré sur ces trois dépôts. Les fréquences d’appel et les volumes en production restent inconnus.

### Pourquoi qualifier le nom du skill

Sur Archive 2046, un premier essai avec `/greenskill-analyser` a activé le skill du projet, installé dans `.claude/skills/greenskill-analyser/SKILL.md`.
Ses identifiants tels que `GS-NET-01` appartiennent à l’autre équipe. Ce rapport a été écarté en entier, y compris les observations qui ressemblent aux nôtres.
Le passage retenu utilise `/greenskill:greenskill-analyser` et cite les fiches `ts-…` de notre plugin. [Skill homonyme au commit examiné](https://github.com/Koudous13/archive-2046-ndi2026/blob/813d36d2065959214c568052a27cacecac7c7a5b/.claude/skills/greenskill-analyser/SKILL.md)
