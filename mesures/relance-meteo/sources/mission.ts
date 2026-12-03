/**
 * Service du cockpit : météo Open-Meteo (au plus une requête toutes les 15 min),
 * simulateur des capteurs et registre des alertes. Il ne tourne que dans l’onglet
 * qui tient le rôle d’explorateur.
 */
import {
  chargerMeteo, creerSimulateur, evaluerAlertes, meteoPerimee,
  type Alerte, type BulletinMeteo, type Capteurs, type EtatMule, type Scenario,
} from '../domaine/cockpit'
import { signalerAlerte, type Son } from './alertes'
import type { EtatApp } from './etat'
import { heure } from './format'
import { acquitterAlerte, doitInterrogerMeteo, fusionnerAlertes, INTERVALLE_METEO_MS, type EntreeAlerte } from './logique'
import { ecrireJson, fetchHorsLigne, fetchMeteo, horloge, lireJson, stockage } from './navigateur'
import type { Store } from './store'

const CLE_REQUETE = 'namib.meteo.derniere-requete'
export const CLE_ALERTES = 'namib.alertes.v1'
/** Graine choisie pour qu’aucun serpent aléatoire ne surgisse dans les vingt premières minutes. */
const GRAINE = 2026
const PAS_NORMAL_MS = 20_000
const PAS_RAPATRIEMENT_MS = 5_000
const RELANCE_MS = 60_000

/** Âge et péremption recalculés à l’instant donné, pour l’affichage. */
export function bulletinA(bulletin: BulletinMeteo, maintenant: number): BulletinMeteo {
  const reference = bulletin.meteo.instantReference
  return reference === undefined ? bulletin
    : { ...bulletin, ageMs: Math.max(0, maintenant - reference), perime: meteoPerimee(bulletin.meteo, maintenant) }
}

export interface LiensMission {
  surNouvelleAlerte(alerte: Alerte): void
  etatMule(): EtatMule | undefined
  surPas(capteurs: Capteurs): void
}

