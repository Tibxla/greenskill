#!/usr/bin/env bash
set -eu
racine=$(cd -- "$(dirname -- "$0")/.." && pwd)
exec python3 -B "$racine/banc/lancer.py" "$@"
