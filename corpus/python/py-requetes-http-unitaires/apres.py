import json
import os
from urllib.request import ProxyHandler, build_opener

# Le serveur du banc se contacte directement sur la boucle locale.
client = build_opener(ProxyHandler({}))


def fetch(path):
    with client.open(os.environ["BANC_URL"] + path) as response:
        return json.load(response)


def readings_total(item):
    offset = item["valeur"]
    return sum((sample * 37 + offset) % 4096 for sample in range(2304))


stations = range(2048)
total = 0
for start in range(0, len(stations), 128):
    batch = stations[start:start + 128]
    ids = ",".join(map(str, batch))
    total += sum(readings_total(item) for item in fetch(f"/items?ids={ids}"))
print(total)
