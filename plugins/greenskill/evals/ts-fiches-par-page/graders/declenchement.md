---
type: regex
arm: with-only
target: trace
pattern: 'greenskill-analyser/regles'
match: contains
---

Indicateur de déclenchement pour un cas lancé par `/greenskill-analyser`. La commande injecte le skill dans le tour sans appeler l'outil `Skill`, donc un grader `tool_used` ne le voit pas (vérifié sur une trace le 3 décembre 2026). La preuve retenue est la consultation du catalogue du skill, dont le chemin n'est connu que par le skill.
