"""Banc d’essai Linux pour deux programmes autonomes."""

import argparse
import json
import os
import re
import selectors
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from serveur_factice import local_server

LANGUAGES = {".ts": "typescript", ".js": "typescript", ".mjs": "typescript",
             ".py": "python", ".java": "java", ".cs": "csharp"}
UNITS = {"cpu": "ms", "memoire": "Ko", "es": "appels", "reseau": "requêtes"}
SUPERVISOR = Path(__file__).resolve().with_name("executer.py")


def executable(name):
    path = shutil.which(name)
    if name == "dotnet" and not path:
        path = shutil.which(str(Path.home() / ".dotnet" / "dotnet"))
    if not path:
        raise ValueError(f"Exécutable introuvable : {name}")
    return Path(path).resolve()


def prepare(source, build, env):
    language = LANGUAGES[source.suffix]
    if language == "python":
        return [sys.executable, "-B", source]
    if language == "typescript":
        return [executable("node"), source]
    build.mkdir()
    if language == "java":
        compile_cmd = [executable("javac"), "-J-XX:-UsePerfData", "-d", build, source]
        run_cmd = [executable("java"), "-XX:-UsePerfData", f"-Djava.io.tmpdir={env['TMPDIR']}",
                   "-cp", build, "Main"]
    else:
        dotnet = executable("dotnet")
        env.update(DOTNET_ROOT=str(dotnet.parent), DOTNET_CLI_HOME=env["TMPDIR"],
                   NUGET_PACKAGES=str(build.parent / "nuget"), DOTNET_NOLOGO="1",
                   DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_EnableDiagnostics="0",
                   DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE="true",
                   XDG_DATA_HOME=str(build.parent / "share"), XDG_RUNTIME_DIR=env["TMPDIR"],
                   XDG_CONFIG_HOME=str(build.parent / "config"), XDG_CACHE_HOME=str(build.parent / "cache"))
        # Noms identiques et restauration isolée des projets voisins du fichier fourni.
        local = build / "cas.cs"
        shutil.copyfile(source, local)
        compile_cmd = [dotnet, "build", local, "-o", build / "bin", "--disable-build-servers",
                       "-p:UseSharedCompilation=false", "-p:PublishAot=false", "-p:NuGetAudit=false"]
        run_cmd = [build / "bin" / "cas"]
    result = subprocess.run(compile_cmd, cwd=build, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    if result.returncode:
        raise ValueError(f"Compilation de {source.name} impossible :\n{result.stdout.decode(errors='replace')}")
    return run_cmd


# La synthèse compte les opérations par chemin. Les lectures/écritures génériques
# nécessitent un second passage pour distinguer fichiers, sockets et tubes.
PATH_TRACE = ["-f", "-qq", "-c", "-U", "calls,name", "-e", "trace=%file"]
FD_CALLS = ("read", "write", "readv", "writev", "pread64", "pwrite64", "preadv", "pwritev",
            "preadv2", "pwritev2", "lseek", "fsync", "fdatasync", "ftruncate", "getdents64",
            "fstat", "close")
FD_TRACE = ["-f", "-qq", "-yy", "-s", "0", "-e", "trace=" + ",".join("?" + s for s in FD_CALLS)]
FILE_CALL = re.compile(rb"^\s*(?:\d+\s+)?\w+\(\d+</")


class TraceUnavailable(Exception):
    """Le système a refusé le lancement ou l’attachement du traceur."""


def trace_options(work, env):
    tracer = shutil.which("strace")
    if not tracer:
        return None, "strace est absent"
    for options in (PATH_TRACE, FD_TRACE):
        try:
            result = subprocess.run([tracer, *options, "-o", work / "sonde", "--", "true"],
                                    cwd=work, env=env, capture_output=True)
        except OSError as error:
            return None, str(error)
        if result.returncode:
            return None, result.stderr.decode(errors="replace").strip() or "strace est indisponible"
    return tracer, None


def execute(command, work, env, server, label, *, measured=False):
    output = work / "sortie"
    errors = work / "erreurs"
    stats = work / "usage"
    if measured:
        command = [sys.executable, "-I", "-S", SUPERVISOR, stats, *command]
    with tempfile.TemporaryDirectory(dir=work, prefix="execution-") as cwd:
        with output.open("wb") as out, errors.open("wb") as err:
            with server.lock:
                baseline = server.requests
            with subprocess.Popen(command, cwd=cwd, env={**env, "BANC_DIR": cwd},
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE) as child, selectors.DefaultSelector() as streams:
                # Deux tubes évitent de compter la capture du banc parmi les E/S sur fichier.
                streams.register(child.stdout, selectors.EVENT_READ, out)
                streams.register(child.stderr, selectors.EVENT_READ, err)
                while streams.get_map():
                    for stream, _ in streams.select():
                        chunk = os.read(stream.fd, 65536)
                        if chunk:
                            stream.data.write(chunk)
                        else:
                            streams.unregister(stream.fd)
        if child.returncode:
            detail = errors.read_text(errors="replace")
            if not measured and re.search(r"^.*strace: [^\n]*(?:ptrace|PTRACE_)[^\n]*"
                                          r"(?:Operation not permitted|Permission denied)", detail, re.M):
                raise TraceUnavailable(detail.strip())
            raise ValueError(f"{label} : code de sortie {child.returncode}. {detail.strip()}")
        with server.lock:
            requests = server.requests - baseline
    reference = work / "reference"
    if not reference.exists():
        output.replace(reference)
    else:
        with output.open("rb") as actual, reference.open("rb") as expected:
            while chunk := expected.read(65536):
                if actual.read(len(chunk)) != chunk:
                    raise ValueError(f"{label} : sorties standard différentes.")
            if actual.read(1):
                raise ValueError(f"{label} : sorties standard différentes.")
    if measured:
        cpu, rss = stats.read_text().split()
        return {"cpu": float(cpu), "memoire": int(rss), "reseau": requests}


def count_io(command, tracer, work, env, server, label):
    trace = work / "trace"
    execute([tracer, *PATH_TRACE, "-o", trace, "--", *command], work, env, server, label)
    total = re.search(rb"^\s*(\d+)\s+total\s*$", trace.read_bytes(), re.MULTILINE)
    if not total:
        raise ValueError("Synthèse strace illisible.")
    execute([tracer, *FD_TRACE, "-o", trace, "--", *command], work, env, server, label)
    with trace.open("rb") as lines:
        return int(total[1]) + sum(1 for line in lines if FILE_CALL.match(line))


def is_proven(row):
    before, after = row["mesure_avant"], row["mesure_apres"]
    gain, deviation = row["gain_pct"], row["ecart_type"]
    return (row["repetitions"] >= 5 and gain is not None and gain > 0 and
            before is not None and after is not None and deviation is not None and
            before - after > deviation >= 0)


def summarize(before, after):
    if not before or not after:
        return dict(mesure_avant=None, mesure_apres=None, ecart_type=None, gain_pct=None)
    a, b = statistics.mean(before), statistics.mean(after)
    return dict(mesure_avant=a, mesure_apres=b,
                ecart_type=max(statistics.stdev(before), statistics.stdev(after)),
                gain_pct=(a - b) / a * 100 if a else None)


def measure(before, after, resource, repetitions, case_id=None):
    before, after = before.resolve(), after.resolve()
    language = LANGUAGES.get(before.suffix)
    if not language or language != LANGUAGES.get(after.suffix):
        raise ValueError("Deux fichiers d’un même langage pris en charge sont requis.")
    for source in (before, after):
        if not source.is_file():
            raise ValueError(f"Fichier absent : {source}")
    if repetitions < 5:
        raise ValueError("Au moins 5 répétitions sont requises.")
    scratch = (Path.cwd() / "data/tmp").resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    samples = [{key: [] for key in UNITS} for _ in range(2)]
    with tempfile.TemporaryDirectory(dir=scratch, prefix="mesure-") as temporary:
        work = Path(temporary)
        env = {**os.environ, "TMPDIR": temporary, "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"}
        commands = [prepare(src, work / side, env) for src, side in ((before, "avant"), (after, "apres"))]
        tracer, warning = trace_options(work, env)
        if warning:
            print(f"Avertissement : E/S indisponibles ({warning}).", file=sys.stderr)
        with local_server() as server:
            env["BANC_URL"] = f"http://127.0.0.1:{server.server_port}"
            for turn in range(repetitions + 1):
                for i, cmd in enumerate(commands):
                    metrics = execute(cmd, work, env, server, ("avant", "après")[i], measured=True)
                    if turn:
                        for key, value in metrics.items():
                            samples[i][key].append(value)
            if tracer:
                try:
                    for _ in range(repetitions):
                        for i, cmd in enumerate(commands):
                            calls = count_io(cmd, tracer, work, env, server, ("avant", "après")[i])
                            samples[i]["es"].append(calls)
                except TraceUnavailable as error:
                    for sample in samples:
                        sample["es"].clear()
                    print(f"Avertissement : E/S indisponibles ({error}).", file=sys.stderr)
    metrics = {key: {"unite": unit, **summarize(samples[0][key], samples[1][key])}
               for key, unit in UNITS.items()}
    row = {"id": case_id or (before.parent.name if before.stem == "avant" else before.stem),
           "langage": language, "ressource": resource, **metrics[resource],
           "repetitions": repetitions, "metriques": metrics}
    row["prouve"] = is_proven(row)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("avant", type=Path)
    parser.add_argument("apres", type=Path)
    parser.add_argument("--ressource", choices=UNITS, default="cpu")
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = measure(args.avant, args.apres, args.ressource, args.repetitions)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Erreur du banc : {error}\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    else:
        print(f"{result['id']} ({result['langage']}) — {result['repetitions']} répétitions")
        for key, metric in result["metriques"].items():
            before, after = metric["mesure_avant"], metric["mesure_apres"]
            value = "indisponible" if before is None else f"{before:.3f} → {after:.3f} {metric['unite']}"
            print(f"{key} : {value}")
        gain = result["gain_pct"]
        delta = result["ecart_type"]
        print("Gain principal : " + ("indisponible" if gain is None else f"{gain:.2f} %"))
        print("Écart type : " + ("indisponible" if delta is None else f"{delta:.3f} {result['unite']}"))
        print("Statut : " + ("prouvée" if result["prouve"] else "non-prouvée"))


if __name__ == "__main__":
    main()
