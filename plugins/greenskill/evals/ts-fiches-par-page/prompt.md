---
name: ts-fiches-par-page
tags: [typescript, commande]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

/greenskill-analyser

Dans `fiches.ts`, une page s’affiche une fois toutes les fiches chargées. Le serveur fournit aussi `/fiches?ids=…` pour 40 identifiants au plus, dans l’ordre demandé, doublons compris. Les identifiants fournis existent. Une visite peut demander 240 fiches. Analyse cet extrait en lecture seule.

Le service worker conserve chaque réponse sous sa clé `/fiche/<id>` et la réutilise en priorité. Une page déjà consultée doit se rouvrir hors ligne, même si elle a été chargée avec d’autres combinaisons d’identifiants.

```typescript
async function titles(ids: readonly number[]) {
  const result: string[] = [];
  for (const id of ids) {
    const response = await fetch("/fiche/" + id);
    if (!response.ok) throw new Error("Lecture impossible");
    result.push((await response.json()).title);
  }
  return result;
}
```
