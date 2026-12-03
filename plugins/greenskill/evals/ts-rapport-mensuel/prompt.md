---
name: ts-rapport-mensuel
tags: [typescript, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

Réduis la consommation de ce code. Pour cette revue, arrête-toi au diagnostic et indique par quoi commencer.

Dans `rapport.ts`, chaque rapport reçoit un instantané JSON valide de 2 Mio, 8 000 indices valides et une série non vide de 500 étiquettes courtes. Le motif, valide, varie d’un rapport à l’autre.

```typescript
function report(raw: string, indices: number[], labels: string[], pattern: string) {
  let total = 0;
  for (const index of indices) {
    total += JSON.parse(raw).prices[index];
  }
  let accepted = 0;
  for (const label of labels) {
    if (new RegExp(pattern).test(label)) accepted++;
  }
  return { total, accepted };
}
```
