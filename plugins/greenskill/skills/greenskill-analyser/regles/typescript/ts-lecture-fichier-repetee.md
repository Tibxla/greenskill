---
id: ts-lecture-fichier-repetee
langage: typescript
ressource: es
statut: non-prouvée
sources:
  - https://nodejs.org/docs/latest-v24.x/api/fs.html#fsreadfilesyncpath-options
---

# Lire une table de calibrage une fois par traitement

## Reconnaître

Chercher une lecture de fichier dans une boucle sur des tuiles ou des lots.
Résoudre le chemin et vérifier qui peut écrire dans le fichier pendant ce
traitement. Examiner également le consommateur du tampon pour repérer les mutations.

## Pourquoi ça coûte

Chaque appel par chemin rouvre et lit le même fichier. Le cache du système
peut servir les octets depuis la mémoire, mais le processus répète les appels
système. Le cas piégé consomme la table pour chaque tuile et compte les E/S.

## Corriger

Garder le tampon à la portée de l’import courant et le passer au calcul.
Le lot ci-dessous contient au moins une tuile. Si une liste peut être vide,
conserver le comportement initial en différant la lecture jusqu’au premier besoin.

```ts
// Avant
for (const tile of tiles) calibrate(tile, readFileSync(path))

// Après
const table = readFileSync(path)
for (const tile of tiles) calibrate(tile, table)
```

## Quand ne pas corriger

Une configuration rechargée à chaud peut devoir changer entre deux tuiles.
Dans ce cas, définir le moment de relecture avec le propriétaire des données.
Si le calcul écrit dans le tampon, une réutilisation aveugle transmettrait
les modifications à la tuile suivante.
