#!/usr/bin/env python3
"""Monte un épisode : python3 studio/monter.py episodes/001-....json

Sort dans sorties/<nom>/ : video.mp4, planche.jpg (contrôle visuel), legende.txt.
"""

import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import dessins  # noqa: E402
import son  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
W, H, IPS = 1080, 1920, 30


def _police(motif: str) -> str:
    return subprocess.run(["fc-match", "-f", "%{file}", motif], capture_output=True,
                          text=True, check=True).stdout


GRAS = _police("DejaVu Sans:bold")
EMOJI = _police("Noto Color Emoji")


@lru_cache(maxsize=None)
def police(taille: int):
    return ImageFont.truetype(GRAS, taille)


@lru_cache(maxsize=None)
def emoji(signe: str) -> Image.Image:
    im = Image.new("RGBA", (160, 160))
    ImageDraw.Draw(im).text((80, 80), signe, font=ImageFont.truetype(EMOJI, 109),
                            embedded_color=True, anchor="mm")
    return im.resize((300, 300), Image.LANCZOS)


perso = lru_cache(maxsize=None)(dessins.perso)
decor = lru_cache(maxsize=None)(dessins.decor)


def preparer(episode: dict, bible: dict) -> tuple[list, np.ndarray]:
    """Synthétise les voix, cale chaque scène sur sa réplique et mixe la bande son."""
    scenes, debut = [], 0.0
    for s in episode["scenes"]:
        audio = son.voix(s["texte"], bible["personnages"][s["qui"]]["voix"], bible["langue"])
        duree = len(audio) / son.SR + 0.35
        scenes.append({**s, "debut": debut, "duree": duree, "audio": audio})
        debut += duree
    total = debut + 0.6
    piste = np.zeros(int(total * son.SR) + son.SR, dtype=np.float32)
    piste[: int(total * son.SR)] += 0.09 * son.musique(total)
    for s in scenes:
        i = int(s["debut"] * son.SR)
        for x, decalage in ((son.bruitage(s.get("effet", "")), 0), (s["audio"] * 0.95, int(0.1 * son.SR))):
            piste[i + decalage: i + decalage + len(x)] += x
    return scenes, piste[: int(total * son.SR)]


def groupes(texte: str) -> list[list[str]]:
    """Découpe en sous-titres courts, coupés aussi à la ponctuation."""
    paquets, courant = [], []
    for mot in texte.replace(" !", "\u00a0!").replace(" ?", "\u00a0?").replace(" :", "\u00a0:").split(" "):
        courant.append(mot)
        if len(courant) == 3 or len(" ".join(courant)) > 14 or mot[-1] in ".!?:":
            paquets.append(courant)
            courant = []
    return paquets + ([courant] if courant else [])


def sous_titre(image: Image.Image, scene: dict, t: float) -> None:
    paquets = groupes(scene["texte"])
    mots = [m for p in paquets for m in p]
    poids = np.cumsum([len(m) + 2 for m in mots])
    parle = max(t - 0.1, 0) / (len(scene["audio"]) / son.SR)
    actif = int(min(np.searchsorted(poids / poids[-1], parle), len(mots) - 1))
    base = 0
    for p in paquets:
        if actif < base + len(p):
            break
        base += len(p)
    dessin = ImageDraw.Draw(image)
    taille = 100
    largeur = lambda ligne: dessin.textlength(" ".join(ligne).upper(), font=police(taille))
    lignes = [p] if largeur(p) <= 900 or len(p) == 1 else [p[:-1], p[-1:]]
    while max(largeur(ligne) for ligne in lignes) > 940:
        taille -= 6
    y, rang = 1290, base
    for ligne in lignes:
        x = (W - largeur(ligne)) / 2
        for mot in ligne:
            couleur = "#ffe81f" if rang == actif else "#ffffff"
            dessin.text((x, y), mot.upper(), font=police(taille), fill=couleur,
                        stroke_width=12, stroke_fill="#120c18")
            x += dessin.textlength(mot.upper() + " ", font=police(taille))
            rang += 1
        y += taille + 24


