// Un export contient plusieurs instantanés, comme les valeurs lues dans localStorage.
let checksum = 0
for (let snapshot = 0; snapshot < 16_000; snapshot++) {
  const raw = JSON.stringify(Array.from({ length: 256 }, (_, i) => snapshot + i))
  for (let row = 0; row < 32; row++) {
    const values: number[] = JSON.parse(raw)
    checksum += values[(row * 17) % values.length]
  }
}
console.log(checksum)
