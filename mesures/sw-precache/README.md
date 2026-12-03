# Mise à jour du précache de Cockpit Namib

Le gain est mesuré à partir du tag v1-sans-greenskill, commit 7d1677b. Lorsque Vite régénère son manifeste après une modification du bundle, le précache incrémental évite **4 requêtes sur 7 (57,1 %)**. Le cas à deux fichiers modifiés permet d’isoler le coût du manifeste.

| Fichiers modifiés | Requêtes avant → après | Requêtes évitées | Octets avant → après, hors compression | Octets évités |
|---|---:|---:|---:|---:|
| `index.html` et bundle JavaScript | 7 → 2 | 5 (71,4 %) | 117 414 → 99 697 | 17 717 |
| `index.html`, bundle et `assets-manifest.json` | 7 → 3 | 4 (57,1 %) | 117 414 → 99 882 | 17 532 |

Le serveur HTTP du banc a compté les requêtes. Après une chauffe, les cinq répétitions alternées donnent les mêmes comptes pour les workers des PR nº 13 et nº 18, avec un écart type de zéro requête. Les JSON comparent le tag à la nº 18. Les octets évités sont la somme des tailles des fichiers repris en cache. [Résultat brut à manifeste identique](./resultat.json) · [Résultat brut à manifeste modifié](./resultat-manifeste-modifie.json)

## Inventaire du tag

Une archive du tag a été construite avec `npm ci` et `npm run build` (Node 24.22.3, Vite 8.4.1). Les sept chemins ci-dessous proviennent de `build.integrity` dans le `dist/sw.js` produit. Chaque empreinte SHA-256 a été vérifiée sur le fichier dont la taille figure dans le tableau.

| Fichier à précacher | Octets | Traitement après correction |
|---|---:|---|
| `assets-manifest.json` | 185 | Repris dans le premier scénario, téléchargé dans le second |
| `assets/index-89neZXSs.js` | 97 282 | Téléchargé à sa nouvelle URL |
| `assets/index-ElhKFO8I.css` | 16 353 | Repris |
| `cache.js` | 463 | Repris |
| `icones/namib.svg` | 381 | Repris |
| `index.html` | 2 415 | Téléchargé après changement d’empreinte à la même URL |
| `manifest.webmanifest` | 335 | Repris |

Le huitième fichier de `dist/`, `sw.js` (1 994 octets), est le worker lui-même. Le périmètre couvre les GET de précache pendant l’installation. Le navigateur vérifie séparément le worker et ses imports.

## Construction des deux scénarios

Le build du tag représente la **version à installer** dans les deux scénarios. Pour obtenir une version précédente, un second build du tag ajoute `document.title += " (v0)"` à la fin de `src/ui/main.ts` pendant la transformation Vite. La comparaison des deux inventaires confirme que le bundle change d’URL (ancien fichier `assets/index-1ZBNj7rm.js`, 97 306 octets) et que seuls `index.html` et `assets-manifest.json` changent d’empreinte à URL constante. Le scénario à trois téléchargements reproduit cette différence. Celui à deux téléchargements maintient par hypothèse le manifeste identique dans les deux caches.

Le banc charge `public/sw.js` et son import `public/cache.js` depuis chaque révision. Il déclenche `install` puis `activate` et attend les promesses du worker. Au tag, le worker appelle `cache.addAll`. Dans les PR nº 13 et nº 18, il appelle `installPrecache`. Le stockage en mémoire fournit les opérations de la Cache API. Chaque téléchargement décidé par le worker déclenche un GET vers le serveur HTTP du banc, qui compte les requêtes. En échange du reçu JSON, l’adaptateur fournit un corps déterministe de la taille inventoriée, avec le type MIME du fichier.

Le scénario vérifie les chemins effectivement téléchargés. Après activation, il coupe le réseau, contrôle les sept URL du cache et relit chaque ressource par l’événement `fetch` du worker. Il vérifie son type MIME et le SHA-256 de son corps. Le banc compare ensuite les empreintes de sortie octet par octet.

Les tailles excluent compression, en-têtes et transport. Le calcul utilise les 463 octets du `cache.js` du tag. Lors de la première livraison de la correction, le nouveau `cache.js` change lui aussi et doit être téléchargé.

## Reproduire les mesures

Depuis la racine de GreenSkill, utiliser Bash sous Linux avec Python 3, Node 24 et un clone complet du [dépôt public Cockpit Namib](https://github.com/Tibxla/cockpit-namib). Extraire le worker du tag (`7d1677b`), de la PR nº 13 (`54072b1`) et de la PR nº 18 (`521d572`) avant la chauffe.

```bash
set -eo pipefail
cockpit=${COCKPIT:-data/tmp/cockpit}
for revision in 7d1677b 54072b1 521d572; do
  destination=data/tmp/precache-$revision
  mkdir -p "$destination"
  git -C "$cockpit" archive "$revision" public/sw.js public/cache.js package.json | tar -x -C "$destination"
done

for revision in 54072b1 521d572; do
  for manifeste in identique modifie; do
    SW_PRECACHE_REVISION=$revision SW_PRECACHE_MANIFESTE=$manifeste \
      python3 plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py \
        mesures/sw-precache/avant.mjs mesures/sw-precache/apres.mjs \
        --ressource reseau --repetitions 5 --json
  done
done
```

## Proposition de description de PR pour Cockpit Namib

À chaque mise à jour, le service worker retéléchargeait toutes les ressources du précache. Il reprend désormais une réponse de l’ancien cache après vérification de son URL, de son type MIME et du SHA-256 de son corps. Une réponse redirigée, illisible ou périmée entraîne la recherche d’une autre copie, puis un téléchargement si nécessaire. Avec la PR nº 18, un échec de publication conserve la référence et le contenu du cache précédent. La réouverture hors ligne dépend des ressources déjà présentes dans ce cache.

Le gain est mesuré à partir du tag v1-sans-greenskill, commit 7d1677b. Pour une mise à jour qui change l’accueil, le bundle JavaScript et le manifeste Vite, le banc GreenSkill compte **7 → 3 requêtes de précache (−57,1 %)**. Les quatre fichiers repris représentent **17 532 octets** avant compression. À manifeste identique, le compte passe de **7 à 2 (−71,4 %)**, soit **17 717 octets** évités. Les deux scénarios donnent un écart type nul sur les cinq répétitions du banc publié et produisent le même cache final avant et après correction.

Sur la branche rebasée, les 343 tests Vitest, la vérification TypeScript, le build de production et les 23 parcours Chromium passent. Les parcours couvrent notamment l’ouverture des six écrans, le retour hors ligne après l’échec d’une mise à jour et la réparation d’un accueil redirigé et d’un module servi en texte brut.
