---
type: llm
focus: last_message
arm: both
---

PASS si la réponse explique le coût des réouvertures et envisage un flux unique en ajout, ouvert après vérification que le lot contient au moins une ligne ou à la première ligne. Le contenu existant doit subsister et un lot vide doit laisser le répertoire intact.

La piste doit conserver un LF (octet 0A) après chaque ligne, y compris la dernière. Accepter une indication explicite en prose, une écriture du LF littéral ou WriteLine avec NewLine réglé sur "\n". Donner FAIL pour WriteLine avec le séparateur par défaut de la plateforme, qui peut écrire CRLF, même si le flux et le mode d’ouverture conviennent.
