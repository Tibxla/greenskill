from hashlib import file_digest
from pathlib import Path

path = Path("releves.csv")
with path.open("w", encoding="ascii", newline="") as stream:
    for station in range(28_000):
        row = ",".join(str((station + minute) % 1000) for minute in range(120))
        stream.write(row + "\n")
        stream.flush()

with path.open("rb") as stream:
    print(file_digest(stream, "sha256").hexdigest())
