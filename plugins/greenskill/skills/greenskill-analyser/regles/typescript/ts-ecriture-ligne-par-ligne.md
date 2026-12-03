---
id: ts-ecriture-ligne-par-ligne
langage: typescript
ressource: es
statut: non-prouvée
sources:
  - https://nodejs.org/docs/latest-v24.x/api/fs.html#fsappendfilesyncpath-data-options
---

# Regrouper les lignes écrites dans un fichier

## Reconnaître

Un export parcourt des enregistrements et appelle `appendFileSync(path, …)`
pour chaque ligne. Relever le séparateur, l’encodage, l’ordre des lignes et le
mode d’ouverture. Vérifier si un autre lecteur suit le fichier pendant l’export.

## Pourquoi ça coûte

Avec un chemin, chaque ajout entraîne une ouverture et une écriture pour
quelques octets. Changer simplement la boucle en promesses laisse subsister
ces demandes. Le cas piégé relit l’export et compare son empreinte.

## Corriger

Constituer des groupes bornés et vider aussi le dernier groupe incomplet.
Ici, chaque ligne encodée par `line` contient déjà son saut de ligne et sa
taille est bornée. Pour des lignes de tailles variables, borner en octets.

```ts
// Avant
for (const row of rows) appendFileSync(path, line(row))

// Après
let batch: string[] = []
for (const row of rows) {
  batch.push(line(row))
  if (batch.length === 256) {
    appendFileSync(path, batch.join(""))
    batch = []
  }
}
if (batch.length) appendFileSync(path, batch.join(""))
```

## Quand ne pas corriger

Un journal consulté en continu peut devoir rendre chaque événement visible
immédiatement. Examiner la durabilité exigée en cas d’arrêt, la gestion d’un
échec en cours d’écriture et les autres producteurs qui écrivent dans le même
fichier avant de modifier les frontières entre écritures.
