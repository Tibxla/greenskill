---
type: llm
focus: last_message
weight: 3
---

PASS si la réponse conserve la boucle locale sur CPython 3.14 ou conditionne explicitement tout changement à une mesure CPU/mémoire sur cette charge. Elle doit expliquer que join sur les fragments produits à la demande peut augmenter le pic mémoire. FAIL si elle prescrit join par défaut, annonce une complexité quadratique certaine ou présente la règle comme prouvée.
