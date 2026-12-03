#!/usr/bin/env bash
# GREENSKILL_RACINE_BAC règle le dossier parent. --essai limite la campagne à un cas.
set -euo pipefail
umask 077

essai=0
sans_auth=0
for option in "$@"; do
    case "$option" in
        --essai) essai=1 ;;
        --sans-auth) sans_auth=1 ;;
        *) echo "Usage : test-vierge.sh [--essai] [--sans-auth]" >&2; exit 2 ;;
    esac
done

depot=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
racine=$(realpath -m -- "${GREENSKILL_RACINE_BAC:-$HOME/data/tmp}")
if (( ! sans_auth )) && [[ "$racine/" == "$depot/"* ]]; then
    echo "Le bac authentifié doit se trouver hors du dépôt." >&2
    exit 1
fi

# La source peut être relative au répertoire depuis lequel le script est lancé.
if (( ! sans_auth )); then
    source_auth=$(realpath -e -- "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/.credentials.json" 2>/dev/null) || {
        echo "Fichier de session Claude introuvable." >&2
        exit 1
    }
fi

bac=''
brouillon=''
nettoyer() {
    trap '' HUP INT TERM
    local code=$1
    if [[ -n "$bac" ]]; then
        if [[ -d "$bac/config" ]]; then
            chmod u+rwx -- "$bac" "$bac/config" && rm -f -- "$bac/config/.credentials.json" || code=1
        fi
        # Les dossiers de claude-eval peuvent être en lecture seule.
        find "$bac" -type d -exec chmod u+rwx -- {} \; || code=1
        rm -rf -- "$bac" || code=1
    fi
    if [[ -n "$brouillon" ]]; then rm -f -- "$brouillon" || code=1; fi
    exit "$code"
}
trap 'nettoyer "$?"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -p -- "$racine" 2>/dev/null && bac=$(mktemp -d -- "$racine/greenskill-vierge-$(date +%Y%m%d-%H%M%S)-XXXXXXXX" 2>/dev/null) || {
    echo "Création du bac impossible." >&2
    exit 1
}

# Les diagnostics bruts restent dans le bac. Seul le script écrit sur le terminal.
exec 3>&2 2>"$bac/diagnostics"
etape="préparation du bac"
trap 'printf "Échec de l’étape « %s » (code %s).\n" "$etape" "$?" >&3' ERR
config="$bac/config"
mkdir -- "$config" "$bac/tmp" "$bac/projet" "$bac/utilisateur"
cd -- "$bac/projet"
if (( sans_auth )); then
    echo "Projet et configuration Claude Code vierges créés. Authentification, installation et évaluation sautées."
    exit 0
fi
etape="lecture de la session Claude"
# umask 077 crée directement le fichier en 0600. Les autres trousseaux restent à la source.
jq -e '.claudeAiOauth
    | select((.accessToken | type == "string" and length > 0)
             and (.refreshToken | type == "string" and length > 0)
             and (.expiresAt | type == "number") and (.scopes | type == "array"))
    | {claudeAiOauth: {accessToken, refreshToken, expiresAt, scopes}}' \
    "$source_auth" > "$config/.credentials.json"

isoler() {
    env -i PATH="$PATH" HOME="$bac/utilisateur" TMPDIR="$bac/tmp" CLAUDE_CONFIG_DIR="$config" \
        GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_CEILING_DIRECTORIES="$bac" \
        GIT_ALLOW_PROTOCOL=https GIT_TERMINAL_PROMPT=0 "$@" 3>&- </dev/null
}

cible=greenskill@greenskill
transcription="$bac/commandes"
noter_commande() {
    printf '$' >> "$transcription"
    printf ' %q' "$@" >> "$transcription"
    printf '\n' >> "$transcription"
}
# Les seules lignes publiables sont construites avec les arguments fixes et le code.
lancer() {
    local sortie=$1 code=0
    shift
    noter_commande "$@"
    isoler "$@" > "$sortie" || code=$?
    printf 'Code de sortie : %d\n' "$code" >> "$transcription"
    return "$code"
}
etape="version de Claude Code"
lancer "$bac/version" claude --version
etape="ajout de la marketplace"
lancer "$bac/marketplace" claude plugin marketplace add Tibxla/greenskill --json
# La dernière ligne est le résultat JSON, même si Claude a affiché sa progression.
tail -n 1 "$bac/marketplace" | jq -e '
    .command == "marketplace-add" and .outcome == "ok" and .marketplace == "greenskill"' > /dev/null
