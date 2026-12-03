import assert from 'node:assert/strict'
import { install } from './scenario.mjs'

const revision = process.env.SW_PRECACHE_REVISION ?? '521d572'
assert.ok(['54072b1', '521d572'].includes(revision), 'Révision de précache inconnue')
await install(revision)
