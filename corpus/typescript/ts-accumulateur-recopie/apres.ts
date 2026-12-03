type Reading = { id: number, value: number }
let checksum = 0
for (let page = 0; page < 12_000; page++) {
  const readings: Reading[] = Array.from({ length: 384 }, (_, id) => ({
    id, value: (page + id * 3) % 31
  }))
  const values: number[] = []
  for (const reading of readings) values.push(reading.value)
  for (const value of values) checksum = (Math.imul(checksum, 31) + value) >>> 0
}
console.log(checksum)
