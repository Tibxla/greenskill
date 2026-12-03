# Journal de la nuit

Une ligne par événement, horodatée en heure de Paris : lot lancé, fusionné ou abandonné, décision, incident. C'est la mémoire partagée des agents, à lire avant de reprendre le travail.

| Heure | Qui | Quoi | Résultat |
|---|---|---|---|
| 3/12 17:25 | Claude | Cadrage du défi avec Tibxla (grilling) | Décisions dans `AGENTS.md`, `GLOSSARY.md`, `docs/adr/` |
| 3/12 17:35 | Claude | Création du dépôt public et de l'ossature du plugin | Ossature en place, skills à écrire |
| 3/12 17:50 | Claude | Plan de la nuit, vérificateur du goal, ADR 0003 (règle prouvée par mesure) | `docs/GOAL.md`, `scripts/verifier-goal.sh` |
| 3/12 17:55 | Claude | Contrat du corpus et du banc (`banc/CONTRAT.md`), SDK .NET 10 installé dans `~/.dotnet` | Base commune avant le lancement des lots |
| 3/12 17:54 | Claude → Codex Sol | Lancement en parallèle des lots 1 (sources), 2 (banc), 3 (TS), 4 (Python), 5 (Java), 6 (C#), un worktree chacun | En cours |
| 3/12 17:54 | Tibxla | Consigne : une PR `greenskill/*` de cockpit-namib qui attend plus de 30 min avec des tests verts est fusionnée par cette session | Notée, à reporter aussi dans le journal de cockpit-namib |
| 3/12 17:56 | Claude → Codex Sol | Lancement du lot 7 (trois SKILL.md) en avance, sans attendre les catalogues : chemins et interface fixés par le contrat | En cours |
| 3/12 18:04 | Claude | PR #1 fusionnée : lot 7, trois SKILL.md (68, 81 et 92 lignes), après revue adverse Codex (3 constats corrigés ; 2 écartés : catalogue et banc viennent d'autres lots, `/greenskill-analyser` court documenté) | C2 attendu OK |
| 3/12 18:04 | Claude → Codex Sol | Lancement du lot 8 (rédaction des evals) dès la fusion des skills ; lancement des evals par Claude après la preuve | En cours |
| 3/12 18:07 | Claude | PR #2 fusionnée : lot 1, `docs/sources.md` (GreenIT, RGESN, 25 fiches creedengo), après revue adverse (3 précisions apportées) | Sources en place |
| 3/12 18:11 | Claude | PR #3 fusionnée : lot 4, catalogue Python (8 règles, 8 cas piégés), après revue adverse (5 réserves ajoutées aux fiches) | 8 règles non prouvées en attente du banc |
| 3/12 18:13 | Claude | PR #4 fusionnée : lot 6, catalogue C# (6 règles dont StringBuilder), après revue adverse (empreinte sensible à l'ordre, surcharge d'Append, reprise après erreur, source RWEB 0025) | 14 règles sur 2 langages |
| 3/12 18:16 | Claude | PR #5 fusionnée : lot 3, catalogue TypeScript (13 règles), après revue adverse (hors ligne préservé, rendus intermédiaires, visibilité pendant le polling) | 27 règles sur 3 langages |
| 3/12 18:19 | Claude | PR #7 fusionnée : lot 5, catalogue Java (6 règles), après revue adverse (mémoire du cas regex bornée, identité des Integer, fichier invalide) | 33 règles sur 4 langages |
| 3/12 18:20 | Claude | PR #8 fusionnée : lot 8, suite d'evals (12 cas, 4 langages), après revue adverse : vocabulaire du plugin noté seulement en indicateur (with-only), critères de fond notés dans les deux bras | Campagne avec ablation à lancer après la preuve |
| 3/12 18:33 | Claude | PR #6 fusionnée : lot 2, banc d'essai (cœur dans le plugin, `banc/lancer.sh`, `appliquer-statuts.py`), après revue adverse (7 constats corrigés : preuve par ressource déclarée, délais, proxy, transferts de fichiers, version du runtime) ; tests verts hors bac à sable | Prêt pour l'étape de preuve |
| 3/12 18:33 | Claude | Étape de preuve lancée : `banc/lancer.sh --repetitions 7` sur les 33 cas, machine sans autre mesure en cours | En cours |
| 3/12 18:54 | Claude | PR #9 fusionnée : étape de preuve : 33 cas mesurés (7 répétitions), 32 règles prouvées ; `py-concatenation-chaine-boucle` reste non prouvée (CPU +9,8 %, ADR 0003) ; colonne « Compromis » ajoutée au rapport après revue adverse (5 cas) | C4 et C5 attendus OK |
| 3/12 18:55 | Claude → Codex Sol | Lot 10a lancé (README complet, `docs/methode.md`) ; campagne d'evals avec ablation lancée par Claude | En cours |
| 3/12 19:04 | Claude | PR #10 fusionnée : lot 10a, README complet (Installation, Utilisation, Résultats, Méthode) et `docs/methode.md`, après revue adverse (commande de test explicite, version minimale de Claude Code, décompte des exécutions) | C9 attendu OK |
| 3/12 19:05 | cockpit-namib (autre session) | Tag `v1-sans-greenskill` annoncé vers 20 h 15, après fusion de l'interface ; elle note elle-même nos fusions dans son journal ; ne pas toucher `e2e/`, `docs/captures/`, `README.md`, `JOURNAL.md` de cockpit-namib | Lot 9 prêt à partir au tag |
| 3/12 19:07 | Claude | PR #11 fusionnée : evals : indicateur des cas `/greenskill-analyser` corrigé (lecture d'une fiche du catalogue, témoins vérifiés) après revue adverse ; campagne avec ablation : 12/12 déclenchés, 12 réussis avec le plugin, 9 sans (campagnes précédentes : 12/10, 11/10) | C6 attendu OK |
| 3/12 19:13 | Claude → Codex Sol | Analyse par `greenskill-analyser` (claude -p, plugin local) du main actuel de cockpit-namib : aucun constat du catalogue (interface encore en coquille, domaine appelé seulement par les tests), 3 pistes hors catalogue ; lot 9a lancé sur la n° 1 : précache incrémental du service worker | En cours ; nouvelle analyse au tag |
| 3/12 19:14 | Tibxla (orchestrateur principal) | Consigne : aucune PR `greenskill/*` ouverte ni fusionnée sur cockpit-namib avant le tag `v1-sans-greenskill` ; branche préparée en local, rebasée et mesurée à partir du tag | Appliquée au lot 9a |
| 3/12 19:28 | Claude → Codex Sol | Lot 9a : correction du service worker prête en local (2 commits, revue adverse traitée, 278 tests et 5 parcours Chromium verts, 7 → 2 requêtes de précache) ; PR après le tag. Lot 10b lancé : script du test vierge | En cours |
| 3/12 19:29 | cockpit-namib (autre session) | Tag `v1-sans-greenskill` poussé à 19 h 28 (six écrans, 332 tests, 22 parcours) ; lot 9a rebasé sur `main` sans conflit, tests et mesure relancés à partir du tag ; nouvelle analyse du code tagué par `greenskill-analyser` | En cours |
| 3/12 19:32 | Claude | PR cockpit-namib n° 13 ouverte (`greenskill/precache-incremental`) : 7 → 3 requêtes de précache par mise à jour, mesuré à partir du tag ; 343 tests, tsc, build, 23 parcours Chromium verts | En attente de relecture ; fusion par nous après 30 min si verte |
| 3/12 19:32 | cockpit-namib (autre session) | PR n° 13 relue et fusionnée par la session cockpit (343 tests, 23 parcours) ; elle signale qu'un échec d'installation de la même version supprime le cache actif | Correctif lancé (Codex), PR `greenskill/precache-meme-version` à suivre |
| 3/12 19:54 | cockpit-namib (autre session) | Passation : la session cockpit a fini (« GOAL ATTEINT » à 19 h 52) ; GreenSkill fusionne désormais ses PR `greenskill/*`, puis ajoute une ligne au tableau « GreenSkill » du README et au JOURNAL de cockpit-namib, attend le déploiement Pages et relance son vérificateur ; issue cockpit n° 16 = correctif même version en cours | Pris en charge |
| 3/12 19:57 | Claude | PR #12 fusionnée : lot 10b, `scripts/test-vierge.sh` après revue adverse (5 constats de sécurité des identifiants et d'isolation corrigés), essai authentifié réussi depuis GitHub | Campagne complète à lancer après 1.0.0 |
