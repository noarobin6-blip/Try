#!/bin/bash
# film.sh nom : rend toutes les images (reprise possible), monte image + titres + son
cd "$(dirname "$0")"; N=$1; O=../../sorties/histoires/$N; mkdir -p $O/img
for k in 0 1 2 3; do (for e in 1 2 3; do node rendre.js films/$N.js $O/temps.json $O/img 1080 1920 30 bloc $k 4 && break; done) & done; wait
mkdir -p $O/pol; cp police.ttf $O/pol/; ffmpeg -v error -y -framerate 30 -i $O/img/%05d.jpg -i $O/son.wav -vf "ass=$O/titres.ass:fontsdir=$O/pol" -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 224k -shortest -movflags +faststart ../../sorties/$N.mp4 && ls -la ../../sorties/$N.mp4
