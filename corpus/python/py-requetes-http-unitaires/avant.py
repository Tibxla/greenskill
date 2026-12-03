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
total = sum(readings_total(fetch(f"/item/{station}")) for station in stations)
print(total)
