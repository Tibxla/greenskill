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
lecteur ouvre ce fichier. Dans le cas piégé il attend la fin de l’export.

## Pourquoi ça coûte

Le flux tamponné peut rassembler plusieurs lignes avant de demander une
écriture au noyau. Un vidage après chaque ligne courte multiplie ces appels
pour le même contenu final. Le nombre d’octets du fichier reste identique.

## Corriger

Laisser le tampon se remplir. À la sortie du bloc `with`, la fermeture du
fichier transmet aussi les derniers octets. Conserver le séparateur de lignes.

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
une synchronisation explicite sur disque. Un vidage périodique convient si
le délai de visibilité est connu et accepté par le lecteur.
