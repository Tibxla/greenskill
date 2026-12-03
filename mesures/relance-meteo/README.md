# Relance météo hors ligne

**Correction abandonnée après trois revues adverses. Aucune PR ouverte.**

Sur trois heures simulées, dont deux heures de coupure signalée, le serveur du banc d’essai compte **124 tentatives au tag et 4 avec la variante**. Les quatre bulletins arrivent aux mêmes minutes. Quand seul le service météo tombe en panne, le compteur reste à **125 dans les deux versions**. [Coupure signalée](./resultat.json) · [Panne du service](./resultat-silencieux.json)

Les deux premières revues ont conduit à écarter l’espacement exponentiel des tentatives. Dans un onglet masqué, un orage disponible à la minute 16 pouvait être signalé à la minute 30. Une autre variante permettait à une actualisation de réussir malgré un indicateur hors ligne, puis la veille météo cessait de relancer le service.

La troisième revue portait sur la variante minimale qui consulte le cache quand `navigator.onLine` vaut `false`. Une reconnexion à 119 s peut rapporter un bulletin calme et repousser la relève de 120 s. Dans la reproduction, l’orage est signalé à 1 020 s au lieu de 120 s. Une requête de reconnexion encore en vol peut elle aussi bloquer la relève. Si le stockage est plein, l’horodatage gardé en mémoire peut empêcher « Actualiser » d’obtenir un nouveau bulletin en ligne. Un arrêt pendant la notification de chargement peut laisser partir une requête et son alerte. Deux démarrages peuvent aussi laisser un minuteur actif après l’arrêt, défaut déjà présent au tag.

Une version sûre devrait conserver les échéances du tag et la possibilité d’actualiser en ligne après un échec d’écriture. Les tests devraient couvrir un bulletin calme juste avant une relève orageuse, une requête anticipée encore en vol à l’échéance et un indicateur de connexion en désaccord avec l’état du service. Il faudrait aussi vérifier qu’un arrêt invalide les réponses en vol et empêche tout départ de requête après la notification, même si la mission a démarré plusieurs fois.

## Scénario de coupure signalée

| Minutes de mission (fin exclue) | État du navigateur et du service météo | Requêtes du tag | Requêtes de la variante |
| --- | --- | ---: | ---: |
| 0 à 30 | En ligne, bulletins aux minutes 0 et 15 | 2 | 2 |
| 30 à 150 | `navigator.onLine === false`, service inaccessible | 120 | 0 |
| 150 à 180 | Événement `online`, bulletins aux minutes 150 et 165 | 2 | 2 |
| **Total** | | **124** | **4** |

## Ce que mesure le banc

Le banc exécute la mission TypeScript de Cockpit Namib avec son chargeur météo, son cache, ses capteurs simulés et ses alertes. L’horloge avance par battements de cinq secondes. Un adaptateur redirige chaque appel à Open-Meteo vers le serveur HTTP local du banc. Pendant la coupure simulée, ce serveur reste joignable pour compter les tentatives et répond HTTP 501. À la reprise, l’adaptateur fournit un bulletin d’orage. Le banc vérifie l’instant de chaque succès, le délai de l’alerte et, toutes les quinze minutes, l’identité du bulletin, de sa source, de son âge, de son état de péremption et du registre des alertes.

**Le gain de 96,77 % suppose que le navigateur signale toute la coupure** et émet `online` dès le retour du service. L’écart type est de 0 requête sur sept répétitions après chauffe. Dans ce scénario, la reconnexion coïncide avec la relance d’une minute du tag. Les deux versions signalent donc l’orage à la minute 150. Un test Vitest vérifie séparément qu’une reconnexion entre deux battements déclenche la requête immédiatement.

Si le navigateur reste en ligne pendant la panne du service, les deux versions tentent une requête par minute après un échec. Dans le scénario témoin, le service revient à 150 min 05 s, sans événement de reconnexion. L’orage est signalé à la minute 151, soit 55 secondes plus tard, et le banc compte **125 requêtes dans chaque version**. Inversement, si le navigateur continue à se déclarer hors ligne alors que le service est revenu, la variante consulte uniquement le cache tant que ce signal persiste. [Résultat du scénario témoin](./resultat-silencieux.json)

Le compteur représente les tentatives de l’application. Sur un appareil déconnecté, le navigateur peut rejeter un appel avant toute transmission radio. La mesure ne chiffre ni les octets mobiles ni l’énergie. Les métriques secondaires incluent le démarrage des programmes et, pour le tag, l’extraction des sources.

## Reproduire la mesure

Depuis la racine de GreenSkill, placer dans `data/tmp/cockpit/` le clone de Cockpit Namib avec les sources locales de la variante minimale abandonnée et le tag disponible. Le programme avant extrait les sources du tag (commit `7d1677b`) dans un dossier temporaire. Le programme après importe les sources du clone. Un clone du seul tag ne contient pas la variante nécessaire à cette comparaison. Les deux programmes utilisent le même scénario, avec Git, tar, Python 3 et Node 24.

```sh
python3 plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py \
  mesures/relance-meteo/avant.mjs mesures/relance-meteo/apres.mjs \
  --ressource reseau --repetitions 7 --json > mesures/relance-meteo/resultat.json

SCENARIO_METEO=silencieux python3 plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py \
  mesures/relance-meteo/avant.mjs mesures/relance-meteo/apres.mjs \
  --ressource reseau --repetitions 7 --json > mesures/relance-meteo/resultat-silencieux.json
```
