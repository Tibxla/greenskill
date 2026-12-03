import { appendFileSync, readFileSync, writeFileSync } from "node:fs"
import { createHash } from "node:crypto"

const path = "observations.jsonl"
writeFileSync(path, "")

function line(id: number) {
  const points = Array.from({ length: 80 }, (_, i) => (id * 17 + i) % 997)
  return JSON.stringify({ id, points }) + "\n"
}

const batchSize = 256
for (let start = 0; start < 48_000; start += batchSize) {
  const batch: string[] = []
  for (let id = start; id < Math.min(start + batchSize, 48_000); id++) {
    batch.push(line(id))
  }
  appendFileSync(path, batch.join(""))
}
console.log(createHash("sha256").update(readFileSync(path)).digest("hex"))
