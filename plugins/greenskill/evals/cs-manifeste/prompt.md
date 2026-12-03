---
name: cs-manifeste
tags: [csharp, commande]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

/greenskill-analyser

Dans `Manifest.cs`, chaque manifeste comporte 20 000 entrées. Le consommateur reçoit uniquement la chaîne finale. La clé de lot est construite une seule fois. Quels constats retiens-tu ?

```csharp
static string Manifest(string site, string day, string[] entries)
{
    string key = site + "/" + day;
    string text = key;
    foreach (string entry in entries)
        text += "\n" + entry;
    return text;
}
```
