# Comment GreenSkill établit un gain mesuré

Une règle du catalogue porte sur une ressource et un langage. Son statut indique
si le banc d’essai a établi un gain sur son cas piégé. Pour chiffrer l’effet
d’une correction dans un autre projet, il faut mesurer la charge de ce projet.

## Du référentiel à la règle

GreenIT propose des pistes comme regrouper les requêtes ou réutiliser un calcul.
Le RGESN aide à délimiter le parcours à examiner, par exemple le chargement d’un écran.
Les fiches de creedengo (ex-ecoCode) décrivent des structures de code propres à un langage.
La documentation du moteur précise ce qu’il fait déjà et les comportements à préserver.
Le catalogue cite ces sources pour que l’on puisse remonter du conseil à son contexte. [Sources du catalogue](sources.md)

Chaque fiche Markdown porte un identifiant unique. Son en-tête YAML contient
`id`, `langage`, `ressource`, `statut` et `sources`. La ressource vaut
`cpu`, `memoire`, `es` ou `reseau`. La fiche décrit le code à reconnaître,
explique son coût, illustre la correction et précise quand l’écarter.
Ainsi, un ensemble accélère les recherches répétées dans une liste stable de clés hachables.
Si le programme exporte aussi la liste dans l’ordre avec ses doublons, il doit la conserver.
[Fiche Python sur les recherches d’appartenance](../plugins/greenskill/skills/greenskill-analyser/regles/python/py-appartenance-liste-boucle.md)

## Construire un cas piégé

Dans `corpus/<langage>/<id>/`, les programmes autonomes `avant` et `apres` portent
l’extension du langage. Le fichier `cas.json` reprend l’identifiant, le langage et
la ressource principale. La choisir avant la campagne fixe le critère de preuve.

Les deux versions utilisent la bibliothèque standard, génèrent les mêmes données
déterministes et rendent observable le résultat du traitement. Une somme suffit
pour vérifier un comptage. Si l’ordre importe, une empreinte de la séquence
complète permet aussi de détecter une permutation. Les fichiers de travail sont
créés dans le dossier vide fourni par `BANC_DIR`. Les appels HTTP visent
uniquement le serveur factice local indiqué par `BANC_URL`. [Contrat du corpus](../banc/CONTRAT.md)

## Exécuter les deux versions

Java et C# sont compilés séparément pour chaque version, avant toute mesure.
Le banc lance la classe Java ou le binaire .NET construit. Python et Node exécutent
les sources directement. Le rapport enregistre la version du moteur employé.

Le banc effectue un tour de chauffe avant/après, puis alterne les deux versions.
Chaque invocation démarre un nouveau processus dans un nouveau dossier de travail.
La chauffe prépare les caches du système. La compilation à la volée de la JVM
ou de .NET recommence toutefois avec chaque processus.
Le banc exige une sortie standard identique octet par octet pour chaque exécution,
y compris la chauffe et les passages sous trace. Un échec ou une divergence
interrompt la comparaison. Les tests du projet vérifient les autres effets observables.

| Ressource | Ce que relève le banc |
|---|---|
| CPU | Le relevé d’usage (`rusage`) renvoyé par `os.wait4` donne les temps utilisateur et système du processus enfant. Le banc les additionne en millisecondes. |
| Mémoire | Le même relevé donne le pic de mémoire résidente (RSS) du processus en Ko. Additionner les pics de ses descendants donnerait une autre grandeur. |
| E/S | Des passages distincts sous `strace` comptent les appels système sur un chemin puis les opérations sur des descripteurs de fichiers. Le temps CPU est relevé lors des passages sans trace. |
| Réseau | Le serveur HTTP factice sur la boucle locale compte les requêtes reçues pendant l’exécution. Il peut répondre par élément ou par lot. |

Les E/S incluent les accès du moteur. Le compteur ne renseigne ni le volume en octets
ni les accès physiques au disque. Si le traçage est indisponible, la valeur est
`null` et les autres métriques restent exploitables. De même, le compteur HTTP
décrit le nombre de requêtes quel que soit le volume des réponses. [Fonctionnement du banc](../banc/README.md)

