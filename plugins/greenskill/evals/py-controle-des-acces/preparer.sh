#!/usr/bin/env bash
set -eu

cat > acces.py <<'PYTHON'
def count_entries(allowed_ids, passages):
    allowed = list(allowed_ids)
    return sum(1 for badge in passages if badge in allowed)
PYTHON
