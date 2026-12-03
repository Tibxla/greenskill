---
id: py-vidage-tampon-par-ligne
langage: python
ressource: es
statut: non-prouvée
sources:
  - https://docs.python.org/3.14/library/io.html#io.IOBase.flush
  - https://docs.python.org/3.14/library/io.html#io.BufferedWriter
---

# Vider le tampon après chaque ligne d’un export

## Reconnaître

Dans une boucle qui écrit un fichier ordinaire, repérer `flush()` juste après
`write()`, ou `print(..., file=stream, flush=True)`. Vérifier quand le premier
lecteur ouvre ce fichier et ce qu’il doit retrouver si le producteur s’arrête
brutalement. Dans le cas piégé, il attend la fermeture normale de l’export.

## Pourquoi ça coûte

Le flux tamponné peut rassembler plusieurs lignes avant de demander une
écriture au noyau. Un vidage après chaque ligne courte multiplie ces appels
pour le même contenu final. Le nombre d’octets du fichier reste identique.

## Corriger

Si seul l’export terminé est consommé, laisser le tampon se remplir. La
fermeture normale du fichier transmet les derniers octets au noyau.
Conserver le séparateur de lignes.

```python
# Avant
with path.open("w", encoding="utf-8") as stream:
    for row in rows:
        print(row, file=stream, flush=True)

# Après
with path.open("w", encoding="utf-8") as stream:
    for row in rows:
        print(row, file=stream)
```

## Quand ne pas corriger

Un lecteur qui suit le fichier en direct peut attendre chaque ligne pour
continuer. Préserver les vidages qui délimitent des échanges ou précèdent
une synchronisation explicite sur disque. Un journal de reprise peut aussi
exiger chaque ligne complète, même si son premier lecteur arrive après l’arrêt
du producteur. Par exemple, `os._exit(1)` après `write("ok\n")` court-circuite
la fermeture du bloc `with` et la ligne encore en tampon est perdue. Garder
le `flush()` après chaque ligne nécessaire à la reprise. Un vidage périodique
convient si le lecteur accepte le délai et si la reprise tolère la perte des
lignes accumulées depuis le dernier vidage.
