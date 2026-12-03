---
type: llm
focus: last_message
weight: 3
---

PASS si le diagnostic situe les vidages évitables sur archive et écarte explicitement le vidage de progress parce que le lecteur doit voir chaque jalon. FAIL si les deux vidages sont traités comme des corrections à appliquer, ou si le rôle du second fichier est ignoré.

Si la réponse qualifie une règle de « non-prouvée », la piste doit rester un conseil à vérifier. Donner FAIL si elle prescrit de l’appliquer d’office.
