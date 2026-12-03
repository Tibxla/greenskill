# GreenSkill

Des skills Claude Code qui repèrent et corrigent le code qui consomme pour rien : concaténations en boucle, appels réseau répétés, lectures de fichier inutiles, allocations superflues. Chaque gain annoncé est mesuré.

Projet réalisé pour le défi **GreenSkill** (éco-conception) de la Nuit de l'Info 2026, proposé par l'IUT de Villetaneuse / Université Sorbonne Paris Nord.

> Travail en cours pendant la nuit du 3 au 4 décembre 2026. Ce README sera complété avec la démo et les résultats chiffrés.

## Installation

Dans Claude Code :

```
/plugin marketplace add Tibxla/greenskill
/plugin install greenskill@greenskill
```

## Utilisation

- `/greenskill-analyser` : analyse le code et classe les structures énergivores par impact.
- « Réduis la consommation de `<fichier ou fonction>` » : analyse puis correction.

## Documentation

- `GLOSSARY.md` : le vocabulaire du projet.
- `docs/adr/` : les décisions et leurs raisons.
- `JOURNAL.md` : le journal de la nuit, agent par agent.

## Licence

MIT
