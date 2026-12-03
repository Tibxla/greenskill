import { download, fingerprint, report, update } from './scenario.mjs'

const { previous, integrity } = update()
const entries = await Promise.all([...integrity].map(async ([path, hash]) => {
  const cached = previous.get(path)
  if (cached && fingerprint(cached) === hash) return [path, cached]
  return [path, await download(path, hash)]
}))
report(new Map(entries), integrity)
