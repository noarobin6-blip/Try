#!/bin/bash
# Conte illustré de bout en bout : dessins, voix, relief, animation, montage. Relancer la même commande reprend où ça s'est arrêté.
#   ILL=<python dessin+animation> VOIX=<python voix> KLEIN=… LTX=… LTX_CONFIGS=… RELIEF=… ACE=… studio/conter.sh treize
cd "$(dirname "$0")/.." || exit 1
h=$1; P=histoires/${h}_images.json; D=sorties/histoires/$h/dessins
export HF_HUB_DISABLE_PROGRESS_BARS=1 HF_HUB_OFFLINE=1
filtre() { grep -a --line-buffered -oE "(IMAGE|FILM|MUSIQUE) .*|^[0-9]+/.*|[A-Za-z]*Error.*|gestes lus.*|reliefs.*|à redire.*"; }
echo "début $h $(date +%T)"
$ILL studio/illustrer.py $P $D 2>&1 | filtre
$ILL studio/animer.py textes $P $D 2>&1 | filtre
HF_HUB_OFFLINE=0 $VOIX studio/voix_qwen.py histoires/$h.json 2>&1 | filtre
[ -f histoires/${h}_musique.json ] && $ILL studio/composer.py histoires/${h}_musique.json sorties/histoires/$h/musique 2>&1 | filtre
for g in 21 58; do HF_HUB_OFFLINE=0 python3 studio/assembler.py controler $h 2>&1 | filtre; [ "${PIPESTATUS[0]}" = 0 ] || HF_HUB_OFFLINE=0 GRAINE=$g $VOIX studio/voix_qwen.py histoires/$h.json 2>&1 | filtre; done
HF_HUB_OFFLINE=0 python3 studio/assembler.py preparer $h || exit 1
$ILL studio/conte.py relief $h 2>&1 | filtre
python3 studio/assembler.py monter $h && echo "PREMIER MONTAGE $(date +%T)"
[ -f sorties/histoires/$h/plan.json ] || exit 1
$ILL studio/animer.py films $P $D 2>&1 | filtre
python3 studio/assembler.py monter $h && echo "FINI $h $(date +%T)"