def image_scene(scene: dict, t: float, niveau: float, episode: dict, bible: dict) -> Image.Image:
    cadre = decor(scene["decor"]).copy()
    presents = scene["persos"]
    places = {0: [], 1: [540], 2: [300, 790], 3: [210, 540, 870]}[len(presents)]
    echelle_base = {1: 1.15, 2: 0.82, 3: 0.62}.get(len(presents), 1)
    entree = 1 - (1 - min(t / 0.18, 1)) ** 3
    for rang, (nom, x) in enumerate(zip(presents, places)):
        parle = nom == scene["qui"]
        sprite = perso(nom, parle and niveau > 0.18)
        echelle = echelle_base * (1.06 if parle else 1.0) * (0.85 + 0.15 * entree)
        rebond = niveau * 45 if parle else 6 * np.sin(2.4 * t + rang)
        angle = 4 * np.sin(11 * t) * niveau if parle else 1.2 * np.sin(2 * t + 2 * rang)
        s = sprite.resize((int(sprite.width * echelle), int(sprite.height * echelle * (1 + 0.04 * niveau * parle))),
                          Image.BILINEAR).rotate(angle, Image.BICUBIC, expand=True)
        cadre.paste(s, (int(x - s.width / 2), int(1330 - s.height - rebond + 40)), s)

    effet = scene.get("effet")
    zoom = 1.0 + 0.04 * t / scene["duree"]
    dx = dy = 0.0
    if effet in ("zoom", "boom"):
        zoom += (0.22 if effet == "zoom" else 0.14) * max(0, 1 - t / (1.2 if effet == "zoom" else 0.4))
    if effet == "secousse" and t < 0.5:
        zoom += 0.08
        dx, dy = 30 * np.sin(90 * t), 22 * np.cos(70 * t)
    lw, lh = W / zoom, H / zoom
    gauche = min(max((W - lw) / 2 + dx, 0), W - lw)
    haut = min(max((H - lh) * 0.55 + dy, 0), H - lh)
    cadre = cadre.resize((W, H), Image.BILINEAR, box=(gauche, haut, gauche + lw, haut + lh))
    if effet == "boom" and t < 0.12:
        cadre = Image.blend(cadre, Image.new("RGB", (W, H), "white"), 0.7 * (1 - t / 0.12))

    d = ImageDraw.Draw(cadre)
    d.rounded_rectangle((60, 130, 1020, 290), 40, fill="#ff3d8b", outline="#120c18", width=10)
    d.text((540, 183), bible["serie"].upper(), font=police(46), fill="white", anchor="mm")
    d.text((540, 250), f"ÉP. {episode['numero']} · {episode['titre']}", font=police(36), fill="#ffe81f", anchor="mm")
    nom = bible["personnages"][scene["qui"]]["nom"]
    if nom:
        d.text((540, 1225), nom, font=police(48), fill="#ffe81f", anchor="mm",
               stroke_width=8, stroke_fill="#120c18")
    if scene.get("emoji"):
        pop = min(t / 0.25, 1)
        taille = max(int(230 * (pop + 0.25 * np.sin(np.pi * pop))), 1)
        e = emoji(scene["emoji"]).resize((taille, taille), Image.BILINEAR)
        e = e.rotate(10 * np.sin(5 * t), Image.BICUBIC)
        cadre.paste(e, (870 - taille // 2, 430 - taille // 2), e)
    sous_titre(cadre, scene, t)
    return cadre


def monter(chemin: Path) -> Path:
    bible = json.loads((RACINE / "univers/bible.json").read_text())
    episode = json.loads(chemin.read_text())
    sortie = RACINE / "sorties" / chemin.stem
    sortie.mkdir(parents=True, exist_ok=True)

    scenes, piste = preparer(episode, bible)
    duree = len(piste) / son.SR
    son.ecrire(sortie / "bande.wav", piste)

    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(IPS), "-i", "-", "-i", str(sortie / "bande.wav"),
         "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000",
         "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest",
         str(sortie / "video.mp4")], stdin=subprocess.PIPE)
    vignettes, k = [], 0
    for n in range(int(duree * IPS)):
        temps = n / IPS
        while k + 1 < len(scenes) and temps >= scenes[k + 1]["debut"]:
            k += 1
        s = scenes[k]
        t = temps - s["debut"]
        i = int(max(t - 0.1, 0) * son.SR)
        morceau = s["audio"][i: i + son.SR // IPS]
        niveau = min(float(np.sqrt(np.mean(morceau ** 2))) * 5, 1.0) if morceau.size else 0.0
        image = image_scene(s, t, niveau, episode, bible)
        ffmpeg.stdin.write(image.tobytes())
        if len(vignettes) == k and t >= s["duree"] * 0.55:
            vignettes.append(image.resize((270, 480), Image.LANCZOS))
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg a échoué")

    colonnes = 6
    planche = Image.new("RGB", (270 * colonnes, 480 * ((len(vignettes) + colonnes - 1) // colonnes)), "black")
    for i, v in enumerate(vignettes):
        planche.paste(v, (270 * (i % colonnes), 480 * (i // colonnes)))
    planche.save(sortie / "planche.jpg", quality=88)
    (sortie / "legende.txt").write_text(episode["legende"] + "\n")

    fmt = bible["format"]
    print(f"{sortie / 'video.mp4'} — {duree:.1f} s, {len(scenes)} scènes")
    if not fmt["duree_min_s"] <= duree <= fmt["duree_max_s"]:
        print(f"ATTENTION : durée hors de {fmt['duree_min_s']}-{fmt['duree_max_s']} s")
    return sortie


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    monter(Path(sys.argv[1]).resolve())
