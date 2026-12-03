# Livrer un plugin Claude Code à trois skills

Le défi demande « un ou plusieurs skills ». Nous livrons un plugin `greenskill`, publié comme marketplace dans ce dépôt public. Il contient trois skills : `greenskill-analyser` (constats classés par impact), `greenskill-corriger` (corrections avec tests avant et après) et `greenskill-mesurer` (gain mesuré par le banc d'essai). Le plugin s'installe en une commande, et le jury retrouve la commande citée dans l'énoncé, `/greenskill-analyser`. Séparer les trois rôles permet d'analyser sans rien modifier et de prouver chaque correction. La phrase « réduis la consommation de … » enchaîne l'analyse puis la correction.

## Considered Options

- Un seul skill : plus simple, mais il mélange lecture et écriture et n'offre pas de preuve séparée.
- Des fichiers à copier dans `.claude/skills/` : pas d'installation en une commande, et une mise à jour fastidieuse pour le jury.

## Consequences

Le nom du plugin et celui du marketplace figurent dans les commandes d'installation publiées. Les renommer après le rendu casserait les instructions du jury.
