# Sources du catalogue GreenSkill

Date de consultation des sources externes : **3 décembre 2026**.

GreenIT aide à repérer le travail évitable dans le code. Le RGESN précise à quel moment du parcours utilisateur l’évaluer. Les spécifications de creedengo décrivent les structures à rechercher dans chaque langage. La documentation des moteurs permet ensuite de vérifier si ce travail existe encore dans la version exécutée.

GreenSkill applique une correction seulement si elle préserve le comportement observable et si le banc d’essai a établi un gain stable sur le cas piégé. Une règle de statut `non-prouvée` peut donner lieu à un conseil. [ADR 0003](adr/0003-regle-prouvee-par-mesure.md) · [Contrat du banc d’essai](../banc/CONTRAT.md)

## GreenIT — Les 115 bonnes pratiques d’écoconception web

Le Collectif Conception Numérique Responsable publie la liste historique de 115 pratiques et les fiches du référentiel RWEB. Le numéro a parfois changé entre les éditions. La v5 compte 119 critères. Les deux colonnes permettent de retrouver une pratique à partir de l’ancien livre ou de sa fiche en ligne. [Liste numérotée des 115 pratiques](https://collectif.greenit.fr/ecoconception-web/115-bonnes-pratiques-eco-conception_web.html) · [Référentiel RWEB, version 5](https://rweb.greenit.fr/fr)

| N° des 115 | Fiche RWEB v5 | Travail à rechercher dans le code |
|---:|---|---|
| 16 | [0016 · Cache des données calculées](https://rweb.greenit.fr/fr/fiches/RWEB_0016-mettre-en-cache-les-donnees-calculees-souvent-utilisees) | **CPU** · Un calcul coûteux reprend les mêmes entrées. Compter les exécutions et tester l’invalidation quand une entrée change. |
| 21 | [0021 · Appels aux API HTTP](https://rweb.greenit.fr/fr/fiches/RWEB_0021-limiter-le-nombre-d-appels-aux-api-http) | **Réseau** · Deux composants redemandent une réponse encore fraîche. Vérifier la clé de cache, y compris les paramètres et les droits de l’utilisateur. |
| 25 | [0025 · Regroupement des requêtes](https://rweb.greenit.fr/fr/fiches/RWEB_0025-favoriser-le-request-collapsing) | **Réseau** · Dans une boucle sur des identifiants, tester l’appel groupé offert par le serveur. Paralléliser les appels unitaires conserve leur nombre. |
| 43 | [0044 · Modification du DOM pendant son parcours](https://rweb.greenit.fr/fr/fiches/RWEB_0044-ne-pas-faire-de-modification-du-dom-lorsquon-le-traverse) | **CPU** · Préparer les insertions avant de modifier la portion parcourue. Vérifier l’ordre des nœuds obtenus. |
| 45 | [0046 · Chargement à la demande](https://rweb.greenit.fr/fr/fiches/RWEB_0046-ne-charger-des-donneesdu-code-que-lorsqu-elles-sontil-est-necessaire) | **Réseau** · Un écran télécharge dès l’ouverture le module d’une fonction optionnelle. Mesurer aussi le parcours qui active cette fonction. |
| 51 | [0052 · Recalcul de la mise en page et rendu](https://rweb.greenit.fr/fr/fiches/RWEB_0052-reduire-au-maximum-le-repaint-appearence-et-le-reflow-layout) | **CPU** · Une boucle modifie la géométrie d’un élément puis la relit. Examiner les recalculs synchrones dans le navigateur. |
| 53 | [0054 · Réutilisation des objets JavaScript](https://rweb.greenit.fr/fr/fiches/RWEB_0054-mettre-en-cache-les-objets-souvent-accedes-en-javascript) | **CPU** · Réutiliser la référence d’un nœud recherché plusieurs fois, tant que le nœud reste celui attendu. |
| 55 | [0056 · Délégation d’événements](https://rweb.greenit.fr/fr/fiches/RWEB_0056-utiliser-la-delegation-d-evenements) | **Mémoire** · Pour une liste de lignes, tester un écouteur sur l’ancêtre commun lorsque l’événement se propage. |
| 64 | [0065 · SQL dans une boucle](https://rweb.greenit.fr/fr/fiches/RWEB_0065-eviter-d-effectuer-des-requetes-sql-a-linterieur-dune-boucle) | **Réseau** · Compter les allers-retours entre application et base distante. Une lecture groupée doit restituer l’ordre et la multiplicité demandés. |
| 65 | [0066 · Requêtes en base](https://rweb.greenit.fr/fr/fiches/RWEB_0066-optimiser-les-requetes-aux-bases-de-donnees) | **E/S** · Restreindre les lignes et colonnes lues. Examiner le plan d’exécution pour savoir si les lectures en base diminuent. |
| 86 | [0087 · Volume des journaux serveur](https://rweb.greenit.fr/fr/fiches/RWEB_0087-reduire-au-necessaire-les-logs-des-serveurs) | **E/S** · Un message de diagnostic est écrit sur disque à chaque tour. Compter les écritures à charge identique et préserver les traces exigées. |

Pour les **boucles côté serveur**, l’édition de 2019 donne une piste plus précise. Sa pratique n° 69 vise la fonction appelée dans la condition d’un `for`. Calculer la borne une fois suppose que sa valeur reste stable et que l’appel soit sans effet observable. Le n° 69 appartient à la troisième édition. [Table de correspondance du collectif, page 6](https://collectif.greenit.fr/ecoconception-web/2019-05-Ref-eco_web-checklist.v3.pdf#page=6)

## RGESN — Critères applicables au code

Le Référentiel général d’écoconception de services numériques (RGESN, édition 2024) couvre la conception et l’exploitation du service. Les scénarios ci-dessous traduisent une sélection de critères en vérifications de code. [Édition officielle du RGESN](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/)

| Critère | Ce que le critère demande | Vérification possible |
|---|---|---|
| [2.6 · Revues de conception et de code](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/2.6/) | Examiner chaque fonctionnalité à la conception puis à la revue de code. | Joindre à la revue le constat, la version du moteur, le cas et sa mesure. |
| [4.9 · Saisie assistée](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/4.9/) | Si l’autocomplétion est justifiée, le contrôle prévoit au moins trois caractères, une pause de 500 ms et la possibilité de la désactiver. | Rejouer les mêmes frappes horodatées et compter les requêtes. |
| [4.10 · Validation de la saisie](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/4.10/) | Indiquer le format attendu et contrôler les entrées avant envoi. | Une saisie invalide évite une requête. Tester aussi le succès d’une saisie valide et conserver le contrôle serveur. |
| [6.1 · Budget par écran](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/6.1/) | Fixer un budget proportionné d’octets et de requêtes. | Définir où se termine le chargement, puis compter requêtes et octets sur ce périmètre. |
| [6.2 · Cache côté terminal](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/6.2/) | Adapter le cache aux ressources et à leur usage. | Comparer première et deuxième visites, puis modifier la ressource et vérifier sa fraîcheur. |
| [6.3 · Compression au transfert](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/6.3/) | Compresser les ressources textuelles lorsque le transfert le justifie. | Relever les octets transmis et le temps CPU sur les tailles réellement servies. |
| [6.5 · Chargement à l’usage](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/6.5/) | Charger les ressources quand la fonctionnalité en a besoin. | Relever le trafic avant et après ouverture du composant facultatif. |
| [7.1 · Cache côté serveur](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/7.1/) | Régler le cache des données fréquemment utilisées selon leur durée de validité. | Compter les recalculs et les lectures en base à cache chaud. Tester l’expiration. |
| [7.3 · Soumissions multiples](https://ecoresponsable.numerique.gouv.fr/publications/referentiel-general-ecoconception/critere/7.3/) | Éviter la répétition d’un traitement en cours et en informer l’utilisateur. | Simuler un double clic. Vérifier que le déclencheur se désactive, que l’attente est signalée et qu’un seul traitement démarre. |

## creedengo (ex-ecoCode) — Spécifications par langage

Les identifiants GCI sont ceux de Green Code Initiative. Les liens pointent vers les fiches du langage, à la même révision que la matrice de prise en charge. Les intitulés sont traduits et la ressource indiquée est celle que GreenSkill propose d’examiner en premier. [Dépôt des spécifications](https://github.com/green-code-initiative/creedengo-rules-specifications) · [Matrice par langage](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/RULES.md)

### JavaScript et TypeScript

Le plugin analyse JavaScript et TypeScript avec ESLint, seul ou intégré à SonarQube. Les règles qui font intervenir le DOM ou la visibilité de la page demandent un navigateur pour observer leur effet. [Plugin JavaScript et TypeScript](https://github.com/green-code-initiative/creedengo-javascript)

- **GCI9 · Limiter les imports à la portion utilisée** (réseau).
  Comparer les octets du module livré au navigateur après compilation. Si le bundler élimine déjà les exports inutilisés, le changement de syntaxe peut laisser le fichier identique. [Spécification GCI9](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI9/javascript/GCI9.asciidoc)

- **GCI11 · Réutiliser un élément du DOM consulté plusieurs fois** (CPU).
  Réutiliser la référence seulement si chaque recherche renverrait le même élément. `querySelector('.active')` renvoie la première correspondance dans l’ordre du DOM. Déplacer la classe vers une autre ligne ou réordonner deux lignes qui portent cette classe peut donc changer le résultat. [Spécification GCI11](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI11/javascript/GCI11.asciidoc) · [Sémantique de querySelector](https://developer.mozilla.org/fr/docs/Web/API/Document/querySelector)

- **GCI13 · Paginer les collections renvoyées par les contrôleurs de type NestJS** (réseau).
  Dans une classe décorée par `@Controller()`, l’analyseur ESLint examine le type de retour déclaré des méthodes décorées par `@Get()`. Il ignore les chemins contenant `:`, comme `@Get(':id')`. GreenSkill propose aussi d’examiner manuellement la pagination des autres API, par exemple une route Express sans décorateurs. Pour un écran qui affiche une seule page, mesurer les données transférées pour cette page. Pour un export complet, mesurer toutes les pages et vérifier la stabilité du tri. [Spécification GCI13](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI13/javascript/GCI13.asciidoc) · [Règle ESLint de creedengo](https://github.com/green-code-initiative/creedengo-javascript/blob/c84a77e2eb9ddeb8f5beff2d27d6c33b5272e1d6/eslint-plugin/lib/rules/prefer-collections-with-pagination.js)

- **GCI24 · Limiter les lignes renvoyées par SQL** (mémoire).
  Si le client affiche dix lignes, borner la requête avant de matérialiser son résultat. Fixer un ordre déterministe et préserver le parcours des pages suivantes. [Spécification GCI24](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI24/javascript/GCI24.asciidoc)

- **GCI536 · Suspendre le polling quand la page est masquée** (réseau).
  La matrice classe cette règle « à implémenter » en JavaScript. Compter les appels pendant que l’onglet est masqué et vérifier la reprise, si la fonction le permet. [Spécification GCI536](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI536/javascript/GCI536.asciidoc)

### Python

Le plugin SonarQube décrit des règles pour Python. Le banc cible CPython 3.14, dont les spécialisations peuvent changer le coût des formes que le plugin reconnaît. [Plugin Python](https://github.com/green-code-initiative/creedengo-python)

- **GCI72 · Regrouper les requêtes SQL exécutées dans une boucle** (réseau).
  Construire une requête paramétrée par lot et comparer les allers-retours vers la base distante. Restituer les doublons, les lignes absentes et l’ordre attendu. [Spécification GCI72](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI72/python/GCI72.asciidoc)

- **GCI89 · Borner le cache d’une fonction** (mémoire).
  Sur un flux de clés distinctes, un cache sans borne retient les anciens résultats. Mesurer aussi les recalculs induits par les évictions. [Spécification GCI89](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI89/python/GCI89.asciidoc)

- **GCI103 · Parcourir uniquement les clés ou les valeurs nécessaires** (CPU).
  Dans une boucle sur un dictionnaire, examiner la composante effectivement lue avant de choisir l’itération directe, `values()` ou `items()`. [Spécification GCI103](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI103/python/GCI103.asciidoc)

- **GCI105 · Évaluer la concaténation répétée de chaînes** (CPU).
  Comparer l’accumulation locale et `str.join` avec les fragments réellement disponibles. Conserver le pic mémoire dans la comparaison, surtout si les fragments sont produits à la volée. [Spécification GCI105](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI105/python/GCI105.asciidoc)

- **GCI108 · Utiliser une deque pour les insertions répétées en tête** (CPU).
  Tester `appendleft` lorsque chaque insertion en position zéro décale une liste. Tenir compte des accès par indice et des conversions nécessaires en aval. [Spécification GCI108](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI108/python/GCI108.asciidoc)

- **GCI111 · Différer le formatage des messages de journalisation** (CPU).
  Passer le gabarit et ses arguments au journaliseur. Si le niveau est désactivé, le formatage est évité. Les expressions passées en arguments restent évaluées. [Spécification GCI111](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI111/python/GCI111.asciidoc)

- **GCI112 · Réduire l’empreinte des instances de dataclass** (mémoire).
  Tester `slots=True` sur une population d’objets de même structure. Rechercher au préalable les ajouts dynamiques d’attributs et les usages de `__dict__`. [Spécification GCI112](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI112/python/GCI112.asciidoc)

- **GCI404 · Éviter une liste intermédiaire parcourue une seule fois** (mémoire).
  Une expression génératrice peut fournir un élément à la fois. Vérifier si le calcul différé change l’ordre des effets de bord, des lectures ou des exceptions. [Spécification GCI404](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI404/python/GCI404.asciidoc)

### Java

Le plugin SonarQube Java couvre notamment JDBC, Spring et la bibliothèque standard. Pour une requête distante, distinguer le nombre d’appels, les octets retournés et le travail interne de la base. [Plugin Java](https://github.com/green-code-initiative/creedengo-java)

- **GCI1 · Grouper les appels au dépôt Spring dans une boucle ou un stream** (réseau).
  Comparer les requêtes réellement émises par le dépôt pour charger la même série d’objets. Le nom de la méthode groupée ne suffit pas à déterminer leur nombre. [Spécification GCI1](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI1/java/GCI1.asciidoc)

- **GCI32 · Dimensionner un tampon de construction quand la taille est connue** (mémoire).
  Comparer les pics avec une capacité initiale proche du résultat. Une estimation systématiquement trop haute réserve de la mémoire inutilisée. [Spécification GCI32](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI32/java/GCI32.asciidoc)

- **GCI69 · Sortir un appel invariant de la condition de boucle** (CPU).
  Vérifier que la valeur de retour reste stable et que l’appel n’a aucun effet observable. Une collection modifiée dans la boucle peut changer la borne. [Spécification GCI69](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI69/java/GCI69.asciidoc)

- **GCI72 · Regrouper les requêtes SQL exécutées dans une boucle** (réseau).
  Comparer des lots paramétrés à la succession de lectures unitaires, avec les mêmes résultats, la même transaction et les mêmes garanties en cas d’erreur. [Spécification GCI72](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI72/java/GCI72.asciidoc)

- **GCI77 · Réutiliser une expression régulière compilée** (CPU).
  Lorsque motif et options sont constants, réutiliser le `Pattern`. Créer le `Matcher` correspondant à chaque recherche. [Spécification GCI77](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI77/java/GCI77.asciidoc)

- **GCI94 · Différer le calcul de la valeur de remplacement d’un Optional** (CPU).
  `orElse` évalue son argument même quand la valeur est présente. Tester `orElseGet` si ce calcul est coûteux et si omettre son exécution préserve le comportement. [Spécification GCI94](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI94/java/GCI94.asciidoc)

### C#

creedengo fournit des analyseurs Roslyn, utilisables notamment lors de la compilation et intégrables à SonarQube. Les règles LINQ ci-dessous visent des séquences en mémoire. [Plugin C#](https://github.com/green-code-initiative/creedengo-csharp)

- **GCI69 · Sortir une fonction invariante de la condition de boucle** (CPU).
  Tester une borne coûteuse calculée par une méthode sans effet de bord. La fiche C# exclut les accesseurs de propriétés de son périmètre. [Spécification GCI69](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI69/csharp/GCI69.asciidoc)

- **GCI72 · Regrouper les requêtes SQL exécutées dans une boucle** (réseau).
  Examiner les commandes du fournisseur de données. Compter les trajets vers le serveur et vérifier que le regroupement conserve les garanties transactionnelles. [Spécification GCI72](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI72/csharp/GCI72.asciidoc)

- **GCI75 · Construire une chaîne croissante avec StringBuilder** (CPU).
  Repérer les boucles qui recopient le préfixe accumulé à chaque tour. Vérifier que seule la chaîne finale est utilisée et mesurer aussi le coût de `ToString()`. [Spécification GCI75](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI75/csharp/GCI75.asciidoc)

- **GCI86 · Éviter les collectes explicites et répétées** (CPU).
  Repérer les appels à `GC.Collect` dans le chemin courant. La fiche exclut les collectes limitées à la génération 0. Comparer le temps CPU sur un cycle complet et surveiller le pic mémoire. [Spécification GCI86](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI86/csharp/GCI86.asciidoc)

- **GCI87 · Utiliser l’indexeur d’une collection indexable** (CPU).
  Comparer un accès LINQ à l’indexeur sur le type réel. Tester le cas vide, car les exceptions de `First()` et de l’indexeur peuvent différer. [Spécification GCI87](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI87/csharp/GCI87.asciidoc)

- **GCI91 · Filtrer avant de trier** (CPU).
  Sur un prédicat sélectif, `Where` avant `OrderBy` réduit le nombre d’éléments à trier. Vérifier que le prédicat et le calcul de la clé sont purs. [Spécification GCI91](https://github.com/green-code-initiative/creedengo-rules-specifications/blob/2af5cd408dddca666743ef50ca03ac37bae0ea1d/src/main/rules/GCI91/csharp/GCI91.asciidoc)

## Règles connues pour être contestées

### Node.js 24 et V8 — Remplacer systématiquement le spread par une boucle

Node.js 24.0.0 embarque V8 13.6. Lorsque le spread est en tête, comme dans `[...tableau]`, V8 peut utiliser une copie spécialisée. Le moteur vérifie que le tableau conserve l’itération standard et que sa représentation interne permet un accès rapide aux éléments. Un tableau dont les éléments sont stockés en dictionnaire échoue à ce test, même avec l’itérateur standard. Comparer la copie à une boucle sur le moteur et avec les tableaux du cas étudié. Avec un itérateur personnalisé, une boucle indexée peut même produire d’autres valeurs. [Notes de Node.js 24.0.0](https://nodejs.org/en/blog/release/v24.0.0) · [Générateur de bytecode de cette version](https://github.com/nodejs/node/blob/v24.0.0/deps/v8/src/interpreter/bytecode-generator.cc#L4266-L4282) · [Test de V8 dans FastIterableToList](https://github.com/nodejs/node/blob/v24.0.0/deps/v8/src/builtins/builtins-iterator-gen.cc#L401-L419) · [Explication de l’équipe V8](https://v8.dev/blog/spread-elements)

Pour le cas piégé, examiner plutôt `acc = [...acc, élément]` exécuté à chaque tour. Même une copie spécialisée reprend un préfixe de plus en plus long. Comparer à `push` seulement si aucun appelant ne conserve les anciens tableaux.

### CPython 3.14 — Remplacer toute concaténation en boucle par `str.join` (GCI105)

CPython 3.14.0 spécialise l’addition de deux chaînes de type exact `str` quand le résultat est réaffecté à la même variable locale. Il peut agrandir le tampon gauche si cette chaîne n’a qu’une référence, si elle n’est ni internée ni déjà hachée et si les représentations Unicode le permettent. L’allocateur peut encore déplacer le tampon. [Instruction spécialisée de CPython](https://github.com/python/cpython/blob/v3.14.0/Python/bytecodes.c#L755-L790) · [Conditions de redimensionnement dans PyUnicode_Append](https://github.com/python/cpython/blob/v3.14.0/Objects/unicodeobject.c#L11719-L11747)

La documentation Python conseille `str.join` pour assembler de nombreux fragments. Comparer deux situations distinctes selon que les fragments sont déjà stockés en liste ou produits au fil de l’eau. Dans le second, les conserver pour appeler `join` peut augmenter le pic mémoire. L’ADR 0003 rapporte cet effet sur le cas du projet. Garder une seconde référence à l’accumulateur à chaque tour permet aussi de tester la limite de la spécialisation. [Opérations sur les séquences en Python 3.14](https://docs.python.org/3.14/library/stdtypes.html#common-sequence-operations) · [Observation du projet](adr/0003-regle-prouvee-par-mesure.md)

### JVM et JDK 25 — Remplacer chaque expression avec `+` par un `StringBuilder`

Le JEP 280 a introduit dans le JDK 9 la compilation des concaténations avec `invokedynamic`. Pour une cible moderne, `javac` 25 choisit par défaut la stratégie `indyWithConstants`. Une expression comme `"id=" + id + "/" + nom` peut ainsi regrouper ses opérandes. [JEP 280](https://openjdk.org/jeps/280) · [Stratégie de javac dans le JDK 25](https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/jdk.compiler/share/classes/com/sun/tools/javac/jvm/StringConcat.java#L80-L106)

La matrice de creedengo classe GCI75 parmi les règles refusées ou retirées en Java et l’inclut en C#. Pour tester en Java une chaîne qui grandit sur plusieurs tours, conserver cette boucle dans le cas piégé. La compilation d’une expression isolée ne donne aucune mesure du coût cumulé. [Décision de creedengo sur GCI75 en Java](https://github.com/green-code-initiative/creedengo-rules-specifications/issues/246)

### C# et .NET 10 — Généraliser GCI75 aux chaînes courtes

Le compilateur C# peut combiner les littéraux à la compilation et regrouper une expression de concaténation de taille fixe. Microsoft réserve l’intérêt de `StringBuilder` aux constructions suffisamment longues ou dont le nombre d’ajouts varie. Tester séparément l’expression fixe et l’accumulateur en boucle. [Guide C# sur les concaténations](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/strings/common-tasks/concatenate) · [Documentation de StringBuilder pour .NET 10](https://learn.microsoft.com/en-us/dotnet/api/system.text.stringbuilder?view=net-10.0)

Le type concret compte aussi pour LINQ. Sur une `List<T>` en .NET 10, `Count() > 0` et `Any()` sans prédicat peuvent tous deux lire la propriété `Count`. Sur un itérateur `yield` sans effectif connu, le premier doit parcourir la séquence et le second peut s’arrêter au premier élément. Vérifier si l’arrêt anticipé supprime un effet de bord ou une exception. [Implémentation de Count](https://github.com/dotnet/runtime/blob/v10.0.0/src/libraries/System.Linq/src/System/Linq/Count.cs#L11-L44) · [Implémentation de Any](https://github.com/dotnet/runtime/blob/v10.0.0/src/libraries/System.Linq/src/System/Linq/AnyAll.cs#L11-L42)

## Ce que le banc peut établir

Le banc relève le temps CPU, le pic de mémoire résidente, les appels système d’E/S sur fichier et les requêtes reçues par son serveur HTTP local. Choisir la métrique qui peut varier sur le cas réel. Une réponse HTTP plus petite peut conserver le même nombre de requêtes. Le regroupement de lectures SQL peut se tester sur une base instrumentée, tandis que le serveur HTTP factice permet de tester le regroupement d’appels HTTP. [Contrat des mesures](../banc/CONTRAT.md)

Pour les E/S sur fichier, compter les appels système. En Python, un flux binaire muni d’un tampon peut déjà regrouper plusieurs petits appels à `write`. Regrouper les appels Python peut alors laisser le nombre d’écritures système identique. Comparer à politique de vidage du tampon identique. [Documentation des E/S tamponnées de Python 3.14](https://docs.python.org/3.14/library/io.html#performance)

Pour le rendu du DOM, il faut observer un navigateur. Pour la compression, il faut aussi compter les octets transmis. Ces observations complètent la revue. Seul un cas piégé au comportement préservé et au gain stable sur la métrique déclarée peut donner à une règle du catalogue le statut `prouvée`. L’énergie déduite des mesures reste une **énergie estimée**. [ADR 0002](adr/0002-energie-estimee.md) · [ADR 0003](adr/0003-regle-prouvee-par-mesure.md)
