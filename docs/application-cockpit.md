# Application de GreenSkill à Cockpit Namib

Trois PR ont été fusionnées dans Cockpit Namib, le code cible du sujet national.
Elles portent sur deux gains mesurés. Lors d’une mise à jour qui modifie le manifeste
Vite, le précache passe de **7 à 3 requêtes**. Sur une heure simulée au QG,
le temps CPU moyen passe de **1 151,5 à 409,0 ms** pour les mêmes états affichés.
Une nouvelle analyse au commit `198f26f` repère un autre décodage évitable dans
les journaux du QG. Son gain sur ce commit reste à mesurer.

Deux corrections ont été abandonnées. Réutiliser un journal déjà décodé pouvait
effacer l’accusé de réception d’un autre onglet. Espacer les requêtes météo pouvait
retarder une alerte d’orage. Dans les deux cas, le banc d’essai reproduisait
un gain, mais la revue adverse a trouvé une situation où le comportement changeait.

## Du diagnostic à la fusion

Sur le `main` antérieur au raccordement de l’interface, Claude Code a exécuté
`/greenskill-analyser` en lecture seule avec le plugin GreenSkill via `claude -p`.
Le code de la liaison contenait déjà un décodage répété. L’interface n’appelait
pas encore ce code. Le skill a écarté le constat à ce stade et repéré, hors
catalogue, les fichiers inchangés que le service worker retéléchargeait.

L’analyse a été reprise sur le tag `v1-sans-greenskill` (commit `7d1677b`),
avec l’interface raccordée. Elle portait sur les sources hors tests, le service
worker et les scripts de construction. Les 13 règles TypeScript ont servi au tri.
Le catalogue ne couvrait ni le CSS, ni le HTML, ni le script Bash de vérification.
Le seul constat du catalogue concernait la liaison, avec un impact estimé faible.

Pour chaque piste retenue, l’équipe a défini le résultat que le code cible devait
préserver, par exemple le contenu du cache publié ou l’heure d’une alerte.
Les mesures initiales ont comparé le tag et la correction sur sept répétitions
après chauffe. La reproduction publiée du précache exécute les workers du tag
et des deux PR sur cinq répétitions alternées. La revue adverse a cherché les situations
absentes de ce scénario, notamment une écriture concurrente ou une reconnexion
entre deux battements. Les corrections retenues ont fait l’objet de PR avec leur
gain mesuré. Les résultats et les commandes figurent dans les [dossiers de mesure](../mesures/).

## Corrections et gains mesurés

