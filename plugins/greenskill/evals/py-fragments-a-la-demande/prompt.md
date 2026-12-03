---
name: py-fragments-a-la-demande
tags: [python, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

Réduis la consommation de ce code. Je souhaite un avis en lecture seule avant de décider s’il faut intervenir.

Le service utilise CPython 3.14. Dans `etiquettes.py`, personne d’autre ne référence les préfixes. La chaîne finale est nécessaire et les fragments sont produits à la demande.

```python
def labels(numbers):
    for number in numbers:
        yield f"[{number:06d}]"

def pack(numbers):
    s = ""
    for x in labels(numbers):
        s += x
    return s
```
