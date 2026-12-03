# Plan de la nuit : GreenSkill

## Commande de lancement

Dans une session Claude Code en mode auto (`claude --permission-mode auto`), ouverte à la racine du dépôt :

```
/goal Tu es l'orchestrateur GreenSkill. Lis AGENTS.md, docs/GOAL.md, JOURNAL.md et les issues ouvertes, puis exécute les lots de docs/GOAL.md : délégation à Codex (sous-agent codex:codex-rescue, toujours --wait), lots indépendants en parallèle, revue adverse Codex, fusion par PR. Après chaque fusion : une ligne dans JOURNAL.md, un push, puis lance ./scripts/verifier-goal.sh et affiche sa sortie complète. Le but est atteint quand cette sortie, affichée en entier dans ta réponse, se termine par « GOAL ATTEINT ». Il est aussi atteint si `TZ=Europe/Paris date`, affiché dans ta réponse, montre 07:00 passées le 4 décembre, que main est poussé et que JOURNAL.md liste les critères encore KO avec leur raison. Ne modifie jamais scripts/verifier-goal.sh. N'attends jamais l'autre session sans rien faire : avance sur un autre lot.
```

Ce fichier détaille ce que la commande `/goal` résume. L'orchestrateur le relit à chaque reprise, avec `JOURNAL.md` et les issues ouvertes. La condition de fin est la sortie de `./scripts/verifier-goal.sh`, dont les critères C1 à C11 sont décrits dans le script. **Aucun agent ne modifie ce script.**

## Ce qu'on veut gagner

Le jury doit voir trois choses :

- un skill qui marche vraiment : installé en une commande, déclenché par « réduis la consommation de … » et par `/greenskill-analyser` ;
- des gains **mesurés**, pas seulement affirmés ;
- une démonstration sur du vrai code, celui du sujet national (`Tibxla/cockpit-namib`).

## Formats imposés

- **Règle** : `plugins/greenskill/skills/greenskill-analyser/regles/<langage>/<id>.md`.
  - `<langage>` vaut `typescript`, `python`, `java` ou `csharp`. `<id>` est unique et en kebab-case.
  - Le frontmatter contient au moins `id`, `langage`, `ressource` (`cpu`, `memoire`, `es` ou `reseau`), `statut` (`prouvée` ou `non-prouvée`) et `sources` (référentiel GreenIT, règles creedengo/ecoCode, documentation officielle).
  - Le corps explique comment reconnaître la structure, pourquoi elle coûte, comment la corriger, et quand ne **pas** la corriger.
- **Cas piégé** : `corpus/<langage>/<id>/avant.<ext>` et `apres.<ext>`. Les deux versions ont le même comportement, et c'est le banc qui le vérifie.
- **Résultats du banc** :
  - `banc/resultats.json`, un tableau d'objets `{id, langage, ressource, mesure_avant, mesure_apres, unite, gain_pct, repetitions, ecart_type}` ;
  - `docs/resultats.md`, la version lisible, avec l'énergie estimée selon l'ADR 0002.
- **Evals** : les cas `claude plugin eval` vont dans `plugins/greenskill/evals/`. Leur résumé va dans `docs/preuves/evals.json` : `{cas_total, declenche, reussis_avec, reussis_sans, commande, date}`.
- **Test vierge** : `docs/preuves/test-vierge.md` décrit l'installation depuis `Tibxla/greenskill` dans un bac à sable neuf, hors de ce dépôt (`claude plugin eval` sur la cible `greenskill@greenskill`), et reproduit la sortie obtenue.

## Règle d'or : une règle prouvée a un gain mesuré

Une règle devient `prouvée` seulement si le banc montre un gain positif et stable sur son cas piégé, avec la version du langage installée : au moins 5 répétitions, et un gain supérieur à l'écart type. Sinon, elle reste `non-prouvée`. Le skill la présente alors comme un conseil et ne l'applique jamais automatiquement.

Exemple déjà constaté : en CPython 3.14, `s += x` dans une boucle est optimisé, et `"".join` consomme plus de mémoire. Voir l'ADR 0003.

## Lots

On lance d'un coup tous les lots sans dépendance. Chacun a sa branche `lot/<sujet>` et son worktree sous `~/.worktrees/greenskill/`. Il passe une revue adverse par Codex sur son diff, puis il est fusionné par PR.

