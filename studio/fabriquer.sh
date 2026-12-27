#!/bin/bash
# Fabrique les histoires de bout en bout : voix, contrôle, rendu, montage. Reprend où il s'était arrêté.
#   studio/fabriquer.sh <python de l'environnement voix> couleurs pardon chaise
cd "$(dirname "$0")/.." || exit 1
PYV=$1; shift
export HF_HUB_DISABLE_PROGRESS_BARS=1
if [ "$PYV" != "reprendre" ]; then  # « reprendre » : voix déjà faites, seulement rendu et montage
while pgrep -f "[v]oix_qwen.py" >/dev/null; do sleep 3; done
for h in "$@"; do $PYV studio/voix_qwen.py histoires/$h.json 2>&1 | grep -E "^[0-9]+/|rror"; done
for g in 21 58; do for h in "$@"; do
  python3 studio/assembler.py controler $h || GRAINE=$g $PYV studio/voix_qwen.py histoires/$h.json 2>&1 | grep -E "^[0-9]+/|rror"
done; done
for h in "$@"; do python3 studio/assembler.py preparer $h || exit 1; done
fi
for h in "$@"; do
  D=sorties/histoires/$h
  N=$(python3 -c "import json;print(len(json.load(open('$D/plan.json'))['vues']))")
  for m in 0 1; do python3 studio/blender/plateau.py $D/plan.json $D/vues $(seq -s, $m 2 $((N-1))) 2>&1 | grep --line-buffered -E "^VUE|rror|line [0-9]+, in" & done; wait
  python3 studio/assembler.py monter $h
  echo "FINI $h $(date +%T)"
done
