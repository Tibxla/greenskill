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

function fingerprint(body) {
  return 'sha256-' + createHash('sha256').update(body).digest('base64')
}

function bodyFor(path, size) {
  return Buffer.alloc(size, path)
}

const types = {
  json: 'application/json', js: 'text/javascript', css: 'text/css',
  svg: 'image/svg+xml', html: 'text/html', webmanifest: 'application/manifest+json',
}

function responseFor(path, body) {
  return new Response(body, { headers: { 'Content-Type': types[path.split('.').pop()] } })
}

// Sous-ensemble de CacheStorage utilisé par les trois workers.
function memoryStorage() {
  const caches = new Map()
  const key = request => typeof request === 'string' ? request : request.url
  return {
    keys: async () => [...caches.keys()],
    delete: async name => caches.delete(name),
    match: (request, { cacheName }) => caches.get(cacheName)?.match(request),
    async open(name) {
      if (!caches.has(name)) {
        const entries = new Map()
        caches.set(name, {
          keys: async () => [...entries.keys()],
          match: async request => entries.get(key(request))?.clone(),
          put: async (request, response) => entries.set(key(request), response.clone()),
          async addAll(requests) {
            const responses = await Promise.all(requests.map(request => fetch(request)))
            for (const [i, request] of requests.entries()) await this.put(request, responses[i])
          },
        })
      }
      return caches.get(name)
    },
  }
}

export async function install(revision) {
  const manifest = process.env.SW_PRECACHE_MANIFESTE ?? 'identique'
  assert.ok(['identique', 'modifie'].includes(manifest), 'Scénario de manifeste inconnu')
  const scope = new URL('/cockpit-namib/', process.env.BANC_URL).href
  assert.equal(new URL(scope).hostname, '127.0.0.1')
  const storage = memoryStorage()
  const previous = await storage.open('cockpit-namib-v0')
  const integrity = {}
  const changed = [bundle, 'index.html']
  if (manifest === 'modifie') changed.push('assets-manifest.json')
  for (const [path, size] of sizes) {
    const body = bodyFor(path, size)
    integrity[path] = fingerprint(body)
    const oldPath = path === bundle ? 'assets/index-1ZBNj7rm.js' : path
    const oldBody = changed.includes(path)
      ? bodyFor('ancienne version de ' + oldPath, path === bundle ? 97306 : size)
      : body
    await previous.put(new URL(oldPath, scope).href, responseFor(oldPath, oldBody))
  }

  const http = globalThis.fetch
  const downloads = []
  globalThis.fetch = async request => {
    const url = new URL(request.url)
    const path = url.href.slice(scope.length)
    assert.ok(url.href.startsWith(scope))
    assert.ok(sizes.has(path))
    assert.equal(request.method, 'GET')
    const receipt = await http(url)
    assert.equal(receipt.status, 200)
    assert.deepEqual(await receipt.json(), { ok: true, path: url.pathname })
    downloads.push(path)
    // Le serveur du banc renvoie un reçu. Le corps déterministe représente le fichier demandé.
    const body = bodyFor(path, sizes.get(path))
    assert.equal(fingerprint(body), request.integrity)
    return responseFor(path, body)
  }

  const listeners = new Map()
  globalThis.self = {
    registration: { scope },
    addEventListener: (type, listener) => listeners.set(type, listener),
    skipWaiting: async () => {},
    clients: { claim: async () => {} },
  }
  globalThis.build = { version: 'v1', integrity }
  globalThis.caches = storage
  await import(new URL('../../data/tmp/precache-' + revision + '/public/sw.js', import.meta.url))
  for (const type of ['install', 'activate']) {
    let completion
    listeners.get(type)({ waitUntil(promise) { completion = promise } })
    assert.ok(completion, 'Le worker doit attendre la fin de ' + type)
    await completion
  }

  const expectedDownloads = revision === '7d1677b' ? [...sizes.keys()] : changed
  assert.deepEqual(downloads.sort(), expectedDownloads.sort(), 'Fichiers demandés par le worker')
  const names = (await storage.keys()).filter(name => !name.endsWith('-publication'))
  assert.equal(names.length, 1, 'Un seul cache de ressources après activation')
  const cache = await storage.open(names[0])
  assert.deepEqual((await cache.keys()).sort(), [...sizes.keys()].map(path => new URL(path, scope).href).sort())
  globalThis.fetch = () => { throw new Error('Réseau coupé après activation') }
  const result = createHash('sha256')
  for (const [path, hash] of Object.entries(integrity)) {
    const request = new Request(new URL(path, scope))
    let served
    listeners.get('fetch')({ request, respondWith(promise) { served = promise } })
    const response = await served
    const actual = fingerprint(Buffer.from(await response.arrayBuffer()))
    assert.equal(actual, hash)
    assert.equal(response.headers.get('Content-Type'), types[path.split('.').pop()])
    result.update(JSON.stringify([path, actual]))
  }
  console.log(result.digest('hex'))
}
