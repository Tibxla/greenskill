"""Banc d’essai Linux pour deux programmes autonomes."""

import argparse
import ctypes
import io
import json
import math
import os
import platform
import re
import selectors
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
from serveur_factice import local_server

LANGUAGES = {".ts": "typescript", ".js": "typescript", ".mjs": "typescript",
             ".py": "python", ".java": "java", ".cs": "csharp"}
UNITS = {"cpu": "ms", "memoire": "Ko", "es": "appels", "reseau": "requêtes"}
SUPERVISOR = Path(__file__).resolve().with_name("executer.py")
DEFAULT_TIMEOUT = 60.0


def executable(name):
    path = shutil.which(name)
    if name == "dotnet" and not path:
        path = shutil.which(str(Path.home() / ".dotnet" / "dotnet"))
    if not path:
        raise ValueError(f"Exécutable introuvable : {name}")
    return Path(path).resolve()


def run_command(command, cwd, env, timeout, label, stdout, stderr):
    # Le banc adopte les petits-enfants orphelins afin de pouvoir les attendre par groupe.
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(36, 1, 0, 0, 0) != 0:  # PR_SET_CHILD_SUBREAPER sous Linux
        raise OSError(ctypes.get_errno(), "Impossible de superviser les descendants")
    deadline = time.monotonic() + timeout
    with subprocess.Popen(command, cwd=cwd, env=env, start_new_session=True,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as child, selectors.DefaultSelector() as streams:
        pid_fd = None
        try:
            # Conserver le chef du groupe jusqu'au nettoyage empêche le recyclage de son PID.
            pid_fd = os.pidfd_open(child.pid)
            streams.register(pid_fd, selectors.EVENT_READ, None)
            # La capture par tubes évite de compter les sorties parmi les E/S sur fichier.
            streams.register(child.stdout, selectors.EVENT_READ, stdout)
            streams.register(child.stderr, selectors.EVENT_READ, stderr)
            while streams.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, timeout)
                for stream, _ in streams.select(remaining):
                    if stream.fd == pid_fd:
                        streams.unregister(pid_fd)
                        continue
                    chunk = os.read(stream.fd, 65536)
                    if chunk:
                        stream.data.write(chunk)
                    else:
                        streams.unregister(stream.fd)
        except subprocess.TimeoutExpired:
            raise ValueError(f"{label} : délai de {timeout:g} s dépassé.") from None
        finally:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            if pid_fd is not None:
                os.close(pid_fd)
            child.wait()
            while True:
                try:
                    os.waitpid(-child.pid, 0)
                except ChildProcessError:
                    break
        return child.returncode


def capture(command, cwd, env, timeout, label):
    output = io.BytesIO()
    code = run_command(command, cwd, env, timeout, label, output, output)
    return code, output.getvalue().decode(errors="replace").strip()


def prepare(source, build, env, timeout):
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
        (build.parent / "nuget").mkdir(exist_ok=True)
        (build / "NuGet.Config").write_text(
            "<configuration><packageSources><clear/></packageSources>"
            "<fallbackPackageFolders><clear/></fallbackPackageFolders></configuration>")
        local = build / "cas.cs"
        shutil.copyfile(source, local)
        compile_cmd = [dotnet, "build", local, "-o", build / "bin", "--disable-build-servers",
                       f"-p:RestoreConfigFile={build / 'NuGet.Config'}",
                       f"-p:RestoreSources={build.parent / 'nuget'}", "-p:RestoreAdditionalProjectSources=",
                       "-p:UseSharedCompilation=false", "-p:PublishAot=false", "-p:NuGetAudit=false"]
        run_cmd = [build / "bin" / "cas"]
    label = f"Compilation de {source.name}"
    code, output = capture(compile_cmd, build, env, timeout, label)
    if code:
        raise ValueError(f"{label} impossible :\n{output}")
    return run_cmd


# La synthèse compte les opérations par chemin. Les lectures/écritures génériques
# nécessitent un second passage pour distinguer fichiers, sockets et tubes.
PATH_TRACE = ["-f", "-qq", "-c", "-U", "calls,name", "-e", "trace=%file"]
FD_CALLS = ("read", "write", "readv", "writev", "pread64", "pwrite64", "preadv", "pwritev",
            "preadv2", "pwritev2", "lseek", "fsync", "fdatasync", "ftruncate", "getdents64",
            "fstat", "close", "copy_file_range", "sendfile", "sendfile64", "splice")
