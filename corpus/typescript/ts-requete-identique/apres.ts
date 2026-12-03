type Item = { id: number, valeur: number }

async function load(id: number): Promise<Item> {
  const response = await fetch(`${process.env.BANC_URL}/item/${id}`)
  if (!response.ok) throw new Error(`Réponse HTTP ${response.status}`)
  return response.json()
}

async function renderReport() {
  const items = new Map<number, Item>()
  async function lookup(id: number) {
    const cached = items.get(id)
    if (cached) return cached
    const item = await load(id)
    items.set(id, item)
    return item
  }
  let checksum = 0
  // Trois vues du même lot immuable consultent les fiches dans un ordre différent.
  for (let view = 0; view < 3; view++) {
    for (let row = 0; row < 384; row++) {
      const id = (row + view * 7) % 384
      const item = await lookup(id)
      checksum = (Math.imul(checksum, 31) + item.id + item.valeur) >>> 0
    }
  }
  return checksum
}
console.log(await renderReport())
export {}
