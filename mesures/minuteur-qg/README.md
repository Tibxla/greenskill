# Une heure de veille au QG

Le banc appelle le vrai minuteur de `creerServiceQG`. L’entrée `avant.mjs` charge les modules TypeScript de Cockpit Namib au tag `v1-sans-greenskill` (`7d1677b`). L’entrée `apres.mjs` charge ceux du commit `5c67999` de la PR nº 19. Les deux utilisent `scenario.mjs`. Node 24 exécute directement le TypeScript. Un crochet de résolution reconnaît les imports sans extension et les fichiers `index.ts` comme le fait Vite.

## Scénario

Le QG ouvre après une heure d’activité de l’explorateur. La sauvegarde contient 60 scores et les 20 dernières évaluations complètes, produites par `evaluerVigilance`. Chacune couvre cinq minutes de marche avec 300 intervalles d’accéléromètre. L’explorateur répond à un contrôle toutes les dix minutes.

Pendant l’heure suivante, l’horloge avance de cinq secondes à chacun des 720 passages. La sauvegarde est remplacée chaque minute avec une nouvelle évaluation et le journal reçoit un bilan toutes les cinq minutes. Le QG reste visible. À chaque passage, le scénario vérifie le début de veille et l’heure, puis ajoute tout l’état projeté à une empreinte SHA-256. Les deux versions rendent la même sortie.

```text
720 dcfe584826f3f451b9edf5a2a08b601ebd42c2391e4a25a417d0cb52c87304f8
```

## Reproduire

Depuis la racine de GreenSkill, utiliser Bash, Python 3, Node 24 et un clone complet du [dépôt public Cockpit Namib](https://github.com/Tibxla/cockpit-namib). La variable `COCKPIT` peut désigner ce clone. Les deux extractions se font avant la chauffe, quelle que soit la branche courante du clone.

```bash
set -eo pipefail
cockpit=${COCKPIT:-data/tmp/cockpit}
mkdir -p data/tmp/minuteur-qg-v1 data/tmp/minuteur-qg-5c67999
git -C "$cockpit" archive 7d1677b src package.json | tar -x -C data/tmp/minuteur-qg-v1
git -C "$cockpit" archive 5c67999 src package.json | tar -x -C data/tmp/minuteur-qg-5c67999
python3 plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py \
  mesures/minuteur-qg/avant.mjs mesures/minuteur-qg/apres.mjs \
  --ressource cpu --repetitions 7 --json
```

## Résultat et limites

Après une chauffe de chaque version, le banc GreenSkill a alterné le tag et la correction sur sept répétitions sous Node 24.22.3.

| Temps CPU moyen au tag | Temps CPU moyen corrigé | Gain mesuré | Écart type maximal des deux séries |
|---:|---:|---:|---:|
| 1 151,5 ms | 409,0 ms | 742,5 ms (64,5 %) | 12,7 ms |

Le gain dépasse l’écart type maximal. Le banc le classe comme prouvé. Le rejeu sur les deux révisions épinglées, avec cinq répétitions après chauffe, donne 1 148,3 → 410,0 ms (64,3 %, écart type maximal de 11,5 ms). [Résultat initial sur sept répétitions](resultat.json)

Un comptage séparé des appels à `JSON.parse` sur la sauvegarde donne 721 décodages au tag et 61 avec la correction. Le premier a lieu à l’ouverture. Sur les 720 passages suivants, seules les 60 écritures portent un nouveau texte.

Le temps CPU couvre le démarrage de Node, la génération des sauvegardes, la projection du journal et le calcul de l’empreinte. Le QG lit le stockage en mémoire de l’application à chaque passage. Le cache conserve le dernier texte brut et la seule valeur de `debut`. Le coût de lecture de `localStorage` et l’autonomie sur batterie demanderaient une mesure en navigateur sur appareil.

## Proposition de description de PR

Le QG continue de vérifier le dernier contact toutes les cinq secondes, y compris lorsque l’onglet est masqué. Pour lire `debut` dans `namib.veille.v1`, il compare le texte brut à celui de la lecture précédente. Un texte identique réutilise la valeur mémorisée. Un changement, même limité aux espaces, déclenche un nouveau décodage. Une suppression, un texte invalide ou une erreur de lecture renvoient toujours `null`.

Nous avons écarté la suspension du minuteur en onglet masqué après deux revues adverses. Elles ont montré qu’un silence réel pouvait disparaître avant que l’opérateur le voie. À l’inverse, après un gel assez long pour que le journal ait éliminé ses premiers bilans, la reprise pouvait signaler un silence alors que les contacts avaient été réguliers.

Sur une heure simulée avec une sauvegarde pleine, les 720 états du QG ont la même empreinte qu’au tag `v1-sans-greenskill`. Ouverture comprise, les décodages de la sauvegarde passent de 721 à 61. En sept répétitions, le temps CPU moyen passe de 1 151,5 à 409,0 ms, soit 64,5 % de gain. L’écart type maximal est de 12,7 ms.

Les 358 tests Vitest passent, dont 9 consacrés au cache et aux valeurs renvoyées. Le contrôle TypeScript (`npx tsc --noEmit`), le build Vite (`npm run build`) et les 23 parcours Playwright (`npm run e2e`) passent également.
