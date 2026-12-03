# Temps CPU de la liaison explorateur–QG

**Correction abandonnée après revue.** Sur 1 536 émissions avec des journaux pleins et un stockage en mémoire, la variante de Cockpit Namib réduit le temps CPU moyen de **21,02 %**. Dans `liaison.ts`, elle réutilise les journaux décodés lors du calcul de la séquence. Or la relecture dans `save` permet au QG de tenir compte d’une écriture concurrente et de décider s’il peut sauvegarder le message.

## Trois constats de la revue

1. **Un onglet peut effacer un accusé écrit par un autre.** Entre le calcul de la séquence et la sauvegarde d’un ordre, un second onglet enregistre un accusé dans la clé QG. Le tag `v1-sans-greenskill` relit cette clé dans `save` et conserve les deux messages dans l’ordre `[accusé, ordre]`. La variante écrit `[ordre]` à partir de sa copie antérieure. Le QG affiche de nouveau l’alerte acquittée.
2. **Une panne transitoire change la décision d’écriture et le signalement.** Si la lecture de la clé QG réussit au calcul de la séquence puis échoue dans `save`, le tag appelle `report` et renonce à écrire. La variante écrit et `erreurJournal()` reste à `null`. Dans le sens inverse, si la lecture échoue puis redevient possible avant la sauvegarde, le tag persiste le message dès cette émission. La variante le garde en mémoire jusqu’à une émission ultérieure.
3. **Une alerte acquittée peut réapparaître après la rotation du journal.** Le QG connaît l’identifiant de l’alerte. Si la première lecture de la clé explorateur échoue pendant l’acquittement, la variante réutilise cet échec et persiste l’accusé seul. Le tag relit la clé du pair, y retrouve l’alerte et persiste les deux messages. Après 64 messages QG supplémentaires et une réouverture, l’alerte réapparaît avec la variante et reste acquittée avec le tag.

## Portée de la mesure

Le banc simule 48 sorties indépendantes. Les deux clés contiennent initialement les mêmes 64 bilans. Pendant la fermeture du QG, l’explorateur émet 16 bilans et 8 alertes par sortie. À sa réouverture, le QG acquitte les 8 alertes. Le stockage en mémoire répond à chaque lecture et le canal collecte les émissions. Aucun autre onglet n’écrit entre la lecture et la sauvegarde.

Après un passage de chauffe, le banc a mesuré le temps CPU du processus Node 24.22.3 sur sept répétitions par version, démarrage et calcul de l’empreinte compris. [Résultat JSON](./resultat.json)

| CPU moyen du tag | CPU moyen de la variante abandonnée | Gain relatif | Plus grand écart type des deux séries |
|---:|---:|---:|---:|
| 587,54 ms | 464,05 ms | 21,02 % | 11,02 ms |

Les deux versions produisent la même empreinte SHA-256 sur ce scénario. Elle couvre les messages diffusés dans l’ordre et le contenu final des deux clés pour chacune des 48 sorties.

```text
238fac531400a84977a04de45bd95424a5a77566a98fc4f89c5be732d91d4fd6
```

La revue a reproduit la baisse sur sept répétitions (576,0 à 461,4 ms, soit 19,9 %). Dans une variante du scénario où le QG reçoit les messages et recalcule sa vue, le gain tombe à 10,7 %. Les 21,02 % caractérisent donc les émissions sur journaux pleins avec le stockage en mémoire.

## Reproduire la mesure

Les programmes importent les modules TypeScript conservés dans `sources/`. La version avant provient du tag `v1-sans-greenskill` (commit `7d1677b`) et la version après de la branche abandonnée `greenskill/json-liaison`. Les extensions des imports ont été adaptées pour Node. Depuis la racine de GreenSkill, sous Linux avec Node 24 et Python 3, exécuter le banc sans installation npm.

```sh
python3 plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py \
  mesures/json-liaison/avant.mjs mesures/json-liaison/apres.mjs \
  --ressource cpu --repetitions 7 --json
```
