"""Exerce les points d’entrée publics avec des résultats et des règles temporaires."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
TESTS = ROOT / "banc/tests"
CORE = ROOT / "plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py"


def run(*args, ok=True, env=None):
    call = subprocess.run(args, capture_output=True, text=True, env=env)
    if (call.returncode == 0) != ok:
        raise AssertionError(f"{args} : code {call.returncode}\n{call.stdout}\n{call.stderr}")
    return call


def test_suite(work):
    launch = [ROOT / "banc/lancer.sh", "--corpus", TESTS / "cas", "--sortie", work]
    run(*launch)
    results = work / "resultats.json"
    rows = json.loads(results.read_text())
    assert len(rows) == 4
    for row in rows:
        key = row["ressource"]
        assert row["repetitions"] == 5
        assert set(row["metriques"]) == {"cpu", "memoire", "es", "reseau"}
        assert row["metriques"][key]["mesure_avant"] == row["mesure_avant"]
        assert row["metriques"]["cpu"]["mesure_apres"] > 0
        assert row["metriques"]["memoire"]["mesure_apres"] > 0
        print(row["langage"], key, row["mesure_avant"], "→", row["mesure_apres"], row["unite"], flush=True)
    by_id = {row["id"]: row for row in rows}
    io = by_id["py-lectures"]
    if io["mesure_avant"] is None:
        assert io["prouve"] is False and io["gain_pct"] is None
        print("E/S réelles indisponibles pour ces tests.", flush=True)
    else:
        assert io["mesure_avant"] - io["mesure_apres"] >= 1900 and io["prouve"]
    network = by_id["ts-requetes"]
    assert (network["mesure_avant"], network["mesure_apres"], network["gain_pct"],
            network["ecart_type"], network["prouve"]) == (3, 1, (3 - 1) / 3 * 100, 0, True)
    assert by_id["java-tableau"]["mesure_avant"] > by_id["java-tableau"]["mesure_apres"]
    report = (work / "resultats.md").read_text()
    assert "8,125" in report and "Énergie estimée" in report and "amd.com" in report
    for row in rows:
        assert report.count(row["id"]) == 1
        energy = row["metriques"]["cpu"]["mesure_avant"] * 8.125 / 1000
        assert f"{energy:.3f}".replace(".", ",") in report
    run(*launch, "typescript", "ts-requetes")
    merged = json.loads(results.read_text())
    assert len(merged) == 4 and [r for r in merged if r["id"] != "ts-requetes"] == [
        r for r in rows if r["id"] != "ts-requetes"]
    old = results.read_bytes()
    run(*launch, "python", "py-absent", ok=False)
    assert results.read_bytes() == old
    status_tests(work, results)


def status_tests(work, results):
    rules = work / "regles"
    folder = rules / "typescript"
    folder.mkdir(parents=True)
    rule = folder / "ts-requetes.md"
    content = "---\r\nid: ts-requetes\r\nstatut: non-prouvée  # preuve\r\n---\r\nstatut: non-prouvée\r\n".encode()
    rule.write_bytes(content)
    other = folder / "ts-absent.md"
    other.write_bytes(content.replace(b"non-", b""))
    before = results.read_bytes()
    rows = json.loads(before)
    # Un booléen périmé doit céder devant les mesures. Le seuil est strict.
    rows.append({**rows[0], "langage": "typescript", "id": "ts-seuil", "prouve": True,
                 "gain_pct": 50, "mesure_avant": 2, "mesure_apres": 1, "ecart_type": 1})
    threshold = folder / "ts-seuil.md"
    threshold.write_bytes(other.read_bytes())
    results.write_text(json.dumps(rows))
    apply = [sys.executable, ROOT / "banc/appliquer-statuts.py", "--regles", rules, "--resultats", results]
    assert "ts-requetes" in run(*apply, "--dry-run").stdout and rule.read_bytes() == content
    run(*apply)
    assert rule.read_bytes() == content.replace(b"non-", b"", 1)
    assert other.read_bytes() == threshold.read_bytes() == content.replace(b"non-", b"").replace(
        "statut: prouvée".encode(), "statut: non-prouvée".encode(), 1)
    assert run(*apply, "--dry-run").stdout == ""


def cli_tests(work):
    divergence = TESTS / "divergence"
    failed = run(sys.executable, CORE, *[divergence / n for n in ("avant.py", "apres.py")],
                 "--json", ok=False)
    assert not failed.stdout and "sorties standard différentes" in failed.stderr
    source = work / "autre nom.py"
    source.write_text("print(7)\n")
    args = [sys.executable, CORE, source, source, "--json"]
    assert "5 répétitions" in run(*args, "--repetitions", "4", ok=False).stderr
    env = {**os.environ, "PATH": str(work)}
    for refused in (False, True):
        if refused:
            probe = work / "strace"
            probe.write_text("#!/bin/sh\necho 'ptrace refusé' >&2\nexit 1\n")
            probe.chmod(0o755)
        call = run(*args, "--ressource", "es", env=env)
        row = json.loads(call.stdout)
        assert row["mesure_avant"] is row["gain_pct"] is row["ecart_type"] is None
        assert not row["prouve"] and row["id"] == "autre nom"
        assert "Avertissement" in call.stderr
    zero = json.loads(run(*args, "--ressource", "reseau", env=env).stdout)
    assert zero["mesure_avant"] == zero["mesure_apres"] == 0 and zero["gain_pct"] is None
    before = work / "allocation.py"
    after = work / "direct.py"
    before.write_text('import os\nbuf = bytearray(8 * 1024 * 1024)\nfor _ in range(500): os.write(1, b"x")\n')
    after.write_text('import os\nos.write(1, b"x" * 500)\n')
    row = json.loads(run(sys.executable, CORE, before, after, "--ressource", "memoire", "--json").stdout)
    assert row["mesure_avant"] - row["mesure_apres"] > 4096 and row["prouve"]
    io = row["metriques"]["es"]
    if io["mesure_avant"] is not None:
        assert abs(io["mesure_avant"] - io["mesure_apres"]) < 25
    js = work / "nom libre.js"
    mjs = work / "version 2.mjs"
    js.write_text('fetch(process.env.BANC_URL + "/item/2/detail").then(r => r.json()).then(console.log);\n')
    mjs.write_text('console.log({ok: true, path: "/item/2/detail"});\n')
    text = run(sys.executable, CORE, js, mjs, "--ressource", "reseau").stdout
    assert "1.000 → 0.000 requêtes" in text and "Statut : prouvée" in text


if __name__ == "__main__":
    scratch = ROOT / "data/tmp"
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch, prefix="tests-") as temp:
        work = Path(temp)
        test_suite(work)
        cli_tests(work)
    print("Tous les tests du banc ont réussi.")
