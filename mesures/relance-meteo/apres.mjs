import { jouerMission } from './scenario.mjs'

await jouerMission(new URL('../../data/tmp/meteo-variante/', import.meta.url))
