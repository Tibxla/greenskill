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
        *) echo "Usage : $0 [--essai] [--sans-auth]" >&2; exit 2 ;;
    esac
done

depot=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
racine=$(realpath -m -- "${GREENSKILL_RACINE_BAC:-$HOME/data/tmp}")
if (( ! sans_auth )) && [[ "$racine/" == "$depot/"* ]]; then
    echo "Le bac authentifié doit se trouver hors du dépôt." >&2
    exit 1
fi

bac=''
brouillon=''
nettoyer() {
    local code=$?
    if [[ -n "$bac" ]]; then
        # TMPDIR confine aussi les claude-eval-* de cette exécution au bac.
        # Seuls les dossiers doivent être inscriptibles pour effacer leur contenu.
        find "$bac" -type d -exec chmod u+rwx -- {} \; || code=1
        rm -rf -- "$bac" || code=1
    fi
    if [[ -n "$brouillon" ]]; then rm -f -- "$brouillon" || code=1; fi
    exit "$code"
}
trap nettoyer EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -p -- "$racine"
bac=$(mktemp -d -- "$racine/greenskill-vierge-$(date +%Y%m%d-%H%M%S)-XXXXXXXX")
config_source=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
export CLAUDE_CONFIG_DIR="$bac/config" TMPDIR="$bac/tmp"
mkdir -- "$CLAUDE_CONFIG_DIR" "$TMPDIR" "$bac/projet"
cd -- "$bac/projet"
if (( sans_auth )); then
    echo "Projet et configuration Claude Code vierges créés. Authentification, installation et évaluation sautées."
    exit 0
fi
install -m 600 -- "$config_source/.credentials.json" "$CLAUDE_CONFIG_DIR/.credentials.json"

cible=greenskill@greenskill
transcription="$bac/installation.txt"
noter_commande() {
    printf '$' >> "$transcription"
    printf ' %q' "$@" >> "$transcription"
    printf '\n' >> "$transcription"
}
installer() {
    noter_commande "$@"
    "$@" </dev/null >> "$transcription" 2>&1 || {
        cat "$transcription" >&2
        return 1
    }
}
version=$(claude --version)
installer claude plugin marketplace add Tibxla/greenskill
installer claude plugin install "$cible"
installer claude plugin list

# Pour une source relative, le plugin provient du checkout de la marketplace.
registre="$CLAUDE_CONFIG_DIR/plugins/installed_plugins.json"
entree=$(jq -ec --arg cible "$cible" '.plugins[$cible] | select(length == 1) | .[0]' "$registre")
chemin=$(jq -er '.installPath' <<< "$entree")
revision=$(jq -r '.gitCommitSha // empty' <<< "$entree")
if [[ -z "$revision" ]]; then
    catalogue="$CLAUDE_CONFIG_DIR/plugins/marketplaces/greenskill"
    revision=$(git --git-dir="$catalogue/.git" rev-parse HEAD)
fi
distant=$(git ls-remote --exit-code https://github.com/Tibxla/greenskill.git refs/heads/main)
if [[ "$revision" != "${distant%%$'\t'*}" ]]; then
    echo "La révision installée diffère de la branche main sur GitHub." >&2
    exit 1
fi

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
noter_commande "${commande[@]}"
code_eval=0
"${commande[@]}" </dev/null || code_eval=$?
# Le code 1 peut signaler un diagnostic sous le seuil. Garder les scores complets.
if (( code_eval > 1 )) || [[ ! -s "$bac/comparaison.json" ]]; then
    echo "Évaluation interrompue ou rapport absent (code $code_eval)." >&2
    exit 1
fi

mkdir -p -- "$(dirname -- "$destination")"
brouillon=$(mktemp -- "$destination.XXXXXXXX")
python3 - "$bac" "$version" "$revision" "$chemin" "$cas" "$code_eval" > "$brouillon" <<'PY'
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

racine, version, revision, plugin, filtre, code = sys.argv[1:]
bac = Path(racine)
rapport = json.loads((bac / "comparaison.json").read_text())
if rapport["schemaVersion"] != 1 or rapport.get("partial"):
    sys.exit("Rapport partiel ou format d’évaluation inconnu.")

# Le nom de chaque cas GreenSkill est celui du dossier qui contient prompt.md.
attendus = {p.parent.name for p in (Path(plugin) / "evals").rglob("prompt.md")}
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

def anonymiser(texte):
    texte = texte.replace(racine, "<bac-à-sable>").replace(os.environ["HOME"], "~")
    texte = re.sub(r"/home" r"/[^/\s]+", "~", texte)
    return re.sub(r"[\w.+%-]+@[\w.-]+\.[A-Za-z]{2,}", "<adresse>", texte)

print("# Essai d’installation vierge" if filtre else "# Test d’installation vierge")
print()
print("Test du plugin de `Tibxla/greenskill` le",
      datetime.now(ZoneInfo("Europe/Paris")).strftime("%d/%m/%Y à %H:%M:%S %Z (Europe/Paris)."))
print()
print(f"- Claude Code : {anonymiser(version)}")
print(f"- Commit installé, vérifié sur `origin/main` : `{revision}`")
print(f"- Code de sortie de l’évaluation : {code}")
print()
print("## Commandes depuis le projet vierge et sortie de l’installation\n")
print("```console")
print(anonymiser((bac / "installation.txt").read_text()).rstrip())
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
