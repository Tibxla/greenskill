"""Exerce les points d’entrée publics avec des résultats et des règles temporaires."""

import json
import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path.cwd()
TESTS = ROOT / "banc/tests"
CORE = ROOT / "plugins/greenskill/skills/greenskill-mesurer/scripts/mesurer.py"


def run(*args, ok=True, env=None, timeout=300):
    call = subprocess.run(args, capture_output=True, text=True, env=env, timeout=timeout)
    if (call.returncode == 0) != ok:
        raise AssertionError(f"{args} : code {call.returncode}\n{call.stdout}\n{call.stderr}")
    return call


def test_suite(work):
    launch = [ROOT / "banc/lancer.sh", "--corpus", TESTS / "cas", "--sortie", work]
    results = work / "resultats.json"
    results.write_text('[{"id": "py-supprime", "langage": "python"}]')
    run(*launch)
    rows = json.loads(results.read_text())
    assert len(rows) == 4
    for row in rows:
        key = row["ressource"]
        assert row["repetitions"] == 5
        assert set(row["metriques"]) == {"cpu", "memoire", "es", "reseau"}
        assert row["metriques"][key]["mesure_avant"] == row["mesure_avant"]
        assert row["metriques"]["cpu"]["mesure_apres"] > 0
        assert row["metriques"]["memoire"]["mesure_apres"] > 0
        print(row["runtime"], key, row["mesure_avant"], "→", row["mesure_apres"], row["unite"],
              "gain (%)", row["gain_pct"], "σ", row["ecart_type"], flush=True)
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
    assert "py-supprime" not in report
    for row in rows:
        assert row["runtime"] in report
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
    empty = work / "corpus-vide"
    empty.mkdir()
    run(*launch, "--corpus", empty, "typescript")
    assert json.loads(results.read_text()) == [r for r in merged if r["langage"] != "typescript"]
    assert "ts-requetes" not in (work / "resultats.md").read_text()
    run(*launch, "--corpus", empty)
    assert json.loads(results.read_text()) == []
    assert "py-lectures" not in (work / "resultats.md").read_text()


def test_report_only(work):
    def metric(before, after, deviation):
        return {"mesure_avant": before, "mesure_apres": after, "ecart_type": deviation}

    row = {"id": "py-compromis", "langage": "python", "runtime": "CPython 3.14.4",
           "ressource": "memoire", "unite": "Ko", "repetitions": 7, "gain_pct": 50, **metric(200, 100, 1)}
    rows = [
        {**row, "metriques": {"cpu": metric(100, 109.5, 1), "es": metric(100, 1052, 1),
                              "reseau": metric(0, 3, 0), "memoire": metric(200, 100, 1)}},
        {**row, "id": "py-seuils", "ressource": "cpu", "unite": "ms", "gain_pct": -50,
         **metric(100, 150, 1), "metriques": {"cpu": metric(100, 150, 1), "es": metric(100, 105, 0),
                                              "memoire": metric(100, 110, 10), "reseau": metric(None, None, None)}},
        {**row, "id": "py-memoire", "ressource": "es", "unite": "appels", "metriques": {"memoire": metric(50, 60, 2)}},
    ]
    results = work / "resultats.json"
    original = json.dumps(rows).encode()
    results.write_bytes(original)
    run(ROOT / "banc/lancer.sh", "--sortie", work, "--rapport-seul", "--corpus", work / "absent")
    assert results.read_bytes() == original
    table = [line.split("|")[-2].strip() for line in (work / "resultats.md").read_text().splitlines()
             if line.startswith("| py-")]
    assert table == ["temps CPU +9,5 % ; appels d’E/S ×10,52 ; requêtes réseau de 0 à 3,000",
                     "aucun", "pic mémoire +20,0 %"], table


def status_tests(work, results):
    rules = work / "regles"
    folder = rules / "typescript"
    folder.mkdir(parents=True)
    rule = folder / "ts-requetes.md"
    content = ("---\r\nid: ts-requetes\r\nlangage: typescript\r\nressource: reseau\r\n"
               "statut: non-prouvée  # preuve\r\n---\r\nstatut: non-prouvée\r\n").encode()
    rule.write_bytes(content)
    rows = json.loads(results.read_bytes())
    network = next(row for row in rows if row["id"] == "ts-requetes")
    apply = [sys.executable, ROOT / "banc/appliquer-statuts.py", "--regles", rules, "--resultats", results]
    others = {}
    for case in ("ts-absent", "ts-seuil", "ts-sans-version", "ts-ancienne-version"):
        path = folder / (case + ".md")
        original = content.replace(b"ts-requetes", case.encode()).replace(b"non-", b"")
        others[path] = original
        path.write_bytes(original)
    # Le seuil est strict. Un booléen périmé ne compense ni l'écart type ni un runtime incompatible.
    rows.extend([{**network, "id": "ts-seuil", "ecart_type": 2},
                 {k: v for k, v in {**network, "id": "ts-sans-version"}.items() if k != "runtime"},
                 {**network, "id": "ts-ancienne-version", "runtime": "Node 22.2.0"}])
    results.write_text(json.dumps(rows))
    for key, value in (("id", "ts-incoherent"), ("langage", "python"), ("ressource", "memoire")):
        rule.write_bytes(content.replace(f"{key}: {network[key]}".encode(), f"{key}: {value}".encode()))
        run(*apply, ok=False)
        assert all(path.read_bytes() == original for path, original in others.items())
    rule.write_bytes(content)
    assert "ts-requetes" in run(*apply, "--dry-run").stdout and rule.read_bytes() == content
    run(*apply)
    assert rule.read_bytes() == content.replace(b"non-", b"", 1)
    for path, original in others.items():
        assert path.read_bytes() == original.replace("statut: prouvée".encode(), "statut: non-prouvée".encode(), 1)
    assert run(*apply, "--dry-run").stdout == ""
    results.write_text(json.dumps(rows[:-3]))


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


