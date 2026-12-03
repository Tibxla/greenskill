type Row = { id: number, value: number }

function render(row: Row) {
  return `<li data-id="${row.id}">${row.value}</li>`
}

let checksum = 0
for (let page = 0; page < 4400; page++) {
  const rows = Array.from({ length: 256 }, (_, id) => ({ id, value: page + id }))
  const fragments = rows.map(render)
  for (let update = 0; update < 32; update++) {
    const index = (update * 17) % rows.length
    rows[index].value++
    fragments[index] = render(rows[index])
  }
  for (const char of fragments.join("")) {
    checksum = (Math.imul(checksum, 31) + char.charCodeAt(0)) >>> 0
  }
}
console.log(checksum)
