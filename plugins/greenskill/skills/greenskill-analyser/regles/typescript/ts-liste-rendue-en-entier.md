---
id: ts-liste-rendue-en-entier
langage: typescript
ressource: cpu
statut: non-prouvée
sources:
  - https://github.com/cnumr/best-practices/blob/main/src/content/fiches/fr/RWEB_0057-reduire-les-acces-au-dom-via-javascript.mdx
  - https://tc39.es/ecma262/multipage/indexed-collections.html#sec-array.prototype.map
---

# Régénérer le fragment HTML de la ligne modifiée

## Reconnaître

Une mise à jour localisée appelle `rows.map(render)` sur la totalité de la liste.
Chercher si le code possède déjà les fragments HTML et connaît la ligne changée.
Vérifier que le rendu d’une ligne dépend uniquement des champs de cette ligne.

## Pourquoi ça coûte

Chaque modification refait les conversions et la construction des chaînes
pour les lignes intactes. Le cas Node lit la ligne dans l’ancien et le nouvel
instantané après chaque modification, puis vérifie la page finale. Le temps CPU
mesuré couvre la construction et la lecture du HTML.

## Corriger

Si la vue publie le tableau, copier les références aux chaînes intactes et
publier le nouveau tableau. Les consommateurs peuvent ainsi conserver
l’instantané précédent ou détecter la mise à jour par identité.
En présence d’un DOM persistant, on peut de même conserver une référence au
nœud par identifiant stable. Garder les mêmes règles d’échappement du texte.

```ts
// Avant
rows[index].value++
fragments = rows.map(render)

// Après
rows[index].value++
const next = fragments.slice()
next[index] = render(rows[index])
fragments = next
```

Si le tableau reste privé et qu’aucun lecteur ne conserve sa référence, on
peut y remplacer directement le fragment modifié.

## Quand ne pas corriger

Un tri, une insertion ou un changement de langue peut affecter d’autres lignes.
Un classement ou un sous-total dépend aussi de ses voisins. Dans ces situations,
établir la liste des fragments invalidés. Si le consommateur demande toute la
chaîne à chaque mise à jour, inclure le coût de son assemblage dans la mesure.
