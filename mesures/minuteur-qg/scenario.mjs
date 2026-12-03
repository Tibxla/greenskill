import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { statSync } from 'node:fs'
import { registerHooks } from 'node:module'
import { mock } from 'node:test'

// Vite accepte les imports TypeScript sans extension et les index de dossier.
registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier.startsWith('.') && !specifier.endsWith('.ts')) {
      const fichier = new URL(specifier, context.parentURL)
      const dossier = statSync(fichier, { throwIfNoEntry: false })?.isDirectory()
      return nextResolve(specifier + (dossier ? '/index.ts' : '.ts'), context)
    }
    return nextResolve(specifier, context)
  },
})

export async function simulerHeureQG(source) {
  const { creerServiceQG } = await import(new URL('ui/qg.ts', source))
  const { evaluerVigilance, creerEtatQG } = await import(new URL('domaine/teleassistance/index.ts', source))
  const { stockage } = await import(new URL('ui/navigateur.ts', source))
  const { CLE_VEILLE } = await import(new URL('ui/veille.ts', source))
  const minute = 60_000
  const ouverture = Date.UTC(2026, 11, 3, 18)
  const debut = ouverture - 60 * minute
  const sauvegarde = {
    debut, prompts: [], active: null, prochaine: null, historique: [],
    evaluations: [], ordre: { status: 'aucun' }, dernierContact: null,
  }
  const journal = []

  function evaluerMinute(at) {
    const rang = (at - debut) / minute
    if (rang % 10 === 0) {
      const appearedAt = at - 2000
      sauvegarde.prompts.push({ appearedAt, answeredAt: appearedAt + 1200, deadlineAt: appearedAt + 15_000 })
      sauvegarde.prochaine = appearedAt + 10 * minute
    }
    const acceleration = Array.from({ length: 301 }, (_, i) => ({
      at: at - (300 - i) * 1000, magnitude: 9.2 + i % 2,
    }))
    const bilan = evaluerVigilance({
      prompts: sauvegarde.prompts, motion: { acceleration }, history: sauvegarde.historique,
    }, { maintenant: () => at })
    sauvegarde.historique.push({ at, score: bilan.score })
    sauvegarde.historique = sauvegarde.historique.slice(-60)
    sauvegarde.evaluations.push(bilan)
    sauvegarde.evaluations = sauvegarde.evaluations.slice(-20)
    if (rang % 5 === 0) {
      const sequence = journal.length + 1
      journal.push({ id: 'explorateur-' + sequence, sequence, at, from: 'explorateur',
        payload: creerEtatQG(bilan, null, []) })
      stockage.ecrire('namib.teleassistance.v1.explorateur', JSON.stringify(journal))
    }
  }

  for (let at = debut + minute; at <= ouverture; at += minute) evaluerMinute(at)
  assert.equal(sauvegarde.evaluations.length, 20)
  assert.ok(sauvegarde.evaluations.every(e => e.coverage.acceleration.length === 300))
  stockage.ecrire(CLE_VEILLE, JSON.stringify(sauvegarde))

  globalThis.window = new EventTarget()
  globalThis.document = Object.assign(new EventTarget(), { hidden: false })
  globalThis.BroadcastChannel = EventTarget
  mock.timers.enable({ apis: ['Date', 'setInterval'], now: ouverture })
  const { store } = creerServiceQG()
  const empreinte = createHash('sha256')
  let passages = 0
  store.abonner(etat => {
    passages++
    assert.equal(etat.debut, debut)
    assert.equal(etat.maintenant, ouverture + passages * 5000)
    empreinte.update(JSON.stringify(etat))
  })
  for (let pas = 1; pas <= 720; pas++) {
    if (pas % 12 === 0) {
      evaluerMinute(ouverture + pas * 5000)
      stockage.ecrire(CLE_VEILLE, JSON.stringify(sauvegarde))
    }
    mock.timers.tick(5000)
  }
  mock.timers.reset()
  assert.equal(passages, 720)
  console.log(passages, empreinte.digest('hex'))
}
