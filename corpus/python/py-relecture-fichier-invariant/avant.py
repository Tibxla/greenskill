from pathlib import Path

path = Path("seuil.txt")
path.write_text("250\n", encoding="ascii")

exceeded = 0
for station in range(6000):
    limit = int(path.read_text(encoding="ascii"))
    exceeded += sum((station + sample) % 1000 > limit for sample in range(1100))
print(exceeded)
