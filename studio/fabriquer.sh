#!/bin/bash
# Fabrique des histoires de bout en bout, voix et images en parallèle. Relancer la même commande reprend où ça s'est arrêté.
#   studio/fabriquer.sh <python de l'environnement voix> couleurs pardon chaise
cd "$(dirname "$0")/.." || exit 1
PYV=$1; shift
export HF_HUB_DISABLE_PROGRESS_BARS=1
voix() { $PYV studio/voix_qwen.py histoires/$1.json 2>&1 | grep --line-buffered -E "^[0-9]+/|rror"; }
for h in "$@"; do
  N=$(python3 studio/assembler.py manquants $h); echo "$h : $N plans à calculer $(date +%T)"
  RENDUS=()
  for m in 0 1; do
    [ "$N" -gt "$m" ] || continue
    python3 studio/blender/plateau.py sorties/rendu-$h.json sorties/cache_vues $(seq -s, $m 2 $((N-1))) > sorties/rendu-$h-$m.log 2>&1 & RENDUS+=($!)
  done
  voix $h
  for g in 21 58; do python3 studio/assembler.py controler $h || GRAINE=$g voix $h; done
  python3 studio/assembler.py preparer $h || exit 1
  wait "${RENDUS[@]}"
  [ "$(python3 studio/assembler.py manquants $h)" = 0 ] || { echo "plans manquants, voir sorties/rendu-$h-*.log"; exit 1; }
  python3 studio/assembler.py monter $h && echo "FINI $h $(date +%T)"
done
