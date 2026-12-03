---
name: py-export-et-suivi
tags: [python, commande]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

/greenskill-analyser

Relis `export.py`. Chaque nuit, le service exporte 80 000 lignes courtes. Le consommateur ouvre l’archive seulement après la fin de l’export. En revanche, il suit le fichier de progression en direct et attend chaque jalon avant de continuer.

```python
def export(rows, archive_path, progress_path):
    with open(archive_path, "w", encoding="utf-8") as archive, open(
        progress_path, "w", encoding="utf-8"
    ) as progress:
        for index, row in enumerate(rows, 1):
            print(row, file=archive, flush=True)
            if index % 1000 == 0:
                print(index, file=progress, flush=True)
```
