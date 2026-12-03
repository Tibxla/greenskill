import { appendFileSync, readFileSync, writeFileSync } from "node:fs"
import { createHash } from "node:crypto"

const path = "observations.jsonl"
writeFileSync(path, "")

function line(id: number) {
  const points = Array.from({ length: 80 }, (_, i) => (id * 17 + i) % 997)
  return JSON.stringify({ id, points }) + "\n"
}

for (let id = 0; id < 48_000; id++) appendFileSync(path, line(id))
console.log(createHash("sha256").update(readFileSync(path)).digest("hex"))
