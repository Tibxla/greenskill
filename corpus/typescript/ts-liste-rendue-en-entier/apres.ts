type Row = { id: number, value: number }

function render(row: Row) {
  return `<li data-id="${row.id}">${row.value}</li>`
}

function hashFragment(checksum: number, fragment: string) {
  for (const char of fragment) {
    checksum = (Math.imul(checksum, 31) + char.charCodeAt(0)) >>> 0
  }
  return checksum
}

let checksum = 0
for (let page = 0; page < 4400; page++) {
  const rows = Array.from({ length: 256 }, (_, id) => ({ id, value: page + id }))
  let fragments = rows.map(render)
  for (let update = 0; update < 32; update++) {
    const index = (update * 17) % rows.length
    const previous = fragments
    rows[index].value++
    fragments = fragments.slice()
    fragments[index] = render(rows[index])
    // La vue lit la ligne modifiée et conserve l’instantané précédent.
    checksum = hashFragment(checksum, previous[index])
    checksum = hashFragment(checksum, fragments[index])
  }
  checksum = hashFragment(checksum, fragments.join(""))
}
console.log(checksum)
