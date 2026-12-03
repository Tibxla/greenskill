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
aussitôt abandonnée. Le cas Node rejoue une suite déterministe de changements
de visibilité et d’échéances, en comptant les requêtes réellement reçues.

## Corriger

Tester la visibilité avant de charger. Au retour au premier plan, déclencher
une actualisation sans attendre une période entière. L’exemple montre le corps
d’une échéance. Le gestionnaire de retour peut appeler le même chargeur.

```ts
// Avant
const item = await load(id)
if (!document.hidden) display(item)

// Après
if (document.hidden) return
const item = await load(id)
if (!document.hidden) display(item)
```

## Quand ne pas corriger

Préserver les synchronisations, notifications ou renouvellements nécessaires
même en arrière-plan. Une lecture « depuis le dernier curseur » doit rattraper
les changements. Si un retour et une échéance peuvent se chevaucher, coordonner
les lectures et empêcher une ancienne réponse d’écraser la plus récente.
