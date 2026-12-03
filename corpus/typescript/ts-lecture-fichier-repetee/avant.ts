import { readFileSync, writeFileSync } from "node:fs"

const path = "calibrage.bin"
const offsets = Buffer.from(Array.from({ length: 256 }, (_, i) => (i * 3) % 256))
writeFileSync(path, offsets)

// Chaque tuile utilise la même table de calibrage pour ses mesures.
let sum = 0
for (let tile = 0; tile < 12_000; tile++) {
  const table = readFileSync(path)
  for (let pixel = 0; pixel < 24_576; pixel++) {
    sum += table[(tile + pixel) & 255]
  }
}
console.log(sum)