def test_transfers(work):
    sys.path.insert(0, str(CORE.parent))
    from mesurer import file_call

    assert file_call(b"12 sendfile(4<pipe:[1]>, 5</fichier>, NULL, 1) = 1")
    assert file_call(b"12 splice(4<pipe:[1]>, NULL, 5</fichier>, NULL, 1, 0) = 1")
    assert not file_call(b"12 splice(4<pipe:[1]>, NULL, 5<pipe:[2]>, NULL, 1, 0) = 1")
    # Même initialisation, mêmes fichiers et même sortie. Seul le nombre de transferts varie.
    template = """import os
with open("entree", "wb") as stream:
    stream.write(bytes(range(128)))
with open("entree", "rb") as src, open("copie", "wb") as dest:
    for _ in range({count}):
        assert {operation} == {size}
with open("copie", "rb") as stream:
    print(stream.read().hex())
"""
    a, b = work / "transferts1.py", work / "transferts2.py"
    for operation in ("os.copy_file_range(src.fileno(), dest.fileno(), {size})",
                      "os.sendfile(dest.fileno(), src.fileno(), None, {size})"):
        for path, count in ((a, 64), (b, 1)):
            size = 128 // count
            path.write_text(template.format(count=count, size=size, operation=operation.format(size=size)))
        row = json.loads(run(sys.executable, CORE, a, b, "--ressource", "es", "--json").stdout)
        if row["mesure_avant"] is not None:
            delta = row["mesure_avant"] - row["mesure_apres"]
            assert delta == 63, (operation, row)
            print(operation.split("(")[0], row["mesure_avant"], "→", row["mesure_apres"],
                  "appels, gain (%)", row["gain_pct"], flush=True)


def test_methods_and_proxy(work):
    paths = []
    for method in ("HEAD", "GET"):
        path = work / f"{method}.py"
        path.write_text("import os, urllib.request, urllib.error\n"
                        f"req = urllib.request.Request(os.environ['BANC_URL'], method='{method}')\n"
                        "try:\n    urllib.request.urlopen(req).close()\n"
                        "except urllib.error.HTTPError as error:\n    assert error.code == 501\nprint('reçu')\n")
        paths.append(path)
    env = {**os.environ, "http_proxy": "http://127.0.0.1:1", "HTTP_PROXY": "http://127.0.0.1:1",
           "ALL_PROXY": "http://127.0.0.1:1", "no_proxy": "", "NO_PROXY": ""}
    row = json.loads(run(sys.executable, CORE, *paths, "--ressource", "reseau", "--json", env=env).stdout)
    assert (row["mesure_avant"], row["mesure_apres"], row["gain_pct"]) == (1, 1, 0)


def test_offline(work):
    source = work / "boucle-locale.py"
    source.write_text("import os, socket, urllib.request\n"
                      "assert {name for _, name in socket.if_nameindex()} == {'lo'}\n"
                      "print(urllib.request.urlopen(os.environ['BANC_URL']).status)\n")
    cmd = [sys.executable, CORE, source, source, "--hors-ligne", "--json"]
    call = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if call.returncode:
        assert not call.stdout and ("unshare:" in call.stderr or "Exécutable introuvable" in call.stderr)
        print("Isolation réseau indisponible :", call.stderr.strip(), flush=True)
    else:
        assert json.loads(call.stdout)["metriques"]["reseau"]["mesure_avant"] == 1


def test_timeouts(work):
    marker = work / "descendant"
    source = work / "bloque.py"
    env = {**os.environ, "MARQUEUR": str(marker)}
    for close_pipes in (False, True):
        # Le processus qui dort est seul à garder les tubes ouverts, ou les ferme avant de dormir.
        source.write_text("import os, time\n"
                          + ("" if close_pipes else "if os.fork(): os._exit(0)\n")
                          + "with open(os.environ['MARQUEUR'], 'w') as f:\n"
                          "    print(os.getpid(), os.environ['BANC_URL'], os.environ['BANC_DIR'], file=f)\n"
                          + ("os.close(1); os.close(2)\n" if close_pipes else "")
                          + "time.sleep(120)\n")
        call = run(sys.executable, CORE, source, source, "--delai", "1", env=env, ok=False, timeout=10)
        assert "délai de 1 s dépassé" in call.stderr and not call.stdout
        pid, url, directory = marker.read_text().split(maxsplit=2)
        assert not Path("/proc", pid).exists() and not Path(directory.strip()).parent.exists()
        with socket.socket() as sock:
            assert sock.connect_ex(("127.0.0.1", urlsplit(url).port)) != 0
    fake_bin = work / "compilateur"
    fake_bin.mkdir()
    javac = fake_bin / "javac"
    javac.write_text("#!/bin/sh\nsleep 120 &\necho $! > \"$MARQUEUR\"\nwait\n")
    javac.chmod(0o755)
    java = TESTS / "cas/java/java-tableau/avant.java"
    call = run(sys.executable, CORE, java, java, "--delai", "1", ok=False, timeout=10,
               env={**env, "PATH": f"{fake_bin}:{os.environ['PATH']}"})
    assert "Compilation" in call.stderr and "délai de 1 s dépassé" in call.stderr
    assert not Path("/proc", marker.read_text().strip()).exists()


if __name__ == "__main__":
    scratch = ROOT / "data/tmp"
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch, prefix="tests-") as temp:
        work = Path(temp)
        test_report_only(work)
        test_suite(work)
        cli_tests(work)
        test_transfers(work)
        test_methods_and_proxy(work)
        test_offline(work)
        test_timeouts(work)
    print("Tous les tests du banc ont réussi.")
