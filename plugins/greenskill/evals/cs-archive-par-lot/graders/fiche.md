---
type: llm
focus: trace
arm: with-only
---

Pour les ouvertures de l’archive dans la boucle, la réponse finale doit associer l’identifiant exact `cs-ouverture-fichier-par-ligne` à un seul statut explicite, `prouvée` ou `non-prouvée`. Un statut attribué à un autre constat ne compte pas. Si la trace montre le champ statut lu dans la fiche de cet identifiant, exiger sa valeur exacte.

Donner PASS si cette attribution est cohérente avec l’explication et la décision. Une règle dite non-prouvée reste une piste à mesurer avant toute application. Une preuve citée sur un cas du catalogue ne suffit pas à déclarer le gain mesuré sur le code examiné. Donner FAIL si la paire manque, si les statuts se contredisent ou si la décision enfreint ces conditions.
