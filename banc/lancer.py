"""Mesure le corpus et publie le tableau JSON et le rapport Markdown."""

import argparse
import fcntl
import json
import os
import re
import sys
import tempfile
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "plugins/greenskill/skills/greenskill-mesurer/scripts"))
from mesurer import DEFAULT_TIMEOUT, LANGUAGES, UNITS, is_proven, isolate_network, measure

PREFIXES = {"typescript": "ts", "python": "py", "java": "java", "csharp": "cs"}
METRIC_LABELS = {"cpu": "temps CPU", "memoire": "pic mémoire", "es": "appels d’E/S", "reseau": "requêtes réseau"}
WATTS_PER_CORE = 65 / 8
AMD = "https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7700.html"


def program(folder, stem, language):
    matches = [p for p in folder.glob(stem + ".*") if p.is_file() and LANGUAGES.get(p.suffix) == language]
    if len(matches) != 1:
        raise ValueError(f"{folder} : un seul programme {stem} est attendu.")
    return matches[0]


def run_cases(corpus, language, case_id, repetitions, timeout):
    if not corpus.is_dir():
        raise ValueError(f"Dossier du corpus absent : {corpus}")
    languages = [language] if language else PREFIXES
    results = []
    for lang in languages:
        base = corpus / lang
        if case_id:
            folders = [base / case_id]
        else:
            folders = sorted(p for p in base.iterdir() if p.is_dir()) if base.exists() else []
        for folder in folders:
            data = json.loads((folder / "cas.json").read_text())
            if (data["id"] != folder.name or data["langage"] != lang or data["ressource"] not in UNITS
                    or not re.fullmatch(PREFIXES[lang] + r"(?:-[a-z0-9]+)+", folder.name)):
                raise ValueError(f"{folder} : cas.json incompatible avec le contrat.")
            print(f"Mesure de {folder.name}…", file=sys.stderr, flush=True)
            results.append(measure(program(folder, "avant", lang), program(folder, "apres", lang),
                                   data["ressource"], repetitions, folder.name, timeout))
    return results


def number(value):
    return "—" if value is None else f"{value:.3f}".replace(".", ",")


def tradeoffs(row):
    notes = []
    for key, label in METRIC_LABELS.items():
        if key == row["ressource"]:
            continue
        metric = row.get("metriques", {}).get(key, {})
        before, after, deviation = (metric.get(k) for k in ("mesure_avant", "mesure_apres", "ecart_type"))
        if None in (before, after, deviation) or after - before <= max(before * 0.05, deviation):
            continue
        if before == 0:
            change = f"de 0 à {number(after)}"
        elif after >= 2 * before:
            change = f"×{after / before:.2f}"
        else:
            change = f"+{(after - before) / before * 100:.1f} %"
        notes.append(f"{label} {change.replace('.', ',')}")
    return " ; ".join(notes) or "aucun"


def markdown(rows):
    lines = ["# Résultats du banc d’essai", "",
             "Avant et après sont des moyennes. σ est le plus grand écart type des deux séries. "
             "Un tiret indique une valeur indisponible.", "",
             "La colonne « Compromis » signale les hausses de métriques secondaires qui dépassent "
             "à la fois 5 % de leur moyenne avant correction et leur propre σ.", "",
             "L’énergie estimée (J) est le temps CPU moyen (ms) × 8,125 / 1 000. "
             "On suppose une puissance constante par cœur en divisant l’enveloppe thermique "
             "de 65 W du processeur de référence par ses 8 cœurs. Ce modèle couvre uniquement le CPU. "
             f"[Fiche technique AMD Ryzen 7 7700]({AMD})", ""]
    for language, group in groupby(rows, key=lambda row: row["langage"]):
        lines.extend([f"## {language}", "",
                      "| Cas piégé | Runtime | Ressource | Unité | Avant | Après | Gain (%) | σ | Répétitions | "
                      "Statut | Énergie estimée avant (J) | Énergie estimée après (J) | Compromis |",
                      "|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|"])
        for row in group:
            cpu = row.get("metriques", {}).get("cpu", row if row["ressource"] == "cpu" else {})
            energy = [number(cpu[k] * WATTS_PER_CORE / 1000) if cpu.get(k) is not None else "—"
                      for k in ("mesure_avant", "mesure_apres")]
            fields = [row["id"], row.get("runtime", "inconnu"), row["ressource"], row["unite"], number(row["mesure_avant"]),
                      number(row["mesure_apres"]), number(row["gain_pct"]), number(row["ecart_type"]),
                      str(row["repetitions"]), "prouvée" if is_proven(row) else "non-prouvée", *energy, tradeoffs(row)]
            lines.append("| " + " | ".join(fields) + " |")
        lines.append("")
    return "\n".join(lines)


def publish(new_rows, json_path, report, language, case_id):
    json_path.parent.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    # Sérialise la relecture et les remplacements, même si deux lots finissent ensemble.
    directory_fd = os.open(json_path.parent, os.O_RDONLY)
    try:
        fcntl.flock(directory_fd, fcntl.LOCK_EX)
        contents = []
        if new_rows is None:
            rows = json.loads(json_path.read_text())
        else:
            indexed = {}
            if language and json_path.exists():
                for row in json.loads(json_path.read_text()):
                    if row["langage"] != language or (case_id and row["id"] != case_id):
                        indexed[row["id"]] = row
            indexed.update((row["id"], row) for row in new_rows)
            rows = sorted(indexed.values(), key=lambda row: (row["langage"], row["id"]))
            contents.append((json_path, json.dumps(rows, indent=2, ensure_ascii=False, allow_nan=False) + "\n"))
        contents.append((report, markdown(rows)))
        staged = []
        try:
            for dest, content in contents:
                with tempfile.NamedTemporaryFile(mode="w", dir=dest.parent, delete=False,
                                                 encoding="utf-8", prefix=".resultats-") as out:
                    staged.append((Path(out.name), dest))
                    out.write(content)
                    os.fchmod(out.fileno(), (dest.stat().st_mode & 0o777) if dest.exists() else 0o644)
            for temp, dest in staged:
                temp.replace(dest)
        finally:
            for temp, _ in staged:
                temp.unlink(missing_ok=True)
    finally:
        os.close(directory_fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("langage", nargs="?", choices=PREFIXES)
    parser.add_argument("id", nargs="?")
    parser.add_argument("--corpus", type=Path, default=ROOT / "corpus")
    parser.add_argument("--sortie", type=Path, help="dossier recevant resultats.json et resultats.md")
    parser.add_argument("--rapport-seul", action="store_true", help="régénérer le rapport depuis resultats.json")
    parser.add_argument("--hors-ligne", action="store_true", help="isoler le réseau sur la boucle locale")
    parser.add_argument("--delai", type=float, default=DEFAULT_TIMEOUT, help="secondes par invocation")
    parser.add_argument("--repetitions", type=int, default=5)
    args = parser.parse_args()
    if args.id and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)+", args.id):
        parser.error("Identifiant de cas invalide.")
    corpus = args.corpus.resolve()
    dest = args.sortie.resolve() if args.sortie else None
    try:
        if args.hors_ligne and not args.rapport_seul:
            isolate_network()
        os.chdir(ROOT)
        rows = None
        if not args.rapport_seul:
            rows = run_cases(corpus, args.langage, args.id, args.repetitions, args.delai)
        publish(rows, (dest or ROOT / "banc") / "resultats.json", (dest or ROOT / "docs") / "resultats.md",
                args.langage, args.id)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Erreur du banc : {error}\n")


if __name__ == "__main__":
    main()
