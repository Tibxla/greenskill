const allowed = Array.from({ length: 96 }, (_, i) => i * 2)
let matches = 0
const index = new Set(allowed)
for (let sample = 0; sample < 48_000_000; sample++) {
  if (index.has(sample % 288)) matches++
}
console.log(matches)
