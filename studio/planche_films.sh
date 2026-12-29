#!/bin/sh
# planche_films.sh sortie.jpg film.mp4… : six images par plan, une ligne par plan
o=$1; shift; i=0; r=$(mktemp -d); for f in "$@"; do ffmpeg -v error -y -i "$f" -vf "select='not(mod(n,9))',scale=250:-1,tile=6x1" -fps_mode passthrough -frames:v 1 -update 1 $r/$i.png; i=$((i+1)); done
python3 - $r $i $o <<'P'
import sys,cv2,numpy as np
r,n,o=sys.argv[1],int(sys.argv[2]),sys.argv[3]; L=[cv2.imread(f"{r}/{k}.png") for k in range(n)]
if n>1 and n%2: L.append(np.zeros_like(L[0]))
cv2.imwrite(o, L[0] if n==1 else np.vstack([np.hstack([L[k],np.full((L[k].shape[0],12,3),255,np.uint8),L[k+1]]) for k in range(0,len(L),2)]))
P
