type Item = { id: number, valeur: number }

// Le service worker de ce scénario sert d’abord la fiche individuelle en cache.
const cache = new Map<number, Item>()
async function get<T>(path: string, online: boolean): Promise<T> {
  if (!online) throw new Error("Accès réseau hors ligne")
  const response = await fetch(process.env.BANC_URL + path)
  if (!response.ok) throw new Error(`Réponse HTTP ${response.status}`)
  return response.json()
}

async function loadPage(ids: number[], online: boolean) {
  const missing = ids.filter(id => !cache.has(id))
  if (missing.length) {
    const fetched = await get<Item[]>(`/items?ids=${missing.join(",")}`, online)
    for (const item of fetched) cache.set(item.id, item)
  }
  return ids.map(id => cache.get(id)!)
}

let checksum = 0
for (let page = 0; page < 240; page++) {
  const ids = Array.from({ length: 8 }, (_, index) => page * 8 + index)
  // Deux réponses individuelles déjà en cache ont une valeur distincte du serveur.
  const cachedIds = [ids[1], ids[6]]
  for (const id of cachedIds) cache.set(id, { id, valeur: -id })
  const offline = await loadPage(cachedIds, false)
  const mixed = await loadPage(ids, true)
  const revisit = await loadPage(ids.toReversed(), false)
  for (const item of [...offline, ...mixed, ...revisit]) {
    checksum = (Math.imul(checksum, 31) + item.id + item.valeur) >>> 0
  }
}
console.log(checksum)
export {}
