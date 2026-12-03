type Item = { id: number, valeur: number }

async function refresh(visible: boolean, id: number) {
  // En arrière-plan, le résultat de la requête est jeté.
  const response = await fetch(`${process.env.BANC_URL}/item/${id}`)
  if (!response.ok) throw new Error(`Réponse HTTP ${response.status}`)
  const item: Item = await response.json()
  if (visible) return item
}

// Chaque pas représente une échéance de la minuterie ou le retour au premier plan.
let checksum = 0
for (let tick = 0; tick < 1440; tick++) {
  const visible = tick % 4 === 0
  const displayed = await refresh(visible, tick % 71)
  if (displayed) checksum = (Math.imul(checksum, 31) + displayed.valeur) >>> 0
}
console.log(checksum)
export {}