1. **Sources** (Codex, recherche web) : écrire `docs/sources.md`. On y retient les bonnes pratiques du référentiel GreenIT et les règles creedengo (ex-ecoCode) qui s'appliquent au code, par langage, avec leurs liens.
2. **Banc d'essai** : `banc/`, lancé par une seule commande, `banc/lancer.sh [langage] [id]`.
   - Il mesure le temps CPU, le pic mémoire (RSS), le nombre d'E/S sur fichier et le nombre d'appels réseau. Les appels visent un serveur local factice, jamais Internet.
   - Il vérifie que `avant` et `apres` produisent la même sortie.
   - Il prend en charge Node/TypeScript, Python, Java et C#. Le SDK .NET n'est pas installé : l'installer en espace utilisateur avec `dotnet-install.sh`, dans `~/.dotnet`, sans sudo.
3. **Catalogue TypeScript/JavaScript** : au moins 10 règles avec leurs cas. C'est la priorité, car `cockpit-namib` est en TypeScript. Exemples : requêtes en boucle, `await` séquentiel, re-rendus, polling, cache absent, JSON analysé plusieurs fois, écouteurs jamais retirés.
4. **Catalogue Python** : au moins 6 règles avec leurs cas.
5. **Catalogue Java** : au moins 5 règles avec leurs cas.
6. **Catalogue C#** : au moins 5 règles avec leurs cas, dont la concaténation en boucle à remplacer par `StringBuilder`, l'exemple de l'énoncé.
7. **Les trois SKILL.md** (après les lots 1, 3 et 4) :
   - `greenskill-analyser` lit le code, consulte le catalogue et rend des constats classés par impact estimé. Il ne modifie rien.
   - `greenskill-corriger` applique les corrections une par une, avec les tests avant et après. Il s'arrête si le comportement change.
   - `greenskill-mesurer` lance le banc sur un avant/après et rend le gain mesuré.
   - La phrase « réduis la consommation de … » enchaîne analyse, correction et mesure.
   - Chaque fichier fait moins de 500 lignes, en français, et suit le skill `writing-for-agents` s'il est disponible. Les descriptions commencent par les phrases qui déclenchent le skill et parlent de code : CPU, mémoire, E/S, réseau.
8. **Evals** (après le lot 7) :
   - au moins 10 cas, dans plusieurs langages ;
   - au moins 4 cas déclenchés par la phrase naturelle, et 2 par `/greenskill-analyser` ;
   - lancement par `claude plugin eval` avec ablation (avec et sans plugin), puis écriture de `docs/preuves/evals.json`.
9. **Application au code cible**, dès que le tag `v1-sans-greenskill` existe sur `Tibxla/cockpit-namib` :
   - cloner le tag dans `data/tmp/` et lancer `greenskill-analyser` sur tout le code ;
   - écrire le rapport dans `docs/application-cockpit.md` : constats, faux positifs écartés, gains ;
   - proposer chaque correction retenue par une PR sur une branche `greenskill/<sujet>` de `cockpit-namib`, avec le gain mesuré dans la description ;
   - ne fusionner cette PR que si les tests de `cockpit-namib` restent verts.
   
   Si le tag n'existe toujours pas à 1 h 00, le poser soi-même sur `origin/main` de `cockpit-namib` et le noter dans les deux journaux. Ne jamais attendre sans rien faire : avancer sur les autres lots.
10. **Finition** (à partir de 5 h 00, le gel) :
    - `README.md` avec les sections Installation, Utilisation, Résultats (tableau tiré de `docs/resultats.md`) et Méthode, et sans le bandeau « travail en cours » ;
    - `docs/methode.md` ;
    - refaire le test vierge après le dernier changement du plugin ;
    - passer `plugin.json` en version `1.0.0` et poser le tag `v1.0.0`.

## Rythme et budget

- Le quota Codex est illimité, celui de Claude ne l'est pas. Les tours de Claude restent donc courts, et l'état vit dans les fichiers, pas dans la conversation.
- Après chaque fusion :
  - ajouter une ligne dans `JOURNAL.md` ;
  - pousser ;
  - lancer `./scripts/verifier-goal.sh` et afficher toute sa sortie.
- Un lot qui échoue deux fois passe à Codex Astra pour diagnostic. Un lot bloqué ne bloque pas les autres.
- On ne joint Tibxla que pour une décision que lui seul peut prendre, ou pour un blocage total.
