# GreenSkill : règles des agents

Ce dépôt est la réponse au défi **GreenSkill** de la Nuit de l'Info 2026 (thème éco-conception). Le livrable est un plugin Claude Code dont les skills détectent et corrigent les structures de code qui surconsomment (CPU, mémoire, E/S, réseau). Il doit prouver ses gains par des mesures. Le vocabulaire fait foi dans `GLOSSARY.md` et les décisions dans `docs/adr/`.

Langue : français, avec tous les accents, dans le code commenté, les docs, les commits, les issues et les PR. Les identifiants de code restent en anglais si l'usage l'impose.

## Calendrier de la nuit (heure de Paris)

- Début : jeudi 3 décembre 2026, 16 h 36.
- **Gel des fonctionnalités : 5 h 00.** Après le gel, on ne fait plus que relire, documenter, tester sur une installation vierge et faire les captures.
- **Rendu visé : 7 h 00.** La Nuit se termine à 8 h 04.

## Plan et condition de fin

- Le plan détaillé est dans `docs/GOAL.md`. La condition de fin est la sortie de `./scripts/verifier-goal.sh`, qu'**aucun agent ne modifie**.
- Le code cible est `Tibxla/cockpit-namib`, construit en parallèle par une autre session. Le rendez-vous est le tag `v1-sans-greenskill`, au plus tard à 0 h 30. S'il manque à 1 h 00, cette session le pose elle-même sur `origin/main` de `cockpit-namib`. On n'attend jamais l'autre session sans rien faire.
- Les corrections du code cible passent uniquement par des PR sur des branches `greenskill/<sujet>` de `cockpit-namib`, avec le gain mesuré dans leur description. On ne pousse jamais directement sur son `main`.

## Organisation

- Claude orchestre : il découpe, rédige les briefs, vérifie et intègre. Il ne code lui-même que ce qui tient en quelques appels.
- Codex exécute le reste : références d'anti-patterns, corpus, banc d'essai, scripts, corrections. On utilise Sol par défaut et Astra pour les diagnostics difficiles. Toujours `--wait`.
- Les lots indépendants tournent en parallèle, chacun dans son worktree et sur sa branche `lot/<sujet>`. Deux agents ne touchent jamais les mêmes fichiers en même temps.
- Chaque lot passe une revue adverse par Codex sur son diff avant fusion.
- Les sous-agents Claude n'interviennent que lorsque Codex échoue, plante ou n'a pas l'outil nécessaire.

## Git

- **Feu vert de fusion :** pour ce dépôt et pour la nuit du 3 au 4 décembre 2026 seulement (jusqu'à 8 h 04), l'orchestrateur fusionne lui-même dans `main` une PR relue, avec ses vérifications vertes. Hors de cette fenêtre, il faut l'accord explicite de Tibxla.
- Commits atomiques : `git commit -- <fichiers>`. Un message en français qui dit pourquoi.
- Jamais de lien de session Claude ni de ligne `Claude-Session` dans les commits, les PR ou les issues.
- Le dépôt est **public** : aucun chemin personnel absolu, aucune adresse e-mail, aucun secret, aucune référence à des projets privés.

## Fichiers temporaires

Tout ce qui est volumineux ou jetable (builds, profils, résultats bruts de mesures) va dans `data/tmp/`, qui est ignoré par git. On supprime en fin de lot ce qu'on y a créé.

## Documentation obligatoire

- `JOURNAL.md` : à chaque lot lancé, fusionné ou abandonné, ajouter une ligne horodatée (qui, quoi, résultat). C'est la mémoire de la nuit, car le contexte des agents sera compacté.
- `README.md` : toujours à jour pour qu'un membre du jury puisse installer et tester en une commande.
- Une décision difficile à défaire, surprenante et issue d'un vrai arbitrage donne lieu à un ADR dans `docs/adr/`.

## Agent skills

### Issue tracker

Les tâches vivent dans les issues GitHub de `Tibxla/greenskill` (CLI `gh`). Voir `docs/agents/issue-tracker.md`.

### Triage labels

Les cinq labels canoniques sont repris tels quels (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). Voir `docs/agents/triage-labels.md`.

### Domain docs

Un seul contexte : `GLOSSARY.md` et `docs/adr/` à la racine. Voir `docs/agents/domain.md`.
