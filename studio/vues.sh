#!/bin/sh
# vues.sh sortie.jpg "t t t…" "t t t…" : aperçus en parallèle
o=$1; shift; d=$(mktemp -d); i=0; for l in "$@"; do python3 film_fil.py vues $d/$i.jpg $l & i=$((i+1)); done; wait; python3 -c "
import cv2,numpy as np,sys
cv2.imwrite('$o',np.vstack([cv2.imread('$d/%d.jpg'%k) for k in range($i)]))"
