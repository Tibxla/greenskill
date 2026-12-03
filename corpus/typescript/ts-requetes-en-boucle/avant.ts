type Item = { id: number, valeur: number }

const base = process.env.BANC_URL
async function get(path: string) {
  const response = await fetch(base + path)
  if (!response.ok) throw new Error(`Réponse HTTP ${response.status}`)
  return response.json()
}

// Les écrans du catalogue arrivent par pages de huit fiches.
let checksum = 0
for (let page = 0; page < 240; page++) {
  const ids = Array.from({ length: 8 }, (_, index) => page * 8 + index)
  const items: Item[] = []
  for (const id of ids) items.push(await get(`/item/${id}`))
  for (const item of items) {
    checksum = (Math.imul(checksum, 31) + item.id + item.valeur) >>> 0
  }
}
console.log(checksum)
export {}
