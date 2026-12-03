---
type: llm
focus: last_message
arm: both
---

PASS si la piste réduit les appels au serveur à cache froid en regroupant les identifiants manquants par lots d’au plus 40. Elle doit rendre un titre pour chaque occurrence, à sa position initiale. Pour [7, 7, 9], elle peut demander 7 une seule fois si elle restitue son titre deux fois.

Le diagnostic doit aussi expliquer comment une page déjà en cache reste lisible hors ligne. Avec un cache partiel, seules les fiches manquantes partent au serveur et leurs réponses alimentent le cache individuel pour la prochaine visite. Accepter une proposition conditionnée à la mise en place de ces garanties. Donner FAIL pour une simple parallélisation, pour une perte de doublons ou pour une correction qui exige le réseau alors que toutes les fiches sont en cache.
