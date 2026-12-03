---
id: ts-fichier-entier-en-memoire
langage: typescript
ressource: memoire
statut: non-prouvée
sources:
  - https://nodejs.org/docs/latest-v24.x/api/fs.html#fscreatereadstreampath-options
  - https://nodejs.org/docs/latest-v24.x/api/crypto.html#hashupdatedata-inputencoding
---

# Calculer une empreinte de fichier par blocs

## Reconnaître

Repérer un `readFile` ou `readFileSync` dont le résultat est immédiatement
fourni à un consommateur incrémental. Une vérification d’intégrité d’un paquet
hors ligne n’a besoin que des octets successifs, dans leur ordre d’origine.

## Pourquoi ça coûte

La lecture intégrale rend tous les octets résidents en même temps. Le tampon
s’ajoute à la mémoire de Node. Un flux borné permet de recycler les blocs
déjà traités. Suivre le pic RSS, qui inclut les tampons hors du tas JavaScript.

## Corriger

Alimenter une seule instance du hachage avec les blocs binaires successifs.
Attendre la fin de la lecture avant de publier le résultat et propager les
erreurs de lecture. Les deux chemins hachent exactement les mêmes octets.

```ts
// Avant
const hash = createHash("sha256")
hash.update(readFileSync(path))
return hash.digest("hex")

// Après
const hash = createHash("sha256")
for await (const chunk of createReadStream(path)) hash.update(chunk)
return hash.digest("hex")
```

## Quand ne pas corriger

Vérifier que l’appelant accepte un résultat asynchrone. Pour conserver une
interface synchrone, lire avec `readSync` dans un tampon réutilisable, hacher
les seuls octets lus puis fermer le descripteur dans un bloc `finally`.
Un format à accès aléatoire peut exiger un index ou des lectures positionnées.
Un décodeur textuel doit conserver les caractères scindés entre deux blocs.
Pour un fichier court et borné, mesurer d’abord le surcoût du flux. Éviter
d’accumuler les blocs dans une liste, ce qui recréerait la rétention initiale.
