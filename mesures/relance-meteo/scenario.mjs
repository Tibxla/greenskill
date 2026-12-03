import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import { registerHooks } from 'node:module'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { join } from 'node:path'

export const cockpit = fileURLToPath(new URL('../../data/tmp/cockpit/', import.meta.url))

// Vite résout les imports « ./module » et « ./dossier » du cockpit sans extension.
registerHooks({
  resolve(specifier, context, next) {
    if (specifier.startsWith('.') && context.parentURL?.endsWith('.ts')) {
      for (const suffix of ['.ts', '/index.ts']) {
        const url = new URL(specifier + suffix, context.parentURL)
        if (existsSync(url)) return next(url.href, context)
      }
    }
    return next(specifier, context)
  },
})

export async function jouerMission(dossier) {
  const serveur = new URL(process.env.BANC_URL)
  assert.equal(serveur.hostname, '127.0.0.1')
  const charger = nom => import(pathToFileURL(join(dossier, 'src/ui', nom + '.ts')))
  const debut = Date.UTC(2026, 11, 3, 12)
  const minute = 60_000
  const scenario = process.env.SCENARIO_METEO ?? 'reference'
  assert.ok(['reference', 'silencieux'].includes(scenario))
  const repriseSignalee = scenario === 'reference'
  const retourService = debut + 150 * minute + (repriseSignalee ? 0 : 5_000)
  const succes = []
  const alertesOrage = []
  let maintenant = debut
  let battement, cadence
  const reseau = { onLine: true }
  Object.defineProperty(globalThis, 'navigator', { value: reseau, configurable: true })
  globalThis.window = new EventTarget()
  globalThis.document = Object.assign(new EventTarget(), { visibilityState: 'visible', getElementById: () => null })
  Date.now = () => maintenant
  globalThis.setInterval = (action, periode) => {
    battement = action
    cadence = periode
    return 1
  }

  const http = globalThis.fetch
  async function meteoDuBanc(url, options) {
    assert.equal(new URL(url).hostname, 'api.open-meteo.com')
    const m = (maintenant - debut) / minute
    if (m >= 30 && maintenant < retourService) {
      // Le serveur compte le POST et répond 501 (méthode non prise en charge).
      const panne = await http(new URL('/meteo', serveur), { ...options, method: 'POST' })
      assert.equal(panne.status, 501)
      await panne.arrayBuffer()
      return panne
    }
    const reponse = await http(new URL('/item/' + maintenant / 1000, serveur), options)
    assert.equal(reponse.status, 200)
    const { id } = await reponse.json()
    succes.push(m)
    return { ok: true, json: async () => ({ current: { time: id, weather_code: m >= 150 ? 95 : 0 } }) }
  }
  // Le repli sur le cache du cockpit peut intercepter une erreur de l’adaptateur.
  const appelsHttp = []
  globalThis.fetch = (url, options) => {
    const appel = meteoDuBanc(url, options)
    appelsHttp.push(appel)
    return appel
  }

  const { creerMission, bulletinA } = await charger('mission')
  const { creerStore } = await charger('store')
  const { ETAT_INITIAL } = await charger('etat')
  const { creerSon } = await charger('alertes')
  const store = creerStore({ ...ETAT_INITIAL })
  const mission = creerMission(store, creerSon(), {
    etatMule: () => undefined, surPas: () => {},
    surNouvelleAlerte: alerte => {
      if (alerte.type === 'orage') alertesOrage.push(maintenant)
    },
  })
  const observations = []
  await mission.demarrer()
  assert.equal(cadence, 5_000)
  for (; maintenant < debut + 180 * minute; maintenant += cadence) {
    const m = (maintenant - debut) / minute
    if (repriseSignalee && m === 30) reseau.onLine = false
    if (repriseSignalee && m === 150) {
      reseau.onLine = true
      window.dispatchEvent(new Event('online'))
    }
    if (m > 0) battement()
    if (store.lire().meteoChargement) {
      await new Promise(resolve => {
        const desabonner = store.abonner(etat => {
          if (!etat.meteoChargement) { desabonner(); resolve() }
        })
      })
    }
    if (m % 15 === 0) {
      const etat = store.lire()
      const bulletin = bulletinA(etat.bulletin, maintenant)
      observations.push({ minute: m, source: bulletin.source,
        ageMs: bulletin.ageMs, perime: bulletin.perime, meteo: bulletin.meteo, alertes: etat.alertes })
    }
  }
  mission.arreter()
  await Promise.all(appelsHttp)
  assert.deepEqual(succes, repriseSignalee ? [0, 15, 150, 165] : [0, 15, 151, 166])
  const delaisOrageMs = alertesOrage.map(instant => instant - retourService)
  assert.deepEqual(delaisOrageMs, [repriseSignalee ? 0 : 55_000])
  console.log(JSON.stringify({ observations, succes, delaisOrageMs }))
}
