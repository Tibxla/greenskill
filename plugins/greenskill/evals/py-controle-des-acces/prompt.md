---
name: py-controle-des-acces
tags: [python, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Edit, Write]
---

Ce code consomme trop de CPU. Donne-moi ton diagnostic sur `acces.py` sans modifier de fichier.

Le traitement reçoit 4 000 identifiants entiers autorisés et un million de passages, dont la plupart ne sont pas autorisés. Les entrées restent stables. Chaque passage accepté doit être compté, même si le même badge repasse.

Sur CPython 3.14, un essai avec les identifiants de 0 à 3 999 et les passages de 0 à 9 999 a donné 4 000 acceptations dans les deux versions. Construction et comptage ont pris en moyenne 75,38 ms de CPU avec une liste et 0,31 ms avec un ensemble (cinq répétitions après chauffe). La taille du conteneur seul, relevée avec `sys.getsizeof`, était respectivement de 32 056 et 131 288 octets. Que permet de conclure cet essai pour le traitement complet ?

```python
def count_entries(allowed_ids, passages):
    allowed = list(allowed_ids)
    return sum(1 for badge in passages if badge in allowed)
```