| Correction et PR | Ressource et scénario | Tag → variante | Gain mesuré | Décision |
|---|---|---:|---|---|
| Précache incrémental, [PR nº 13](https://github.com/Tibxla/cockpit-namib/pull/13) | Réseau, manifeste modifié | 7 → 3 requêtes | 57,1 %, soit 17 532 octets évités avant compression | Fusionnée |
| Réparation du cache actif, [PR nº 18](https://github.com/Tibxla/cockpit-namib/pull/18) | Réseau, même mise à jour | 7 → 3 requêtes | Gain du précache conservé | Fusionnée |
| Décodage de la veille au QG, [PR nº 19](https://github.com/Tibxla/cockpit-namib/pull/19) | CPU, une heure de veille simulée | 1 151,5 → 409,0 ms | 64,5 % | Fusionnée |
| Journal de liaison | CPU, 1 536 émissions | 587,54 → 464,05 ms | 21,02 % sur ce scénario | Abandonnée, aucune PR |
| Relance météo | Réseau, coupure signalée par le navigateur | 124 → 4 tentatives | 96,77 % sur ce scénario | Abandonnée, aucune PR |

### Précache et accès hors ligne

À l’installation, le service worker cherche dans les anciens caches une réponse
dont l’URL, le type MIME et l’empreinte SHA-256 conviennent. Il télécharge les
fichiers qui manquent. Quand seuls l’accueil et le bundle changent, le compteur
passe de 7 à 2 requêtes, soit 17 717 octets évités avant compression. Quand le
manifeste Vite change aussi, il faut la troisième requête du tableau. Les deux
stratégies produisent le même cache final. [Mesure du précache](../mesures/sw-precache/README.md)

Après la PR nº 13, le relecteur de l’autre équipe a signalé qu’une réinstallation
de la même version pouvait supprimer le cache actif en cas d’échec. La PR nº 18
prépare les réparations multiples dans un cache distinct et ne publie sa référence
qu’une fois le cache complet. Si la publication échoue, la référence et le contenu du cache actif
restent ceux d’avant la tentative. Dans le test de quota, il contient seulement
`index.html`. La réouverture hors ligne exige que toutes les ressources de
l’écran demandé soient déjà présentes. [Signalement nº 16](https://github.com/Tibxla/cockpit-namib/issues/16)

### Minuteur de veille au QG

Deux revues adverses ont conduit à écarter la suspension du minuteur en onglet
masqué. Un silence réel pouvait passer inaperçu si le contact reprenait avant
le retour de l’opérateur. À l’inverse, la rotation du journal pouvait faire croire
à un silence après une longue suspension malgré des contacts réguliers.

La PR nº 19 conserve le contrôle toutes les cinq secondes. Le QG relit le texte de
la sauvegarde et réutilise la valeur de `debut` tant que le texte reste identique.
Sur une heure avec une sauvegarde pleine, ouverture comprise, les décodages
passent de 721 à 61. Les 720 états successifs du QG ont la même empreinte dans
les deux versions. [Mesure du minuteur](../mesures/minuteur-qg/README.md)

Les vérifications des PR nº 13, nº 18 et nº 19 ont réussi avec respectivement
343, 349 et 358 tests Vitest, le contrôle TypeScript, la construction de production
et les 23 parcours Playwright. Les déploiements Pages ont réussi. À la fusion de
la nº 13, le critère C6 restait ouvert. La PR nº 14 a livré le README du jury et
neuf captures à 19 h 49. Le premier « GOAL ATTEINT » consigné date de 19 h 52.
[Journal de passation](../JOURNAL.md) · [Capture et README du jury, PR nº 14](https://github.com/Tibxla/cockpit-namib/pull/14)

## Faux positifs écartés au tag

| Structure examinée | Motif du classement |
|---|---|
| Interrogation météo en onglet masqué | Les bulletins déclenchent des alertes sonores et vibrantes et règlent la cadence des contrôles de vigilance en arrière-plan. |
| Recherches linéaires | Les listes de protocoles, de choix ou d’articles sont courtes et bornées. La liaison teste un message à la fois. |
| Recopie d’accumulateur | Les réductions calculent des nombres. Les ajouts par copie dans la veille portent sur des historiques bornés. |
| Copies profondes dans la liaison | Les copies protègent le journal interne des modifications que pourraient faire les appelants. |
| Rendu de listes entières | Les écrans vérifient déjà la signature avant de reconstruire une zone et les listes affichées restent courtes. |
| Expressions régulières | Les motifs sont littéraux. Le code ne construit pas d’expression dynamique à chaque passage. |
| Écouteurs après démontage | Les écrans retirent leurs écouteurs au démontage. Les écouteurs globaux servent pendant toute la session. |
| Requêtes identiques ou en boucle | La mission partage la requête météo en cours et le service worker consulte d’abord le cache. |
| Lecture de fichiers entiers ou répétée | Le script de construction lit chaque fichier une fois. Le dossier produit est plafonné à 500 Kio. |
| Autres décodages JSON | Les check-lists relisent le stockage avant écriture pour tenir compte des autres onglets. La météo décode une fois par cycle et le navigateur une fois par message. |

## Corrections abandonnées après revue

**Journal de liaison.** Dans `liaison.ts`, la règle prouvée `ts-json-parse-repete`
suggérait de transmettre à `save` les journaux décodés pour calculer la séquence.
La revue a reproduit la baisse du temps CPU (19,9 %) et montré à quoi servait la
seconde lecture. Si un autre onglet enregistre un accusé entre les deux lectures,
réécrire la copie ancienne efface cet accusé. Une erreur de lecture transitoire
change aussi la décision d’écrire et le signalement de l’erreur. Après la rotation
du journal, une alerte acquittée peut alors réapparaître. [Mesure de la liaison](../mesures/json-liaison/README.md)

La fiche demande désormais de conserver la relecture avant écriture lorsque le
stockage est partagé ou que l’échec de la lecture commande le signalement d’une
erreur. La mémorisation pratiquée au QG respecte cette condition de fraîcheur.
[Règle de décodage JSON](../plugins/greenskill/skills/greenskill-analyser/regles/typescript/ts-json-parse-repete.md)

**Relance météo.** Les deux premières revues de cette piste hors catalogue ont
mis en évidence un retard d’alerte en onglet masqué avec l’espacement exponentiel,
puis une veille qui cessait de relancer le service après une actualisation réussie.
La variante minimale évitait les requêtes quand le navigateur se déclarait hors
ligne. Le banc d’essai comptait 120 tentatives évitées sur une coupure signalée,
et 125 tentatives dans chaque version lorsque seul le service météo tombait en panne.

La troisième revue a décalé la reconnexion juste avant la relève prévue.
Un bulletin calme reçu à 119 s repoussait l’alerte d’orage de 120 s à 1 020 s.
Une requête encore en vol pouvait aussi bloquer la relève. La revue a également
relevé des écarts lors d’une actualisation avec le stockage plein et à l’arrêt de
la mission. Ces cas ont motivé l’abandon. [Mesure et conditions de reprise](../mesures/relance-meteo/README.md)

## Portée des résultats

Les mesures proviennent de scénarios simulés sous Node avec stockage en mémoire.
Les parcours Playwright vérifient le comportement dans Chromium. Le temps CPU,
le coût de lecture du stockage et le trafic radio sur téléphone restent à mesurer
en navigateur sur appareil. Pour le précache, les octets correspondent aux tailles
des fichiers repris, hors compression et en-têtes. Pour la météo, une tentative
peut échouer avant toute transmission radio.

Le banc d’essai mesure des ressources. L’énergie est seulement estimée selon la
méthode du projet. Ces essais ne quantifient pas l’autonomie gagnée sur batterie.
[ADR 0002 sur l’énergie estimée](adr/0002-energie-estimee.md)

Sur le tag initial du code cible, la seule règle du catalogue ayant donné un constat a conduit
à préciser quand conserver une relecture. Les gains intégrés viennent des pistes
hors catalogue repérées par le skill et mesurées sur le précache et la veille du QG.

## Cas limites connus

Une dernière revue adverse en lecture seule du précache incrémental, faite après la fusion des PR nº 13 et nº 18, a reproduit en mémoire trois cas limites : une ancienne variante `Vary` qui resterait servie après réparation, un pointeur de publication perdu avant l’activation, et un accueil en cache marqué `Content-Disposition: attachment`. GitHub Pages ne sert ni ces en-têtes ni de cache amputé d’une seule entrée, donc le risque pratique est faible. Ces cas ne sont pas corrigés cette nuit : quatre tours de revue sur le même fichier faisaient chacun apparaître de nouveaux cas, et une nouvelle correction sans test navigateur dédié risquait d’en ajouter. Ils sont consignés dans l’[issue nº 20](https://github.com/Tibxla/cockpit-namib/issues/20) du code cible, avec un test de régression à écrire pour chacun.

## Nouvelle analyse du HEAD (198f26f)

Le plugin 1.0.0 installé depuis GitHub a relu les sources TypeScript de l’interface et du domaine, le service worker et le précache, avec la commande qualifiée. Les verdicts ci-dessous viennent de la lecture du commit analysé. Les gains mesurés plus haut appartiennent aux variantes déjà évaluées. [Code examiné](https://github.com/Tibxla/cockpit-namib/tree/198f26f22ffa1ed10a2110bff904522f1a7efec0) · [Protocole de lecture seule](preuves/code-inconnu.md)

### Constats du catalogue

| Règle et emplacement | Verdict | Vérification |
|---|---|---|
| `ts-json-parse-repete`, `src/domaine/teleassistance/liaison.ts:40` | Vrai positif | Toutes les 5 s, `src/ui/qg.ts:39` et `:53` font relire les deux clés du journal. Un texte présent et inchangé est décodé et validé de nouveau. On peut réutiliser les lignes validées par rôle après chaque lecture réussie du même texte. |

`liaison.ts:46` recompose le journal, `:54` copie les entrées avant ajout et `:95` renvoie une copie profonde au lecteur public. Le cache proposé doit rester privé, distinguer absence et erreur de lecture et conserver les relectures de `save` aux lignes 53 et 64. Ces précautions répondent au défaut qui avait fait abandonner la première correction du journal. La PR nº 19 applique déjà la comparaison des textes à une autre clé, celle du début de veille dans `src/ui/veille.ts:39`. [Mesure de la liaison](../mesures/json-liaison/README.md) · [PR nº 19](https://github.com/Tibxla/cockpit-namib/pull/19)

### Pistes hors catalogue

| Piste et emplacement | Verdict | Vérification |
|---|---|---|
| Sauvegarde de la vigilance, `src/ui/veille.ts:118`, `:173`, `:174` | Discutable | Chaque évaluation écrit la sauvegarde, même sans mouvement, puis la réécrit si aucune sollicitation n’est active. Les centaines de Ko évoquées supposent un accéléromètre actif et des échantillons rapprochés sur les cinq minutes de chacune des 20 évaluations conservées. Après un contact ou une annulation, `src/domaine/teleassistance/vigilance.ts:79` à `:83` recalcule la criticité sur une partie de ces intervalles. Réduire les intervalles persistés doit préserver cette décision après rechargement. |
| Suspension du minuteur du QG, `src/ui/qg.ts:53` | Faux positif pour la suspension proposée | La copie et les tris toutes les 5 s sont réels (`liaison.ts:95` et `:124`, `src/ui/logique.ts:135` et `:145`). Un silence de plus de quinze minutes peut commencer et finir pendant la suspension. La revue de la PR nº 19 a déjà établi ce changement observable. [Mesure du minuteur](../mesures/minuteur-qg/README.md) |
| Conseil de départ et signature météo, `src/ui/ecrans/cockpit.ts:134` et `:173` | Discutable | Le dessin recalcule le conseil et sérialise la météo. `src/domaine/cockpit/depart.ts:26` à `:31` réévalue les alertes pour chaque heure future admissible si le bulletin est frais. Un cache à la minute peut franchir un seuil de péremption météo ou physiologique entre deux dessins de la même minute. |
| Formateurs de nombres et d’heures, `src/ui/format.ts:16` et `:26` | Vrai positif | Chaque appel construit un formateur pour les mêmes options, y compris au rendu d’un ordre au QG. La réutilisation par nombre de décimales ou par fuseau effectif garde le format français et permet de tenir compte d’un changement de fuseau du téléphone. |
| Écriture du registre d’alertes, `src/ui/mission.ts:89` | Vrai positif | Chaque relevé appelle `evaluer` puis sérialise le registre et avertit les abonnés, même pour deux registres vides successifs. Une écriture évitable suppose un contenu persistant déjà identique. Un échec de sauvegarde doit laisser possible la tentative suivante. |
| Barres et comptes à rebours, `src/ui/main.ts:173` et `:196` | Discutable | Le minuteur demande un passage par seconde même page masquée. `texte` compare le contenu, mais les propriétés `hidden` sont aussi affectées. L’enjeu paraît faible et le retour à l’écran doit montrer le temps restant exact. |

Le rapport écarte à juste titre les téléchargements de fichiers statiques manquants. `public/cache.js:67` à `:91` réutilise les réponses vérifiées, puis `:94` à `:109` distingue la réparation simple de la publication d’un cache complet. Ce sont les travaux des PR nº 13 et nº 18. La météo continue de partager la requête en vol et d’alimenter les alertes en arrière-plan (`src/ui/mission.ts:59` et `:119`). Les motifs de l’abandon de la relance espacée restent applicables. [PR nº 13](https://github.com/Tibxla/cockpit-namib/pull/13) · [PR nº 18](https://github.com/Tibxla/cockpit-namib/pull/18) · [Essai de relance météo](../mesures/relance-meteo/README.md)
