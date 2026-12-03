type Item = { id: number, valeur: number }

let visible = true
let lastDisplayed = -1
const displayed: number[] = []

async function startRead(revision: number): Promise<Item | undefined> {
  if (!visible) return
  const response = await fetch(`${process.env.BANC_URL}/item/${revision}`)
  if (!response.ok) throw new Error(`Réponse HTTP ${response.status}`)
  return response.json()
}

// Le scénario choisit quand la vue traite chaque réponse HTTP.
async function deliver(pending: Promise<Item | undefined>) {
  const item = await pending
  if (visible && item && item.id > lastDisplayed) {
    displayed.push(item.valeur)
    lastDisplayed = item.id
  }
}

for (let cycle = 0; cycle < 120; cycle++) {
  const base = cycle * 8
  const leaving = startRead(base)
  visible = false
  await deliver(leaving)
  for (let tick = 1; tick <= 4; tick++) {
    await deliver(startRead(base + tick))
  }

  // La révision reste la même entre la dernière échéance masquée et le retour.
  const background = startRead(base + 5)
  visible = true
  const resumed = startRead(base + 5)
  await deliver(background)
  await deliver(resumed)

  const older = startRead(base + 6)
  const newer = startRead(base + 7)
  await deliver(newer)
  await deliver(older)
}
console.log(displayed.join(","))
export {}
