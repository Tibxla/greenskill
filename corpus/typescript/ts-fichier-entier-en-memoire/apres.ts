import { createHash } from "node:crypto"
import { closeSync, openSync, createReadStream, writeFileSync } from "node:fs"

const path = "cartes.bin"
const block = Buffer.alloc(1024 * 1024, 0x61)
const fd = openSync(path, "w")
try {
  for (let tile = 0; tile < 192; tile++) {
    block.writeUInt32LE(tile)
    writeFileSync(fd, block)
  }
} finally {
  closeSync(fd)
}

const hash = createHash("sha256")
for await (const chunk of createReadStream(path)) {
  hash.update(chunk)
}
console.log(hash.digest("hex"))
