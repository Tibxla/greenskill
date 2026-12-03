from pathlib import Path

path = Path("mesures.csv")
with path.open("wb") as stream:
    block = b"".join(f"{i},{i % 997}\n".encode("ascii") for i in range(4096))
    for _ in range(640):
        stream.write(block)

with path.open("rb") as stream:
    total = sum(int(line.split(b",")[1]) for line in stream.readlines())
print(total)
