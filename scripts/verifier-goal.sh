#!/usr/bin/env bash
# Vérificateur du /goal GreenSkill. Contrat fixé par Tibxla : aucun agent ne modifie ce fichier.
# Affiche un verdict OK/KO par critère, puis « GOAL ATTEINT » si tout est OK.
# Lecture seule et rapide : il lit des preuves produites ailleurs, il ne lance ni banc ni evals.
set -u
cd "$(dirname "$0")/.."
CIBLE_REPO="Tibxla/cockpit-namib"
P=plugins/greenskill
ko=0
verdict() { if [ "$2" = 0 ]; then echo "OK  $1"; else echo "KO  $1 :: $3"; ko=1; fi; }

# C1 : plugin et marketplace valides
claude plugin validate "./$P" >/dev/null 2>&1 && claude plugin validate . >/dev/null 2>&1
verdict "C1 plugin et marketplace valides" $? "claude plugin validate échoue"

# C2 : trois skills complets (40 à 500 lignes, plus de mention « en construction »)
r=0; msg=""
for s in greenskill-analyser greenskill-corriger greenskill-mesurer; do
  f="$P/skills/$s/SKILL.md"; n=$(wc -l < "$f" 2>/dev/null || echo 0)
  if [ "$n" -lt 40 ] || [ "$n" -gt 500 ] || grep -qi "en construction\|en cours de construction" "$f" 2>/dev/null; then r=1; msg="$msg $s($n lignes)"; fi
done
verdict "C2 trois SKILL.md complets" $r "$msg"

