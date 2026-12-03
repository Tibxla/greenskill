---
name: cs-archive-par-lot
tags: [csharp, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

Ce code consomme trop de ressources. Analyse `Archive.cs` sans toucher aux fichiers.

Chaque lot peut contenir de zéro à 70 000 lignes courtes. Un seul processus écrit, le lecteur attend la fin et un lot vide doit laisser le répertoire intact.

```csharp
using System.IO;

static void Archive(string path, string[] lines)
{
    foreach (var line in lines)
        File.AppendAllText(path, line + "\n");
}
```
