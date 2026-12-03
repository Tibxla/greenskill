// Chaque secteur publie ses actualisations pendant toute la session.
const feeds = Array.from({ length: 48 }, () => new EventTarget())
let total = 0

function visit(page: number) {
  const bus = feeds[page % feeds.length]
  const samples = new Array<number>(128_000)
  for (let i = 0; i < samples.length; i++) samples[i] = page + i
  let visible = true
  const onRefresh = () => {
    if (visible) total += samples[page % samples.length]
  }
  bus.addEventListener("refresh", onRefresh)
  bus.dispatchEvent(new Event("refresh"))
  visible = false
  bus.removeEventListener("refresh", onRefresh)
}

for (let page = 0; page < 384; page++) visit(page)
console.log(total)
