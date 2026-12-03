---
type: regex
arm: with-only
target: trace
pattern: '"name"\s*:\s*"Read"[^}]*greenskill-analyser/regles/(typescript|python|java|csharp)/[a-z0-9-]+\.md'
match: contains
---

Indicateur indirect de déclenchement pour un cas lancé par `/greenskill-analyser`. La commande injecte le skill dans le tour sans appeler l'outil `Skill`, donc un grader `tool_used` ne le voit pas (vérifié sur une trace le 3 décembre 2026). L'indice retenu est la lecture (`Read`) d'une fiche du catalogue de l'analyseur, dont le chemin n'est donné que par le skill. Une simple mention du chemin ne suffit pas.
