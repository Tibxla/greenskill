---
name: cs-solde-des-comptes
tags: [csharp, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

Rends ce code plus sobre en CPU. Pour cette revue, reste en lecture seule.

Dans `Soldes.cs`, amounts est un tableau stable de deux millions de montants. Il s’agit de LINQ sur des objets. Le rapport retourne (0, 0) en l’absence de montant négatif.

```csharp
using System.Linq;

static (int, long) Debits(int[] amounts)
{
    var negative = amounts.Where(amount => amount < 0);
    return (negative.Count(), negative.Sum(amount => (long)amount));
}
```