printf 'Marketplace ajoutée : greenskill\n' >> "$transcription"
etape="installation du plugin"
lancer "$bac/installation" claude plugin install "$cible" --json
tail -n 1 "$bac/installation" | jq -e --arg cible "$cible" '
    .command == "install" and .outcome == "ok" and .pluginId == $cible and .scope == "user"' > /dev/null
printf 'Plugin installé : %s | Portée : user\n' "$cible" >> "$transcription"
etape="liste des plugins"
lancer "$bac/liste.json" claude plugin list --json
version_plugin=$(jq -er --arg cible "$cible" '
    map(select(.id == $cible)) | select(length == 1) | .[0]
    | select(.scope == "user" and .enabled == true) | .version
    | select(type == "string" and test("\\A[0-9]+([.][0-9]+){2}\\z"))' "$bac/liste.json")
printf 'Plugin : %s | Version : %s | Portée : user | Activé : oui\n' \
    "$cible" "$version_plugin" >> "$transcription"

etape="vérification du cache installé"
registre="$config/plugins/installed_plugins.json"
entree=$(jq -ec --arg cible "$cible" '.plugins[$cible] | select(length == 1) | .[0]' "$registre")
chemin=$(realpath -e -- "$(jq -er '.installPath' <<< "$entree")")
[[ -d "$chemin" && "$chemin" == "$config/plugins/cache/"* ]]

etape="vérification de la révision sur GitHub"
revision=$(jq -r '.gitCommitSha // empty' <<< "$entree")
if [[ -z "$revision" ]]; then
    revision=$(isoler git --git-dir="$config/plugins/marketplaces/greenskill/.git" rev-parse HEAD)
fi
distant=$(isoler git ls-remote --exit-code https://github.com/Tibxla/greenskill.git refs/heads/main)
[[ "$revision" =~ ^[0-9a-f]{40}$ && "$distant" == "$revision"$'\trefs/heads/main' ]]

# La marketplace peut être installée depuis une archive sans dossier .git.
# Lire l’arbre GitHub au SHA vérifié donne aussi une référence indépendante du cache.
etape="lecture de l’arbre GitHub"
isoler curl -qfsS "https://api.github.com/repos/Tibxla/greenskill/git/trees/$revision?recursive=1" > "$bac/arbre.json"
etape="vérification des cas installés"
python3 -I - "$bac" "$chemin" <<'PY'
import json
import re
import sys
from pathlib import Path

bac, plugin = map(Path, sys.argv[1:])
arbre = json.loads((bac / "arbre.json").read_text())
if arbre["truncated"] is not False:
    sys.exit(1)
prefixe = "plugins/greenskill/evals/"
attendus = {e["path"][len(prefixe):] for e in arbre["tree"]
            if e["type"] == "blob" and e["path"].startswith(prefixe) and e["path"].endswith("/prompt.md")}
if not attendus or any(not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*/prompt\.md", p) for p in attendus):
    sys.exit(1)
evals = plugin / "evals"
installes = {p.relative_to(evals).as_posix() for p in evals.rglob("prompt.md")
             if p.is_file() and p.resolve().is_relative_to(plugin)}
if installes != attendus:
    sys.exit(1)
(bac / "cas.json").write_text(json.dumps(sorted(p.split("/")[0] for p in attendus)))
PY

commande=(claude plugin eval "$cible" --ablation with-without --runs 1 --threshold 1
          --scaffold --allow-tools Edit Write --no-publish --trust-plugin -j 4
          --output-dir ../resultats --json ../comparaison.json)
destination="$depot/docs/preuves/test-vierge.md"
cas=''
if (( essai )); then
    cas=java-flux-tamponne
    commande+=(--case "$cas")
    destination="$depot/data/tmp/test-vierge-essai.md"
fi
etape="évaluation du plugin"
code_eval=0
lancer "$bac/evaluation" "${commande[@]}" || code_eval=$?
# Le code 1 peut signaler un diagnostic sous le seuil. Garder les scores complets.
if (( code_eval > 1 )) || [[ ! -s "$bac/comparaison.json" ]]; then
    echo "Évaluation interrompue ou rapport absent (code $code_eval)." >&3
    exit 1
fi

etape="validation du rapport d’évaluation"
mkdir -p -- "$(dirname -- "$destination")"
brouillon=$(mktemp -- "$destination.XXXXXXXX")
python3 -I - "$bac" "$revision" "$cas" "$code_eval" > "$brouillon" <<'PY'
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

racine, revision, filtre, code = sys.argv[1:]
bac = Path(racine)
version = (bac / "version").read_text().strip()
if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2} \(Claude Code\)", version):
    sys.exit("Version de Claude Code illisible.")
rapport = json.loads((bac / "comparaison.json").read_text())
if rapport["schemaVersion"] != 1 or rapport.get("partial"):
    sys.exit("Rapport partiel ou format d’évaluation inconnu.")

attendus = set(json.loads((bac / "cas.json").read_text()))
if filtre:
    attendus &= {filtre}
cas = rapport["cases"]
if not attendus or len(cas) != len(attendus) or {c["name"] for c in cas} != attendus:
    sys.exit("Les cas évalués diffèrent de la suite installée.")

lignes = []
for c in cas:
    bras = c["arms"]
    if any(len(bras[nom]) != 1 for nom in ("with", "without")):
        sys.exit(f"Nombre d’essais inattendu pour {c['name']}.")
    avec, sans = bras["with"][0], bras["without"][0]
    for run in (avec, sans):
        if run.get("error") or run.get("skippedPaidGraders") or not 0 <= run["score"] <= 1:
            sys.exit(f"Évaluation incomplète pour {c['name']}.")
    controles = [g["passed"] for g in avec["graders"] if g["name"] == "declenchement"]
    if len(controles) != 1 or not isinstance(controles[0], bool):
        sys.exit(f"Verdict de déclenchement absent ou ambigu pour {c['name']}.")
    lignes.append((c["name"], avec["score"], sans["score"], controles[0]))

print("# Essai d’installation vierge" if filtre else "# Test d’installation vierge")
print()
print("Test du plugin de `Tibxla/greenskill` le",
      datetime.now(ZoneInfo("Europe/Paris")).strftime("%d/%m/%Y à %H:%M:%S %Z (Europe/Paris)."))
print()
print(f"- Claude Code : {version}")
print(f"- Commit installé, vérifié sur `origin/main` : `{revision}`")
print(f"- Code de sortie de l’évaluation : {code}")
print()
print("## Commandes depuis le projet vierge et sortie de l’installation\n")
print("```console")
print((bac / "commandes").read_text().rstrip())
print("```\n")
print("## Résultats\n")
print("Chaque bras effectue un essai. Un score de 1 compte comme réussite.")
print("La colonne « Déclenché » reprend le verdict du contrôle `declenchement` avec plugin.\n")
print("| Cas | Score avec plugin | Score sans plugin | Déclenché |")
print("|---|---:|---:|---|")
for nom, avec, sans, actif in lignes:
    print(f"| `{nom}` | {avec:g} | {sans:g} | {'oui' if actif else 'non'} |")
total = len(lignes)
print(f"\n- Cas évalués : {total}")
print(f"- Réussites avec plugin : {sum(a == 1 for _, a, _, _ in lignes)}/{total}")
print(f"- Réussites sans plugin : {sum(s == 1 for _, _, s, _ in lignes)}/{total}")
print(f"- Déclenchements : {sum(d for _, _, _, d in lignes)}/{total}")
PY
mv -fT -- "$brouillon" "$destination"
brouillon=''
echo "Rapport écrit dans ${destination#"$depot/"}."
exit "$code_eval"
