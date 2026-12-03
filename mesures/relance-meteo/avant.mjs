import { execFileSync } from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { join } from 'node:path'
import { cockpit, jouerMission } from './scenario.mjs'

const dossier = mkdtempSync(join(process.env.BANC_DIR ?? join(cockpit, '..'), 'meteo-tag-'))
try {
  const sources = execFileSync('git', ['-C', cockpit, 'archive', 'v1-sans-greenskill', 'src', 'package.json'])
  execFileSync('tar', ['-x', '-C', dossier], { input: sources })
  await jouerMission(dossier)
} finally {
  rmSync(dossier, { recursive: true })
}
