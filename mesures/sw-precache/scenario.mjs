import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'

// Inventaire du dist/ du tag v1-sans-greenskill (7d1677b), hors sw.js.
const bundle = 'assets/index-89neZXSs.js'
const sizes = new Map([
  ['assets-manifest.json', 185],
  [bundle, 97282],
  ['assets/index-ElhKFO8I.css', 16353],
  ['cache.js', 463],
  ['icones/namib.svg', 381],
  ['index.html', 2415],
  ['manifest.webmanifest', 335],
])

export function fingerprint(body) {
  return 'sha256-' + createHash('sha256').update(body).digest('base64')
}

function bodyFor(path, size) {
  return Buffer.alloc(size, path)
}

export function update() {
  const manifest = process.env.SW_PRECACHE_MANIFESTE ?? 'identique'
  assert.ok(['identique', 'modifie'].includes(manifest), 'Scénario de manifeste inconnu')
  const previous = new Map()
  const integrity = new Map()
  for (const [path, size] of sizes) {
    const body = bodyFor(path, size)
    integrity.set(path, fingerprint(body))
    if (path === bundle) {
      previous.set('assets/index-1ZBNj7rm.js', bodyFor('ancien bundle', 97306))
    } else if (path === 'index.html' || (path === 'assets-manifest.json' && manifest === 'modifie')) {
      previous.set(path, bodyFor('ancienne version de ' + path, size))
    } else {
      previous.set(path, body)
    }
  }
  return { previous, integrity }
}

export async function download(path, expected) {
  const url = new URL('/cockpit-namib/' + path, process.env.BANC_URL)
  const response = await fetch(url)
  assert.equal(response.status, 200)
  const receipt = await response.json()
  assert.deepEqual(receipt, { ok: true, path: url.pathname })
  // Le serveur renvoie le chemin demandé. On reconstitue ici le corps de la taille publiée.
  const body = bodyFor(path, sizes.get(path))
  assert.equal(fingerprint(body), expected)
  return body
}

export function report(cache, integrity) {
  const result = createHash('sha256')
  assert.equal(cache.size, integrity.size)
  for (const [path, expected] of integrity) {
    const actual = fingerprint(cache.get(path))
    assert.equal(actual, expected)
    result.update(JSON.stringify([path, actual]))
  }
  console.log(result.digest('hex'))
}
