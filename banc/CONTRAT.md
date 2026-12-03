# Contrat du corpus et du banc d'essai

Ce contrat lie les lots qui écrivent des règles et des cas piégés à celui qui écrit le banc. Il est fixé par l'orchestrateur et ne change que par une PR dédiée.

## Identifiants

- Un `id` est unique **tous langages confondus**, en kebab-case, préfixé par le langage : `ts-`, `py-`, `java-`, `cs-`. Exemple : `ts-json-parse-repete`.
- Le même `id` nomme la règle, le dossier du cas et l'entrée de `banc/resultats.json`.

## Règle

- Chemin : `plugins/greenskill/skills/greenskill-analyser/regles/<langage>/<id>.md`, avec `<langage>` parmi `typescript`, `python`, `java`, `csharp`.
- Aucun autre fichier `.md` sous `regles/<langage>/` : pas de README ni d'index dans ces dossiers.
- Frontmatter YAML, clés en début de ligne et sans guillemets autour du statut :

```yaml
---
id: ts-json-parse-repete
langage: typescript
ressource: cpu
statut: non-prouvée
sources:
  - https://…
---
```

- `ressource` vaut `cpu`, `memoire`, `es` ou `reseau`.
- Les lots de catalogue livrent **toutes** leurs règles en `statut: non-prouvée`. Seule l'étape de preuve, qui lance le banc sur tout le corpus, passe une règle en `statut: prouvée`.
- Le corps contient les sections `## Reconnaître`, `## Pourquoi ça coûte`, `## Corriger` (avec un exemple avant/après court) et `## Quand ne pas corriger`.

## Cas piégé

Dossier `corpus/<langage>/<id>/` :

- `avant.<ext>` et `apres.<ext>` : deux programmes complets au même comportement observable ;
- `cas.json` : `{"id": "…", "langage": "…", "ressource": "cpu|memoire|es|reseau"}`.

Règles communes :

- **Sortie standard identique** entre `avant` et `apres`, déterministe d'une exécution à l'autre : aucun temps, aucune adresse, aucun aléa non initialisé. Le banc compare les deux sorties octet par octet. Une ligne de résumé (une somme, un compte, une empreinte) suffit.
- Aucune dépendance à installer : bibliothèque standard seulement.
- Les données sont générées par le programme lui-même, de façon déterministe.
- Durée d'une exécution entre 0,2 et 3 s environ, pic mémoire sous 1 Go.
- Fichiers : seulement dans le dossier courant, qui est un dossier de travail vide fourni par le banc (variable `BANC_DIR`, égale au dossier courant).
- Réseau : seulement vers le serveur factice local du banc, dont l'URL de base est dans `BANC_URL` (par exemple `http://127.0.0.1:8765`). Jamais Internet.

Lancement par langage (la compilation se fait hors mesure) :

| Langage | Fichiers | Compilation | Exécution mesurée |
|---|---|---|---|
| `typescript` | `avant.ts`, `apres.ts` | aucune | `node avant.ts` (Node 24, suppression des types : syntaxe effaçable seulement, pas d'`enum` ni de `namespace` ; modules intégrés par `node:`) |
| `python` | `avant.py`, `apres.py` | aucune | `python3 avant.py` (CPython 3.14) |
| `java` | `avant.java`, `apres.java` | `javac -d <dossier> avant.java` | `java -cp <dossier> Main` : la classe principale s'appelle `Main` et n'est **pas** `public` (Java 25) |
| `csharp` | `avant.cs`, `apres.cs` | construction du programme à fichier unique (.NET 10, `dotnet build avant.cs`) | exécution du binaire construit ; instructions de premier niveau, aucun paquet NuGet |

## Serveur factice

Lancé par le banc sur `127.0.0.1`, il répond à toute requête `GET` :

- `GET /item/<n>` → `{"id": <n>, "valeur": <n*2>}` ;
- `GET /items?ids=1,2,3` → le tableau des objets correspondants, dans l'ordre demandé ;
- tout autre chemin → `{"ok": true, "path": "<chemin>"}`.

Il compte les requêtes reçues ; le banc lit ce compte après chaque exécution.

## Mesures

Pour chaque exécution, le banc relève :

| Métrique | Unité | Ressource dont c'est la mesure principale |
|---|---|---|
| temps CPU (utilisateur + système) | ms | `cpu` |
| pic de mémoire résidente (RSS) | Ko | `memoire` |
| appels système d'E/S sur fichier | appels | `es` |
| requêtes reçues par le serveur factice | requêtes | `reseau` |

Le gain se calcule sur la métrique principale de la ressource déclarée dans `cas.json` : `gain_pct = (mesure_avant − mesure_apres) / mesure_avant × 100`, sur la moyenne d'au moins 5 répétitions (après un tour de chauffe, avant et après alternés). `ecart_type` est le plus grand des deux écarts types (avant, après), dans l'unité de la mesure. La règle est **prouvée** si `repetitions ≥ 5`, `gain_pct > 0` et `mesure_avant − mesure_apres > ecart_type`.

Le cœur du banc vit dans le plugin (`plugins/greenskill/skills/greenskill-mesurer/`), car seul le dossier du plugin est copié chez l'utilisateur. `banc/lancer.sh [langage] [id]` l'enveloppe pour parcourir le corpus et écrire `banc/resultats.json` et `docs/resultats.md`.