export function creerMission(store: Store<EtatApp>, son: Son, liens: LiensMission) {
  const simulateur = creerSimulateur({ graine: GRAINE, horloge })
  let dernierPas = 0
  let minuterie: ReturnType<typeof setInterval> | undefined
  let generation = 0
  let requete: Promise<boolean> | null = null
  let derniereTentative = -Infinity

  function derniereRequete(): number | null {
    const valeur = Number(stockage.lire(CLE_REQUETE))
    const enMemoire = store.lire().derniereRequeteMeteo
    return Number.isFinite(valeur) && valeur > 0 ? Math.max(valeur, enMemoire ?? 0) : enMemoire
  }

  async function lireCache(): Promise<void> {
    try {
      const bulletin = await chargerMeteo({ fetch: fetchHorsLigne, stockage, horloge })
      store.maj({ bulletin })
    } catch { /* Aucun bulletin en cache. */ }
  }

  /** Actualise le bulletin si la cadence le permet. Hors ligne, seul le cache est consulté. */
  function actualiserMeteo(motif: 'demarrage' | 'periodique' | 'demande' | 'reconnexion'): Promise<boolean> {
    if (requete) return requete
    const horsLigne = navigator.onLine === false
    const reconnexion = motif === 'reconnexion'
    const maintenant = horloge.maintenant()
    const { bulletin } = store.lire()
    // La reconnexion ajoute un essai sans décaler la relève prévue en cas d'échec.
    if (reconnexion ? horsLigne : maintenant - derniereTentative < RELANCE_MS) return Promise.resolve(false)
    if (!doitInterrogerMeteo({ bulletin: bulletin && bulletinA(bulletin, maintenant),
      derniereRequete: derniereRequete(), maintenant, motif: reconnexion ? 'periodique' : motif })) {
      return Promise.resolve(false)
    }
    if (!reconnexion) derniereTentative = maintenant
    store.maj({ meteoChargement: true })
    requete = chargerMeteo({ fetch: horsLigne ? fetchHorsLigne : fetchMeteo, stockage, horloge })
      .then(nouveau => {
        // Seule une réponse du réseau ouvre la fenêtre de 15 minutes ; un échec se retente après une minute.
        if (nouveau.source === 'reseau') {
          try { stockage.ecrire(CLE_REQUETE, String(maintenant)) } catch { /* Cadence tenue en mémoire. */ }
          store.maj({ derniereRequeteMeteo: maintenant })
        }
        store.maj({ bulletin: nouveau, meteoErreur: null })
      })
      .catch(() => { store.maj({ meteoErreur: 'Météo indisponible : aucun bulletin en cache pour le camp.' }) })
      .then(() => {
        requete = null
        store.maj({ meteoChargement: false })
        evaluer()
        return true
      })
    return requete
  }

  function enregistrerAlertes(alertes: EntreeAlerte[]): void {
    ecrireJson(CLE_ALERTES, alertes)
    store.maj({ alertes })
  }

  function evaluer(): void {
    const { bulletin, capteurs, alertes } = store.lire()
    const evaluees = evaluerAlertes({ horodatage: horloge.maintenant(), meteo: bulletin?.meteo ?? null, capteurs: capteurs ?? undefined })
    const { registre, nouvelles } = fusionnerAlertes(alertes, evaluees)
    enregistrerAlertes(registre)
    for (const alerte of nouvelles) {
      signalerAlerte(alerte, son)
      liens.surNouvelleAlerte(alerte)
    }
  }

  function pas(scenario?: Scenario): void {
    const maintenant = horloge.maintenant()
    const { bulletin } = store.lire()
    const air = bulletin && !meteoPerimee(bulletin.meteo, maintenant) ? bulletin.meteo.actuelle?.temperatureAir ?? undefined : undefined
    const capteurs = simulateur.pas({ temperatureAir: air, scenario, etatMule: liens.etatMule() })
    dernierPas = maintenant
    store.maj({ capteurs, ...(scenario ? { dernierScenario: { scenario, at: maintenant } } : {}) })
    liens.surPas(capteurs)
    evaluer()
  }

  async function relancerMeteo(motif: 'periodique' | 'reconnexion'): Promise<void> {
    if (requete) {
      const auSignal = generation
      await requete
      if (auSignal !== generation) return
    }
    // Après un succès, la fenêtre de quinze minutes couvre aussi les signaux en attente.
    await actualiserMeteo(motif)
  }

  function battement(): void {
    const maintenant = horloge.maintenant()
    const cadence = store.lire().ordre.status === 'en route' ? PAS_RAPATRIEMENT_MS : PAS_NORMAL_MS
    if (maintenant - dernierPas >= cadence - 100) pas()
    void relancerMeteo('periodique')
  }

  function surReconnexion(): void {
    void relancerMeteo('reconnexion')
  }

  return {
    async demarrer(): Promise<void> {
      const auDemarrage = generation
      const registre = lireJson<EntreeAlerte[]>(CLE_ALERTES)
      if (Array.isArray(registre)) {
        store.maj({ alertes: registre.filter(e => typeof e?.acquittee === 'boolean' &&
          ['danger', 'attention', 'info'].includes(e.alerte?.gravite) && Number.isFinite(e.alerte.horodatage) &&
          typeof e.alerte.id === 'string' && typeof e.alerte.titre === 'string' && typeof e.alerte.consigne === 'string') })
      }
      await lireCache()
      if (auDemarrage !== generation) return
      pas()
      if (auDemarrage !== generation) return
      void actualiserMeteo('demarrage')
      if (auDemarrage !== generation) return
      minuterie = setInterval(battement, PAS_RAPATRIEMENT_MS)
      window.addEventListener('online', surReconnexion)
    },
    arreter(): void {
      generation++
      clearInterval(minuterie)
      window.removeEventListener('online', surReconnexion)
    },
    pas,
    /** Action « Actualiser » : nouveaux relevés et météo si la cadence le permet. */
    async actualiser(): Promise<string> {
      pas()
      const partie = await actualiserMeteo('demande')
      if (partie) {
        const { meteoErreur, bulletin } = store.lire()
        return meteoErreur ?? (bulletin?.source === 'reseau' ? 'Relevés et météo actualisés.' : 'Réseau indisponible : météo relue dans le cache.')
      }
      const derniere = derniereRequete()
      return derniere && horloge.maintenant() - derniere < INTERVALLE_METEO_MS
        ? `Relevés actualisés. Météo déjà demandée à ${heure(derniere)} : prochaine requête à ${heure(derniere + INTERVALLE_METEO_MS)}.`
        : 'Relevés actualisés.'
    },
    acquitter(id?: string): void {
      enregistrerAlertes(acquitterAlerte(store.lire().alertes, id))
    },
  }
}

export type Mission = ReturnType<typeof creerMission>
