import { download, report, update } from './scenario.mjs'

const { integrity } = update()
const entries = await Promise.all([...integrity].map(async ([path, hash]) =>
  [path, await download(path, hash)]))
report(new Map(entries), integrity)