FD_TRACE = ["-f", "-qq", "-y", "-s", "0", "-e", "status=successful,failed",
            "-e", "trace=" + ",".join("?" + s for s in FD_CALLS)]
FILE_CALL = re.compile(rb"^\s*(?:\d+\s+)?\w+\(\d+</")

# Si le premier descripteur est un tube ou une socket, le second peut être un fichier.
OTHER_FD = rb"-?\d+(?:<[^/][^>]*>)?"
FILE_DEST = re.compile(rb"^\s*(?:\d+\s+)?(?:sendfile(?:64)?\(" + OTHER_FD +
                       rb", |(?:copy_file_range|splice)\(" + OTHER_FD + rb", [^,]*, )\d+</")


def file_call(line):
    return bool(FILE_CALL.match(line) or FILE_DEST.match(line))


class TraceUnavailable(Exception):
    """Le système a refusé le lancement ou l’attachement du traceur."""


def trace_options(work, env, timeout):
    tracer = shutil.which("strace")
    if not tracer:
        return None, "strace est absent"
    for options in (PATH_TRACE, FD_TRACE):
        try:
            code, detail = capture([tracer, *options, "-o", work / "sonde", "--", "true"],
                                   work, env, timeout, "Sonde strace")
        except OSError as error:
            return None, str(error)
        if code:
            return None, detail or "strace est indisponible"
    return tracer, None


def execute(command, work, env, server, label, timeout, *, measured=False):
    output = work / "sortie"
    errors = work / "erreurs"
    stats = work / "usage"
    if measured:
        command = [sys.executable, "-I", "-S", SUPERVISOR, stats, *command]
    with tempfile.TemporaryDirectory(dir=work, prefix="execution-") as cwd:
        with output.open("wb") as out, errors.open("wb") as err:
            with server.lock:
                baseline = server.requests
            code = run_command(command, cwd, {**env, "BANC_DIR": cwd}, timeout, label, out, err)
        if code:
            detail = errors.read_text(errors="replace")
            if not measured and re.search(r"^.*strace: [^\n]*(?:ptrace|PTRACE_)[^\n]*"
                                          r"(?:Operation not permitted|Permission denied)", detail, re.M):
                raise TraceUnavailable(detail.strip())
            raise ValueError(f"{label} : code de sortie {code}. {detail.strip()}")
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


def count_io(command, tracer, work, env, server, label, timeout):
    trace = work / "trace"
    execute([tracer, *PATH_TRACE, "-o", trace, "--", *command], work, env, server, label, timeout)
    total = re.search(rb"^\s*(\d+)\s+total\s*$", trace.read_bytes(), re.MULTILINE)
    if not total:
        raise ValueError("Synthèse strace illisible.")
    execute([tracer, *FD_TRACE, "-o", trace, "--", *command], work, env, server, label, timeout)
    with trace.open("rb") as lines:
        return int(total[1]) + sum(1 for line in lines if file_call(line))


RUNTIME_CONTRACT = {
    "python": r"CPython 3\.14\.\d+",
    "typescript": r"Node 24\.\d+\.\d+",
    "java": r"Java 25(?:\.\d+)*",
    "csharp": r"\.NET 10\.\d+\.\d+ \(SDK 10\.\d+\.\d+\)",
}


def runtime_version(language, command, work, env, timeout):
    if language == "python":
        return f"{platform.python_implementation()} {platform.python_version()}"
    if language == "typescript":
        probe, pattern, name = [command[0], "--version"], r"^v(\S+)$", "Node"
    elif language == "java":
        probe, pattern, name = [command[0], "-version"], r'version "([^"]+)"', "Java"
    else:
        probe, pattern, name = [executable("dotnet"), "--version"], r"^(\d+\.\S+)$", "SDK"
    code, output = capture(probe, work, env, timeout, f"Version de {name}")
    match = re.search(pattern, output, re.MULTILINE)
    if code or not match:
        raise ValueError(f"Version de {name} indéterminée.")
    return f"{name} {match[1]}"


