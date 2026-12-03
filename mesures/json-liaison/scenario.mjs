import { createHash } from 'node:crypto'

const bilan = {
  type: 'etat', vigilance: { score: 90, level: 'bon', trend: 'stable' },
  medianReactionMs: 300, activityIndex: 50, cadencePerMinute: 45,
  position: { latitude: -24, longitude: 15 }, alerts: [],
}
const cle = role => 'namib.teleassistance.v1.' + role
const intervalle = 10 * 60_000
const depart = Date.UTC(2026, 11, 3)
const historique = JSON.stringify(Array.from({ length: 64 }, (_, i) => ({
  id: 'explorateur-' + (i + 1), from: 'explorateur', sequence: i + 1,
  at: depart + i * intervalle, payload: bilan,
})))

export function simulerSorties(creerLiaisonQG) {
  const empreinte = createHash('sha256')
  for (let sortie = 0; sortie < 48; sortie++) {
    // Les deux vues ont reçu les 64 premiers bilans avant la fermeture du QG.
    const valeurs = new Map([[cle('explorateur'), historique], [cle('qg'), historique]])
    const stockage = {
      lire: key => valeurs.get(key) ?? null,
      ecrire: (key, json) => valeurs.set(key, json),
    }
    let instant = depart + 64 * intervalle
    let id = 0
    const options = {
      stockage, horloge: { maintenant: () => instant }, createId: () => sortie + '-' + ++id,
      canal: {
        postMessage: message => empreinte.update(JSON.stringify(message)),
        addEventListener() {}, removeEventListener() {},
      },
    }
    const explorateur = creerLiaisonQG(options)
    for (let i = 0; i < 8; i++) {
      explorateur.emettre(bilan)
      instant += intervalle
      explorateur.emettre(bilan)
      explorateur.emettre({ type: 'alerte', text: 'Chaleur au camp.' })
      instant += intervalle
    }
    explorateur.fermer()

    // À sa réouverture, le QG acquitte les alertes dans l’ordre du journal.
    const qg = creerLiaisonQG({ ...options, role: 'qg' })
    const ids = qg.journal().filter(m => m.payload.type === 'alerte').map(m => m.id)
    if (ids.length !== 8) throw new Error('Huit alertes attendues à la réouverture du QG.')
    for (const id of ids) qg.emettre({ type: 'accuse', messageId: id })
    for (const json of valeurs.values()) empreinte.update(json)
    qg.fermer()
  }
  console.log(empreinte.digest('hex'))
}
