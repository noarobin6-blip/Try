#!/usr/bin/env python3
"""Monte un épisode : python3 studio/monter.py episodes/001-....json

Sort dans sorties/<nom>/ : video.mp4, planche.jpg (contrôle visuel), legende.txt.
"""

import json
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import son
import voix_qwen  # noqa: E402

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


def preparer(episode: dict, bible: dict) -> tuple[list, np.ndarray]:
    """Synthétise les voix, cale chaque scène sur sa réplique et mixe la bande son."""
    scenes, debut = [], 0.0
    for s in episode["scenes"]:
        audio = son.voix(s["texte"], bible["personnages"][s["qui"]]["voix"], bible["langue"],
                         voix_qwen.cle(s["voix"], s["texte"]) if "voix" in s else None)
        duree = len(audio) / son.SR + 0.2
        scenes.append({**s, "debut": debut, "duree": duree, "audio": audio})
        debut += duree
    total = debut + 0.6
    piste = np.zeros(int(total * son.SR) + son.SR, dtype=np.float32)
    montee = np.linspace(0.07, 0.17, int(total * son.SR))
    piste[: int(total * son.SR)] += montee * son.musique(total, episode.get("ambiance", ""))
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
        if len(courant) == 2 or len(" ".join(courant)) > 9 or mot[-1] in ".!?:":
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
    taille = 128
    largeur = lambda ligne: dessin.textlength(" ".join(ligne).upper(), font=police(taille))
    lignes = [p] if largeur(p) <= 900 or len(p) == 1 else [p[:-1], p[-1:]]
    while max(largeur(ligne) for ligne in lignes) > 940:
        taille -= 6
    y, rang = 1230, base
    for ligne in lignes:
        x = (W - largeur(ligne)) / 2
        for mot in ligne:
            couleur = "#ffe81f" if rang == actif else "#ffffff"
            dessin.text((x, y), mot.upper(), font=police(taille), fill=couleur,
                        stroke_width=12, stroke_fill="#120c18")
            x += dessin.textlength(mot.upper() + " ", font=police(taille))
            rang += 1
        y += taille + 24


PLANS = ["large", "gros", "contre", "gros", "cote"]
DUREE_PLAN = 1.7  # changement d'image toutes les 2 s au plus


def etats_3d(scenes: list, total: float) -> list[dict]:
    """Une description par image : qui parle, à quel volume, sous quel angle."""
    etats, k, rang_plan = [], 0, 0
    for n in range(int(total * IPS)):
        temps = n / IPS
        while k + 1 < len(scenes) and temps >= scenes[k + 1]["debut"]:
            k += 1
            rang_plan += max(1, round(scenes[k - 1]["duree"] / DUREE_PLAN))
        s = scenes[k]
        t = temps - s["debut"]
        nb = max(1, round(s["duree"] / DUREE_PLAN))
        longueur = s["duree"] / nb
        plan = min(int(t / longueur), nb - 1)
        i = int(max(t - 0.1, 0) * son.SR)
        morceau = s["audio"][i: i + son.SR // IPS]
        niveau = min(float(np.sqrt(np.mean(morceau ** 2))) * 5, 1.0) if morceau.size else 0.0
        etats.append({"sobre": s.get("sobre", False), "scene": k, "duree": s["duree"], "marche": s.get("marche", {}),
                      "action": s.get("action", {}), "insert": s.get("insert", ""), "aura": s.get("aura", {}), "objet": s.get("objet", ""), "decor": s["decor"], "persos": s["persos"], "qui": s["qui"],
                      "effet": s.get("effet", ""), "foule": bool(s.get("foule")), "tailles": s.get("tailles", {}),
                      "cadre": s.get("cadre", ""), "dos": s.get("dos", []), "cle": bool(s.get("cle")),
                      "fige": bool(s.get("fige")), "t": t, "temps": temps,
                      "u": min((t - plan * longueur) / longueur, 1.0), "niveau": niveau,
                      "plan": PLANS[(rang_plan + plan) % len(PLANS)]})
    return etats


@lru_cache(maxsize=None)
def voile() -> Image.Image:
    """Assombrit légèrement les bords pour guider l'oeil vers le centre."""
    y, x = np.mgrid[0:H, 0:W]
    r = ((x / W - 0.5) ** 2 + (y / H - 0.5) ** 2) / 0.5
    return Image.fromarray((np.clip(r - 0.25, 0, 1) * 150).astype(np.uint8))


def habiller(cadre: Image.Image, scene: dict, etat: dict, total: float, episode: dict, bible: dict) -> None:
    """Accroche, nom, emoji, sous-titres et barre de progression."""
    t, temps = etat["t"], etat["temps"]
    if etat["effet"] == "boom" and t < 0.1:
        cadre.paste(Image.blend(cadre, Image.new("RGB", (W, H), "white"), 0.6 * (1 - t / 0.1)))
    d = ImageDraw.Draw(cadre)
    if temps < 2.3:  # accroche
        grossi = int(96 * (1 + 0.25 * max(0, 1 - temps / 0.25)))
        for rang, ligne in enumerate(episode["accroche"]):
            corps = grossi
            while d.textlength(ligne, font=police(corps)) > 960:
                corps -= 4
            d.text((540, 330 + rang * 125), ligne, font=police(corps), anchor="mm",
                   fill="#ffe81f" if rang else "#ffffff", stroke_width=14, stroke_fill="#d0105a")
    else:
        texte = f"{episode.get('serie', bible['serie']).upper()} · {'PARTIE' if 'serie' in episode else 'ÉP.'} {episode['numero']}"
        d.text((540, 215), texte, font=police(38), fill="white", anchor="mm",
               stroke_width=8, stroke_fill="#120c18")
    nom = bible["personnages"][scene["qui"]]["nom"]
    if nom:
        d.text((540, 1225), nom, font=police(48), fill="#ffe81f", anchor="mm",
               stroke_width=8, stroke_fill="#120c18")
    if scene.get("emoji") and temps >= 2.3:
        pop = min(t / 0.25, 1)
        taille = max(int(220 * (pop + 0.25 * np.sin(np.pi * pop))), 1)
        e = emoji(scene["emoji"]).resize((taille, taille), Image.BILINEAR)
        e = e.rotate(10 * np.sin(5 * t), Image.BICUBIC)
        cadre.paste(e, (840 - taille // 2, 420 - taille // 2), e)
    sous_titre(cadre, scene, t)
    cadre.paste(Image.composite(Image.new("RGB", (W, H), "#05020c"), cadre, voile()))
    d.rectangle((0, 0, int(W * temps / total), 14), fill="#ffe81f")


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
    etats = etats_3d(scenes, duree)
    vignettes = []
    with tempfile.TemporaryDirectory() as images:
        plan = Path(images) / "plan.json"
        plan.write_text(json.dumps(etats))
        subprocess.run(["node", str(RACINE / "studio/3d/rendre.js"), str(plan), images], check=True)
        for n, etat in enumerate(etats):
            s = scenes[etat["scene"]]
            image = Image.open(Path(images) / f"{n:05d}.jpg").convert("RGB")
            habiller(image, s, etat, duree, episode, bible)
            ffmpeg.stdin.write(image.tobytes())
            if len(vignettes) == etat["scene"] and etat["t"] >= s["duree"] * 0.55:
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
