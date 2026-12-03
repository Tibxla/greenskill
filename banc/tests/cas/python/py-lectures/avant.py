import os
from pathlib import Path

assert Path.cwd() == Path(os.environ["BANC_DIR"]) and not list(Path.cwd().iterdir())
path = Path("entree")
path.write_bytes(b"x" * 2048)
with path.open("rb", buffering=0) as source:
    print(sum(len(source.read(1)) for _ in range(2048)))
