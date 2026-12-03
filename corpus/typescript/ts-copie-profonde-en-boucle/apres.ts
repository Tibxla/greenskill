type Station = { id: number, values: readonly number[], selected: boolean }

let checksum = 0
for (let page = 0; page < 6000; page++) {
  const stations: Station[] = Array.from({ length: 16 }, (_, id) => ({
    id, values: Array.from({ length: 64 }, (_, i) => page + id + i), selected: false
  }))
  for (const station of stations) {
    const view = { ...station, selected: station.id === page % 16 }
    checksum += view.values[view.id] + Number(view.selected)
  }
}
console.log(checksum)