def dotnet_runtime(host_log):
    # Le lanceur natif indique le framework effectivement chargé pendant la chauffe.
    match = re.search(r"^CoreCLR path = '.*/Microsoft\.NETCore\.App/([^/]+)/libcoreclr\.so'",
                      host_log.read_text(), re.MULTILINE)
    if not match:
        raise ValueError("Version effective de .NET indéterminée pendant la chauffe.")
    return match[1]


def isolate_network():
    """Relance la commande et son serveur dans un espace réseau limité à lo."""
    if {name for _, name in socket.if_nameindex()} == {"lo"}:
        return
    unshare, ip = executable("unshare"), executable("ip")
    # Le shell initialise lo avant de remplacer son processus par le banc.
    os.execv(unshare, [unshare, "--user", "--map-root-user", "--net", "--",
                       "/bin/sh", "-ec", '"$1" link set lo up; shift; exec "$@"', "banc",
                       ip, sys.executable, "-B", *sys.argv])


def is_proven(row):
    pattern = RUNTIME_CONTRACT.get(row["langage"])
    if not pattern or not re.fullmatch(pattern, row.get("runtime") or ""):
        return False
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


def measure(before, after, resource, repetitions, case_id=None, timeout=DEFAULT_TIMEOUT):
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Le délai doit être fini et strictement positif.")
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
        env = {key: value for key, value in os.environ.items() if not key.lower().endswith("_proxy")}
        env.update(no_proxy="*", NO_PROXY="*", TMPDIR=temporary, LC_ALL="C", PYTHONDONTWRITEBYTECODE="1")
        commands = [prepare(src, work / side, env, timeout) for src, side in ((before, "avant"), (after, "apres"))]
        runtime = runtime_version(language, commands[0], work, env, timeout)
        frameworks = []
        tracer, warning = trace_options(work, env, timeout)
        if warning:
            print(f"Avertissement : E/S indisponibles ({warning}).", file=sys.stderr)
        with local_server() as server:
            env["BANC_URL"] = f"http://127.0.0.1:{server.server_port}"
            for turn in range(repetitions + 1):
                for i, cmd in enumerate(commands):
                    invocation_env = env
                    if language == "csharp" and not turn:
                        host_log = work / f"hote-{i}.log"
                        invocation_env = {**env, "DOTNET_HOST_TRACE": "1", "DOTNET_HOST_TRACE_VERBOSITY": "4",
                                          "DOTNET_HOST_TRACEFILE": str(host_log)}
                    metrics = execute(cmd, work, invocation_env, server, ("avant", "après")[i], timeout,
                                      measured=True)
                    if language == "csharp" and not turn:
                        frameworks.append(dotnet_runtime(host_log))
                    if turn:
                        for key, value in metrics.items():
                            samples[i][key].append(value)
            if tracer:
                try:
                    for _ in range(repetitions):
                        for i, cmd in enumerate(commands):
                            calls = count_io(cmd, tracer, work, env, server, ("avant", "après")[i], timeout)
                            samples[i]["es"].append(calls)
                except TraceUnavailable as error:
                    for sample in samples:
                        sample["es"].clear()
                    print(f"Avertissement : E/S indisponibles ({error}).", file=sys.stderr)
    if frameworks:
        if frameworks[0] != frameworks[1]:
            raise ValueError("Les deux programmes utilisent des versions différentes de .NET.")
        runtime = f".NET {frameworks[0]} ({runtime})"
    metrics = {key: {"unite": unit, **summarize(samples[0][key], samples[1][key])}
               for key, unit in UNITS.items()}
    row = {"id": case_id or (before.parent.name if before.stem == "avant" else before.stem),
           "langage": language, "runtime": runtime, "ressource": resource, **metrics[resource],
           "repetitions": repetitions, "metriques": metrics}
    row["prouve"] = is_proven(row)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("avant", type=Path)
    parser.add_argument("apres", type=Path)
    parser.add_argument("--ressource", choices=UNITS, default="cpu")
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--hors-ligne", action="store_true", help="isoler le réseau sur la boucle locale")
    parser.add_argument("--delai", type=float, default=DEFAULT_TIMEOUT, help="secondes par invocation")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.hors_ligne:
            isolate_network()
        result = measure(args.avant, args.apres, args.ressource, args.repetitions, timeout=args.delai)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Erreur du banc : {error}\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    else:
        print(f"{result['id']} ({result['runtime']}) — {result['repetitions']} répétitions")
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
