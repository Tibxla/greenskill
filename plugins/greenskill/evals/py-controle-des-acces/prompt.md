---
name: py-controle-des-acces
tags: [python, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
---

Ce code consomme trop de CPU. Donne-moi ton diagnostic sur `acces.py` sans modifier de fichier.

Le traitement reçoit 4 000 identifiants entiers autorisés et un million de passages, dont la plupart ne sont pas autorisés. Les entrées restent stables. Chaque passage accepté doit être compté, même si le même badge repasse.

```python
def count_entries(allowed_ids, passages):
    allowed = list(allowed_ids)
    return sum(1 for badge in passages if badge in allowed)
```
