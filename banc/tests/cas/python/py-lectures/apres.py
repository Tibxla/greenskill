import os
from pathlib import Path

assert Path.cwd() == Path(os.environ["BANC_DIR"]) and not list(Path.cwd().iterdir())
path = Path("entree")
path.write_bytes(b"x" * 2048)
print(len(path.read_bytes()))