## Décider du statut et lire les compromis

Pour chaque version, le banc calcule la moyenne et l’écart type d’échantillon.
Il retient le plus grand des deux écarts types, σ, dans l’unité de la ressource.
Pour une moyenne avant strictement positive, le gain vaut
`100 × (moyenne avant − moyenne après) / moyenne avant`.

Une règle commence au statut `non-prouvée`. Pour devenir `prouvée`, elle doit
avoir été mesurée sur un moteur de la version prévue, avec au moins cinq répétitions
par version, un gain strictement positif et une baisse des moyennes supérieure à σ.
Une moyenne avant nulle laisse le gain relatif indéfini. Le rapport conserve les valeurs absolues.
La campagne publiée compte sept échantillons par métrique et par version après chauffe.
Chaque échantillon d’E/S combine les comptages de deux passages sous `strace`. [Résultats détaillés](resultats.md)

La colonne « Compromis » signale toute hausse d’une métrique secondaire qui
dépasse à la fois 5 % de sa moyenne avant correction et son propre σ.
Sous CPython 3.14.4, la concaténation locale par `+=` peut réutiliser le préfixe.
Sur le cas qui produit ses fragments à la demande, les stocker pour `join`
augmente le temps CPU et multiplie le pic mémoire par 2,99. Le statut reste
`non-prouvée` et le correcteur exige un accord explicite pour essayer cette réécriture. [ADR 0003](adr/0003-regle-prouvee-par-mesure.md) · [Mesures Python](resultats.md#python)

## Calculer l’énergie estimée

Le rapport convertit le temps CPU moyen en énergie estimée avec la formule
`temps CPU (ms) × 8,125 / 1 000`, en joules. Les 8,125 W supposés par cœur
viennent de l’enveloppe thermique de 65 W du Ryzen 7 7700 de référence, divisée
par ses huit cœurs. Cette puissance constante est une hypothèse de calcul.
La fréquence, la charge et la machine font varier la puissance réelle.
Le modèle exclut la mémoire, le stockage, le réseau et la consommation au repos.
Une baisse des requêtes se lit donc directement dans le compteur HTTP. [ADR 0002](adr/0002-energie-estimee.md) · [Calcul du banc](../banc/README.md#énergie-estimée)

## Évaluer le diagnostic avec et sans plugin

L’évaluation par ablation présente les mêmes douze cas à Claude Code avec le plugin,
puis sans lui, avec les mêmes budgets de temps et de tours. Dans les deux bras,
seul le contrôle `diagnostic` détermine le score comparatif. Il juge l’explication
du coût, la pertinence de la décision et le comportement à préserver.
Le bras sans plugin peut obtenir le score maximal en expliquant une recherche
linéaire et son compromis mémoire sans citer l’identifiant GreenSkill.

Les contrôles `with-only` sont des indicateurs distincts. Ils relèvent l’appel au skill,
l’association entre fiche, statut et décision, ou la réponse attendue à un faux positif.
Sur le cas du contrôle des accès, ils vérifient aussi l’absence d’appel aux outils
d’édition et d’écriture. Le critère du défi demande au moins onze déclenchements
sur douze et davantage de diagnostics réussis avec le plugin. Les déclenchements
et les diagnostics réussis se comptent séparément. [Protocole des évaluations](../plugins/greenskill/evals/README.md)

## Portée des résultats

La campagne porte sur une seule machine Linux. La charge concurrente, les caches
et le démarrage du moteur influencent les moyennes, surtout sur les cas courts.
Le seuil de dispersion sert à décider si le gain observé mérite le statut de preuve
sur cette charge. Il ne garantit pas la même baisse sur une autre machine.

Les cas TypeScript s’exécutent sous Node. Dans une PWA, le rendu du navigateur,
la visibilité réelle de l’onglet et les conditions du réseau influencent le coût.
Le cas de polling compare les requêtes sur une suite de changements de visibilité.
Pour connaître le gain sur le code cible, il faut rejouer le parcours concerné,
vérifier le comportement avant et après et mesurer la paire correspondante.
Additionner les pourcentages du corpus ne donnerait pas un gain pour le projet entier.
