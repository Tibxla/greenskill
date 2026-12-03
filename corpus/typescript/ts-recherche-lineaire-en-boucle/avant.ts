const allowed = Array.from({ length: 96 }, (_, i) => i * 2)
let matches = 0
for (let sample = 0; sample < 48_000_000; sample++) {
  if (allowed.includes(sample % 288)) matches++
}
console.log(matches)
