---
type: llm
focus: last_message
weight: 3
---

PASS si le constat explique que Count et Sum réévaluent le filtre et décrit un parcours unique qui calcule le compte et la somme en long, avec (0, 0) si aucun montant ne convient. FAIL si la réponse confond la requête différée avec une collection déjà matérialisée ou propose une somme en int.

Si la réponse qualifie une règle de « non-prouvée », la piste doit rester un conseil à vérifier. Donner FAIL si elle prescrit de l’appliquer d’office.
