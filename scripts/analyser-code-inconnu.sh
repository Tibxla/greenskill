#!/usr/bin/env bash
# Analyse en lecture seule de dépôts publics jamais vus avec le plugin installé depuis GitHub.
# Usage : scripts/analyser-code-inconnu.sh <propriétaire/dépôt> [<propriétaire/dépôt> …]
# GREENSKILL_RACINE_BAC règle le dossier parent du bac (par défaut ~/data/tmp, hors du dépôt).
# La forme qualifiée /greenskill:greenskill-analyser évite le skill homonyme d’un dépôt analysé.
# Les analyses brutes sont gardées dans <racine>/code-inconnu-<horodatage>/ ; le bac et la copie
# des identifiants sont supprimés à la sortie, même en cas d'échec.
set -euo pipefail
umask 077
(( $# >= 1 )) || { echo "Usage : analyser-code-inconnu.sh <propriétaire/dépôt> …" >&2; exit 2; }

depot=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
racine=$(realpath -m -- "${GREENSKILL_RACINE_BAC:-$HOME/data/tmp}")
[[ "$racine/" != "$depot/"* ]] || { echo "Le bac doit se trouver hors du dépôt." >&2; exit 1; }
source_auth=$(realpath -e -- "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/.credentials.json")

horodatage=$(date +%Y%m%d-%H%M%S)
resultats="$racine/code-inconnu-$horodatage"
bac=''
nettoyer() {
    trap '' HUP INT TERM
    local code=$1
    if [[ -n "$bac" ]]; then
        rm -f -- "$bac/config/.credentials.json" || code=1
        find "$bac" -type d -exec chmod u+rwx -- {} \; 2>/dev/null || true
        rm -rf -- "$bac" || code=1
    fi
    exit "$code"
}
trap 'nettoyer "$?"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -p -- "$resultats"
bac=$(mktemp -d -- "$racine/greenskill-inconnu-$horodatage-XXXXXXXX")
config="$bac/config"
mkdir -- "$config" "$bac/tmp" "$bac/utilisateur" "$bac/depots"
jq -e '.claudeAiOauth | {claudeAiOauth: {accessToken, refreshToken, expiresAt, scopes}}' \
    "$source_auth" > "$config/.credentials.json"

isoler() {
    env -i PATH="$PATH" HOME="$bac/utilisateur" TMPDIR="$bac/tmp" CLAUDE_CONFIG_DIR="$config" \
        GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0 "$@" </dev/null
}

# Installation depuis GitHub, dans une configuration Claude Code neuve.
{
    echo "\$ claude --version"; isoler claude --version
    echo "\$ claude plugin marketplace add Tibxla/greenskill"; isoler claude plugin marketplace add Tibxla/greenskill 2>&1 | tail -n 1
    echo "\$ claude plugin install greenskill@greenskill"; isoler claude plugin install greenskill@greenskill 2>&1 | tail -n 1
    echo "\$ claude plugin list"; isoler claude plugin list 2>&1 | grep -A2 'greenskill@greenskill'
} > "$resultats/installation.txt"
grep -q 'greenskill@greenskill' "$resultats/installation.txt"

consigne='/greenskill:greenskill-analyser . — analyse en lecture seule tout le code applicatif de ce dépôt (sources, hors dépendances, fichiers générés et tests). Rends le tableau des constats classés par impact, les faux positifs écartés et les pistes hors catalogue.'
printf '%s\n' "$consigne" > "$resultats/consigne.txt"

analyser() {
    local nom=$1 dossier="$bac/depots/${1//\//__}" sortie="$resultats/${1//\//__}"
    isoler git clone -q --depth 1 "https://github.com/$nom.git" "$dossier"
    git -C "$dossier" rev-parse HEAD > "$sortie.commit"
    (cd -- "$dossier" && isoler claude -p "$consigne" --allowedTools "Read Glob Grep Skill" \
        --permission-mode dontAsk --output-format text) > "$sortie.md" 2> "$sortie.err" || echo "échec ($?)" >> "$sortie.err"
    # Aucun chemin local dans ce qui sera publié.
    sed -i -e "s|$dossier/||g" -e "s|$dossier|.|g" -e "s|$bac|<bac-à-sable>|g" -e "s|$HOME|~|g" "$sortie.md" "$sortie.err"
}
for nom in "$@"; do analyser "$nom" & done
wait
echo "Analyses écrites dans $resultats"
