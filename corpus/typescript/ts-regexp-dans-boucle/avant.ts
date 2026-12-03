const codes = Array.from({ length: 4096 }, (_, index) =>
  index % 3 === 0 ? `station-${index}` : `borne-${index}`
)

function countMatches(pattern: string) {
  let matches = 0
  for (let batch = 0; batch < 3700; batch++) {
    for (const code of codes) {
      const matcher = new RegExp(pattern)
      if (matcher.test(code)) matches++
    }
  }
  return matches
}
console.log(countMatches("^station-[0-9]+$"))
