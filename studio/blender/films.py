#!/usr/bin/env python3
"""Prépare et assemble les épisodes rendus sous Blender.

    python3 studio/blender/films.py preparer              # voix, bande son, plans image par image
    python3 studio/blender/films.py assembler <nom> <dossier d'images>
"""

import json
import pickle
import subprocess
import sys
from pathlib import Path

from PIL import Image

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "studio"))
import monter  # noqa: E402

monter.IPS = 12  # animation « stop-motion » : deux fois moins d'images à calculer
TRAVAIL = RACINE / "sorties" / "films"


def preparer():
    bible = json.loads((RACINE / "univers/bible.json").read_text())
    TRAVAIL.mkdir(parents=True, exist_ok=True)
    for chemin in sorted((RACINE / "films").glob("*.json")):
        ep = json.loads(chemin.read_text())
        scenes, piste = monter.preparer(ep, bible)
        duree = len(piste) / monter.son.SR
        etats = monter.etats_3d(scenes, duree)
        for e in etats:
            s = scenes[e["scene"]]
            e["objets"], e["panneau"], e["parle"] = s.get("objets", []), s.get("panneau", ""), s["cadre"]
            if s.get("plan"):
                e["plan"] = s["plan"]
        monter.son.ecrire(TRAVAIL / f"{chemin.stem}.wav", piste)
        (TRAVAIL / f"{chemin.stem}.json").write_text(json.dumps({"ciel": ep["ciel"], "etats": etats}))
        (TRAVAIL / f"{chemin.stem}.pkl").write_bytes(pickle.dumps((ep, scenes, duree)))
        print(f"{chemin.stem}: {duree:.1f} s, {len(etats)} images")


def assembler(nom: str, images: Path):
    bible = json.loads((RACINE / "univers/bible.json").read_text())
    ep, scenes, duree = pickle.loads((TRAVAIL / f"{nom}.pkl").read_bytes())
    etats = json.loads((TRAVAIL / f"{nom}.json").read_text())["etats"]
    manquantes = [n for n in range(len(etats)) if not (images / f"{n:05d}.jpg").exists()]
    if manquantes:
        raise SystemExit(f"{len(manquantes)} images manquantes, à partir de {manquantes[0]}")
    bible = {**bible, "serie": "Biscotteville"}
    sortie = TRAVAIL / f"{nom}.mp4"
    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
         "-r", str(monter.IPS), "-i", "-", "-i", str(TRAVAIL / f"{nom}.wav"), "-af", "loudnorm=I=-14:TP=-1.5",
         "-ar", "48000", "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", str(sortie)], stdin=subprocess.PIPE)
    vignettes = []
    for n, e in enumerate(etats):
        s = scenes[e["scene"]]
        image = Image.open(images / f"{n:05d}.jpg").convert("RGB").resize((1080, 1920), Image.LANCZOS)
        monter.habiller(image, s, e, duree, ep, bible)
        ffmpeg.stdin.write(image.tobytes())
        if len(vignettes) == e["scene"] and e["t"] >= s["duree"] * 0.55:
            vignettes.append(image.resize((270, 480), Image.LANCZOS))
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg a échoué")
    planche = Image.new("RGB", (270 * 6, 480 * ((len(vignettes) + 5) // 6)))
    for i, v in enumerate(vignettes):
        planche.paste(v, (270 * (i % 6), 480 * (i // 6)))
    planche.save(TRAVAIL / f"{nom}_planche.jpg", quality=85)
    print(sortie, f"{duree:.1f} s")


if __name__ == "__main__":
    if sys.argv[1] == "preparer":
        preparer()
    else:
        assembler(sys.argv[2], Path(sys.argv[3]))
