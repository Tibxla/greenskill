---
id: ts-ecouteur-apres-demontage
langage: typescript
ressource: memoire
statut: non-prouvée
sources:
  - https://dom.spec.whatwg.org/#interface-eventtarget
  - https://nodejs.org/docs/latest-v24.x/api/events.html#eventtarget-and-event-api
---

# Retirer l’écouteur quand sa vue est démontée

## Reconnaître

Un composant enregistre une fermeture sur une cible qui survit à la vue,
comme `window` ou un bus partagé. Suivre les références capturées puis le
chemin de démontage, y compris lors d’un changement de page. Un drapeau
`visible` qui neutralise le rappel peut masquer la fuite dans les tests.

## Pourquoi ça coûte

Tant que le bus retient le rappel, les données de la vue capturées par ce
rappel restent accessibles. Dans le cas piégé, les visites successives
retiennent chacune un tableau de mesures et le pic RSS augmente.

## Corriger

Conserver la référence exacte du rappel et la même valeur de `capture`.
Le démontage suivant libère l’inscription. Si plusieurs écouteurs partagent
le même cycle de vie, un `AbortSignal` commun permet aussi de les retirer.

```ts
// Avant
bus.addEventListener("refresh", refresh)
return () => { visible = false }

// Après
bus.addEventListener("refresh", refresh)
return () => {
  visible = false
  bus.removeEventListener("refresh", refresh)
}
```

## Quand ne pas corriger

Un écouteur global peut devoir fonctionner pendant toute la session. Si sa
cible disparaît elle aussi au démontage et qu’aucune racine ne les retient,
le ramasse-miettes peut récupérer le groupe. Vérifier qu’une nouvelle visite
réinstalle le rappel et que les autres vues continuent à recevoir l’événement.