# C3 : catalogue d'au moins 25 règles, sur au moins 4 langages, chacune avec un statut
mapfile -t regles < <(find "$P" -path '*/regles/*/*.md' -type f 2>/dev/null)
nb=${#regles[@]}
langs=0; [ "$nb" -gt 0 ] && langs=$(printf '%s\n' "${regles[@]}" | awk -F/ 'NF>1{print $(NF-1)}' | sort -u | wc -l)
sans_statut=$(for f in "${regles[@]}"; do grep -qE '^statut: *(prouvée|non-prouvée)' "$f" || echo "$f"; done | wc -l)
[ "$nb" -ge 25 ] && [ "$langs" -ge 4 ] && [ "$sans_statut" -eq 0 ]
verdict "C3 catalogue ≥ 25 règles, ≥ 4 langages, statut partout" $? "$nb règles, $langs langages, $sans_statut sans statut"

# C4 : au moins 15 règles prouvées, chacune avec son cas piégé avant/après dans corpus/<langage>/<id>/
prouvees=(); manquants=0
for f in "${regles[@]}"; do
  if grep -qE '^statut: *prouvée' "$f"; then
    id=$(basename "$f" .md); lg=$(basename "$(dirname "$f")"); prouvees+=("$id")
    ls corpus/"$lg"/"$id"/avant.* corpus/"$lg"/"$id"/apres.* >/dev/null 2>&1 || manquants=$((manquants+1))
  fi
done
[ "${#prouvees[@]}" -ge 15 ] && [ "$manquants" -eq 0 ]
verdict "C4 ≥ 15 règles prouvées avec cas piégé" $? "${#prouvees[@]} prouvées, $manquants sans cas piégé"

# C5 : le banc d'essai a mesuré chaque règle prouvée avec un gain positif
r=1; msg="banc/resultats.json ou docs/resultats.md absent"
if [ -f banc/resultats.json ] && [ -f docs/resultats.md ]; then
  r=0; msg=""
  for id in "${prouvees[@]}"; do
    jq -e --arg id "$id" '[.[] | select(.id==$id and (.gain_pct // 0) > 0)] | length > 0' banc/resultats.json >/dev/null 2>&1 || { r=1; msg="$msg $id"; }
  done
  [ -n "$msg" ] && msg="sans gain mesuré :$msg"
fi
verdict "C5 gains mesurés par le banc pour chaque règle prouvée" $r "$msg"

# C6 : evals avec et sans plugin (claude plugin eval), skill déclenché dans ≥ 90 % des cas, meilleur avec que sans
r=1; msg="docs/preuves/evals.json absent"
if [ -f docs/preuves/evals.json ]; then
  jq -e '.cas_total >= 10 and (.declenche / .cas_total) >= 0.9 and .reussis_avec > .reussis_sans' docs/preuves/evals.json >/dev/null 2>&1
  r=$?; msg="$(jq -c '{cas_total,declenche,reussis_avec,reussis_sans}' docs/preuves/evals.json 2>/dev/null)"
fi
verdict "C6 evals : ≥ 10 cas, déclenché ≥ 90 %, avec > sans" $r "$msg"

# C7 : test d'installation vierge depuis GitHub, postérieur à la dernière modification du plugin
r=1; msg="docs/preuves/test-vierge.md absent"
if [ -f docs/preuves/test-vierge.md ]; then
  t_test=$(git log -1 --format=%ct -- docs/preuves/test-vierge.md 2>/dev/null || echo 0)
  t_plug=$(git log -1 --format=%ct -- "$P" 2>/dev/null || echo 0)
  grep -q "Tibxla/greenskill" docs/preuves/test-vierge.md && [ "${t_test:-0}" -ge "${t_plug:-0}" ]
  r=$?; msg="le test doit citer Tibxla/greenskill et être commité après le dernier changement du plugin"
fi
verdict "C7 test vierge à jour" $r "$msg"

# C8 : application au code cible (tag v1 posé, au moins une PR greenskill/* fusionnée, rapport écrit)
tag=$(git ls-remote --tags "https://github.com/$CIBLE_REPO" v1-sans-greenskill 2>/dev/null | awk '{print $2}' | head -1)
prs=$(gh pr list -R "$CIBLE_REPO" --state merged --json headRefName --jq '[.[] | select(.headRefName | startswith("greenskill/"))] | length' 2>/dev/null || echo 0)
[ -n "$tag" ] && [ "${prs:-0}" -ge 1 ] && [ -f docs/application-cockpit.md ]
verdict "C8 skills appliqués au code cible" $? "tag='${tag:-absent}', PR greenskill/* fusionnées=$prs, rapport=$( [ -f docs/application-cockpit.md ] && echo oui || echo non)"

# C9 : README complet
r=0; msg=""
for h in "## Installation" "## Utilisation" "## Résultats" "## Méthode"; do grep -q "^$h" README.md || { r=1; msg="$msg '$h'"; }; done
grep -qi "en cours pendant la nuit" README.md && { r=1; msg="$msg bandeau-travail-en-cours"; }
verdict "C9 README complet" $r "manque :$msg"

# C10 : dépôt propre, poussé, sans PR ouverte, sans fuite
git fetch -q origin 2>/dev/null
fuite=$(git grep -nE '/home/|@gmail\.com|Claude-Session' -- . ':!scripts/verifier-goal.sh' ':!AGENTS.md' 2>/dev/null | wc -l)
ouvertes=$(gh pr list --state open --json number --jq length 2>/dev/null || echo 99)
[ -z "$(git status --porcelain)" ] && [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main 2>/dev/null)" ] && [ "$(git branch --show-current)" = main ] && [ "$ouvertes" -eq 0 ] && [ "$fuite" -eq 0 ]
verdict "C10 main propre et poussé, 0 PR ouverte, 0 fuite" $? "statut='$(git status --porcelain | wc -l) modifs', PR ouvertes=$ouvertes, fuites=$fuite"

# C11 : journal tenu
n=$(grep -c '^| [0-9]' JOURNAL.md 2>/dev/null || echo 0)
[ "$n" -ge 15 ]
verdict "C11 JOURNAL.md ≥ 15 entrées" $? "$n entrées"

echo "Heure : $(TZ=Europe/Paris date '+%d/%m %H:%M')"
if [ "$ko" = 0 ]; then echo "GOAL ATTEINT"; else echo "GOAL NON ATTEINT"; fi
exit "$ko"
