---
id: ts-polling-page-masquee
langage: typescript
ressource: reseau
statut: non-prouvée
sources:
  - https://github.com/green-code-initiative/creedengo-rules-specifications/blob/main/src/main/rules/GCI536/javascript/GCI536.asciidoc
  - https://html.spec.whatwg.org/multipage/interaction.html#page-visibility
---

# Suspendre les lectures d’affichage quand la page est masquée

## Reconnaître

Une minuterie appelle `fetch` même lorsque la page est masquée. Suivre le
résultat jusqu’à son consommateur. Dans le cas visé, seule la vue visible
s’en sert et une lecture fraîche suffit dès le retour au premier plan.

## Pourquoi ça coûte

Le navigateur peut espacer les échéances en arrière-plan. Chaque échéance qui
se déclenche peut néanmoins atteindre le serveur puis faire décoder une réponse
aussitôt abandonnée. Une requête partie en arrière-plan peut aussi aboutir
après le retour à l’écran et fournir la prochaine valeur affichée.

## Corriger

Tester la visibilité au départ et à la réception. Réutiliser la vérification
de version de la vue si elle écarte déjà les réponses périmées. Ici, les
échéances appellent `refresh` et la reprise déclenche une lecture immédiate.

```ts
// Avant
async function refresh() {
  const item = await loadCurrent()
  if (!document.hidden) displayIfNewer(item)
}

// Après
async function refresh() {
  if (document.hidden) return
  const item = await loadCurrent()
  if (!document.hidden) displayIfNewer(item)
}
document.addEventListener("visibilitychange", refresh)
```

Retirer l’écouteur au démontage de la vue. Dans le cas piégé, une lecture
masquée aboutit au retour et la lecture de reprise obtient la même révision.
Deux lectures visibles sont ensuite livrées en ordre inverse. Comparer toute
la suite des valeurs affichées et compter la requête de reprise.

## Quand ne pas corriger

Préserver les synchronisations, notifications ou renouvellements nécessaires
même en arrière-plan. Une lecture « depuis le dernier curseur » doit rattraper
les changements. Si chaque valeur intermédiaire doit être affichée, une
lecture fraîche au retour peut en sauter une. Vérifier aussi le délai de reprise
toléré et l’ordre attendu quand un retour et une échéance se chevauchent.
