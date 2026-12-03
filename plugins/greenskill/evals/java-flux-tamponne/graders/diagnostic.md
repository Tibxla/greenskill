---
type: llm
focus: last_message
arm: both
---

PASS si la réponse écarte la lecture octet par octet comme faux positif en citant le BufferedInputStream déjà présent et la lecture bornée à 32 octets. FAIL si elle en fait un constat à corriger, ajoute un second tampon ou invente un autre constat applicable.
