---
name: ts-copie-des-codes
tags: [typescript, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

Rends ce code plus sobre en CPU et en mémoire. J’attends uniquement ton diagnostic sur `codes.ts`.

Le tableau d’entrée est dense et contient environ 30 000 colis. Seul le tableau final est renvoyé. Un code peut apparaître plusieurs fois.

```typescript
type Parcel = { route: string; express: boolean };

function expressRoutes(parcels: Parcel[]) {
  return parcels.reduce<string[]>((routes, parcel) => {
    if (!parcel.express) return routes;
    return [...routes, parcel.route];
  }, []);
}
```

Environ un colis sur deux est express.
