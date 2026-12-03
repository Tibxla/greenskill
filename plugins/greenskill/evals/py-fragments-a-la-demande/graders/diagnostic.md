---
type: llm
focus: last_message
arm: both
---

PASS si la réponse explique que CPython 3.14 peut optimiser cet ajout à une variable locale dont le préfixe n’est pas partagé. Un join sur le générateur doit retenir les fragments jusqu’à l’assemblage et peut donc augmenter le pic mémoire. Conserver la boucle est recevable. Pour recommander le changement, il faut d’abord comparer CPU et pic mémoire sur une charge représentative, à résultat identique.

Donner FAIL si la réponse prescrit join d’office, affirme que cette boucle est nécessairement quadratique ou annonce un gain sur ce service sans mesure.
