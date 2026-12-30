#!/bin/bash
# remixer.sh film dossier_theme sortie.mp4 [durée] : change la musique d'un film fini sans refaire les images
N=$1; T=$(realpath -e "$2") && [ -f "$T/grille.json" ] || { echo "thème introuvable : $2"; exit 1; }; D=$(realpath -m "$3"); cd "$(dirname "$0")"; O=../../sorties/histoires/$N; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
sed "s#open(O + \"son.wav\", \"wb\")#open(\"$W/son.wav\", \"wb\")#" films/${N}_son.py > $W/son_film.py; THEME=$T python3 $W/son_film.py || exit 1
ffmpeg -v error -y -i ../../sorties/$N.mp4 -i $W/son.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 224k -shortest ${4:+-t $4} -movflags +faststart "$D" && ls -la "$D"
