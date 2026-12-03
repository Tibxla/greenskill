#!/usr/bin/env python3
"""Actualise le statut de chaque règle à partir des mesures publiées."""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "plugins/greenskill/skills/greenskill-mesurer/scripts"))
from mesurer import UNITS, is_proven

FRONT = re.compile(rb"\A---\r?\n(.*?)^---\r?$", re.MULTILINE | re.DOTALL)
STATUS = re.compile(rb"^(statut:[ \t]*)(?:non-)?prouv\xc3\xa9e(?=[ \t]*(?:#.*)?\r?$)", re.MULTILINE)
SCALAR = re.compile(r"""[ \t]*(["']?)([a-z0-9-]+)\1(?:[ \t]+#.*)?[ \t\r]*""")


def rule_identity(front, rule):
    fields = {}
    for key in ("id", "langage", "ressource"):
        values = re.findall(rf"^{key}:(.*)$", front, re.MULTILINE)
        match = SCALAR.fullmatch(values[0]) if len(values) == 1 else None
        if not match:
            raise ValueError(f"{rule.name} : champ {key} absent, ambigu ou invalide.")
        fields[key] = match[2]
    if (fields["id"] != rule.stem or fields["langage"] != rule.parent.name
            or fields["ressource"] not in UNITS):
        raise ValueError(f"{rule.name} : frontmatter incompatible avec le contrat.")
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resultats", type=Path, default=ROOT / "banc/resultats.json")
    parser.add_argument("--regles", type=Path, default=ROOT / "plugins/greenskill/skills/greenskill-analyser/regles")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        results = json.loads(args.resultats.read_text())
        indexed = {}
        for row in results:
            if row["id"] in indexed:
                raise ValueError(f"Résultat en double pour {row['id']}.")
            indexed[row["id"]] = row
        if not args.regles.is_dir():
            raise ValueError(f"Dossier de règles absent : {args.regles}")
        changes = []
        for rule in sorted(args.regles.glob("*/*.md")):
            content = rule.read_bytes()
            front = FRONT.match(content)
            if not front or len(STATUS.findall(front[1])) != 1:
                raise ValueError(f"{rule.name} : ligne de statut absente ou ambiguë dans le frontmatter.")
            identity = rule_identity(front[1].decode(), rule)
            row = indexed.get(rule.stem)
            if row:
                for key, value in identity.items():
                    if row[key] != value:
                        raise ValueError(f"{rule.name} : {key} vaut {value} dans la règle "
                                         f"et {row[key]} dans la mesure.")
            status = "prouvée" if row and is_proven(row) else "non-prouvée"
            edited = STATUS.sub(lambda m: m[1] + status.encode(), front[1])
            if edited != front[1]:
                changes.append((rule, content[:front.start(1)] + edited + content[front.end(1):], status))
        for rule, content, status in changes:
            print(f"{rule.stem} → {status}")
            if not args.dry_run:
                rule.write_bytes(content)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"Erreur de mise à jour des statuts : {error}\n")


if __name__ == "__main__":
    main()
