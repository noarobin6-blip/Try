#!/bin/bash
# apercu.sh film sortie.jpg colonnes t,t,t…  : planche d'images à instants choisis (4 processus)
cd "$(dirname "$0")"; F=$1; O=$2; C=$3; D=$(mktemp -d); python3 - "$4" $D <<'P'
import sys; T=sys.argv[1].split(","); [open(f"{sys.argv[2]}/l{k}","w").write(",".join(T[k::4])) for k in range(4) if T[k::4]]
P
for k in 0 1 2 3; do [ -f $D/l$k ] && (node rendre.js films/$F.js ../../sorties/histoires/$F/temps.json $D/$k ${LH:-360 640} 30 images "$(cat $D/l$k)" > $D/o$k 2>&1 || cat $D/o$k) & done; wait
python3 - $D $O $C "$4" <<'P'
import sys,glob; from PIL import Image,ImageDraw; D,O,C,T=sys.argv[1:]; C=int(C); T=T.split(","); L=[]
for i,t in enumerate(T):
    f=f"{D}/{i%4}/{i//4:05d}.jpg"
    try: m=Image.open(f)
    except Exception: continue
    ImageDraw.Draw(m).text((8,8),t,fill="yellow",stroke_width=2,stroke_fill="black",font_size=26); L.append(m)
w,h=L[0].size; p=Image.new("RGB",(w*C,h*((len(L)-1)//C+1))); [p.paste(m,(w*(i%C),h*(i//C))) for i,m in enumerate(L)]; p.save(O,quality=90)
P
rm -rf $D
