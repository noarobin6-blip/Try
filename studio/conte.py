#!/usr/bin/env python3
"""Montage des contes illustrés : chaque plan est un court film animé (nom.mp4) ou, à défaut, un dessin mis en relief (nom.png + nom_z.png).

    python3 studio/conte.py relief treize        # profondeur de chaque dessin (environnement avec transformers, modèle dans $RELIEF)
    python3 studio/assembler.py monter treize    # appelle ce fichier, en morceaux parallèles
"""

import json
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
W, H, IPS, MONTEURS = 1080, 1920, 30, 3


def relief(nom):
    import numpy as np
    import torch
    from PIL import Image
    from transformers import pipeline
    voir = pipeline("depth-estimation", model=os.environ["RELIEF"], device="cpu")
    for f in sorted((RACINE / "sorties/histoires" / nom / "dessins").glob("p*.png")):
        z = f.with_name(f.stem + "_z.png")
        if f.stem.endswith("_z") or z.exists():
            continue
        p = voir(Image.open(f).convert("RGB"))["predicted_depth"].float().squeeze().numpy()
        p = (p - np.percentile(p, 1)) / (np.percentile(p, 99) - np.percentile(p, 1) + 1e-6)
        Image.fromarray((np.clip(p, 0, 1) * 255).astype(np.uint8)).resize(Image.open(f).size, Image.BICUBIC).save(z)
    print("reliefs prêts")


def morceau(nom, numero):
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    cv2.setNumThreads(2)
    dossier = RACINE / "sorties/histoires" / nom
    dessins, plan = dossier / "dessins", json.loads((dossier / "plan.json").read_text())
    vues, repliques = plan["vues"], plan["repliques"]
    police_ = subprocess.run(["fc-match", "-f", "%{file}", "Inter:weight=210"], capture_output=True, text=True, check=True).stdout
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    coin = np.hypot((gx / W - .5) * 1.05, (gy / H - .5) * 1.0)
    vignette = (1 - 0.75 * np.clip(coin - 0.33, 0, 1) ** 1.25)[..., None].astype(np.float32)
    grain = np.random.default_rng(2).normal(0, 0.006, (H + 64, W + 64, 1)).astype(np.float32)
    h_ = np.random.default_rng(5)
    neige = np.stack([h_.uniform(0, 1, 170), h_.uniform(0, 1, 170), h_.uniform(0, 1, 170) ** 2.6, h_.uniform(0, 6.3, 170)], 1)

    angle = ((np.arctan2(gy - H * 0.46, gx - W / 2) + np.pi) / (2 * np.pi) * 719).astype(np.int32)
    rayon = np.hypot((gx - W / 2) / W, (gy - H * 0.46) / H).astype(np.float32)
    gouttes = np.random.default_rng(9).uniform(0, 1, (150, 4))

    def lignes(im, genre, n):
        """Lignes de vitesse redessinées toutes les deux images, comme à la main."""
        h_ = np.random.default_rng(n // 2)
        if genre == "centre":
            force = np.where(h_.random(720) > 0.80, h_.uniform(0.35, 1, 720), 0).astype(np.float32)
            bord = h_.uniform(0.30, 0.52, 720).astype(np.float32)
            masque = force[angle] * np.clip((rayon - bord[angle]) * 7, 0, 1)
        else:
            masque = np.zeros((H, W), np.float32)
            for _ in range(46):
                y, x, long, ep = h_.integers(0, H), h_.integers(-300, W), h_.integers(250, 900), h_.integers(1, 6)
                if abs(y / H - 0.5) < 0.17 and h_.random() < 0.75:
                    continue  # on garde le sujet lisible
                cv2.line(masque, (int(x), int(y)), (int(x + long), int(y)), float(h_.uniform(0.3, 0.9)), int(ep), cv2.LINE_AA)
        m = (masque * 0.55)[..., None]
        return im * (1 - m) + m * np.float32([0.80, 0.93, 1.0])

    def pluie(im, t):
        calque = np.zeros((H // 2, W // 2), np.float32)
        for x0, y0, g, _ in gouttes:
            y = (y0 + t * (1.9 + 1.6 * g)) % 1.25 - 0.15
            x = (x0 + t * 0.20) % 1.1 - 0.05
            long = 26 + 70 * g
            cv2.line(calque, (int(x * W / 2), int(y * H / 2)), (int(x * W / 2 + long * 0.10), int(y * H / 2 + long)), float(0.22 + 0.33 * g), 1 + int(g > 0.8), cv2.LINE_AA)
        return im + cv2.resize(calque, (W, H))[..., None] * np.float32([0.62, 0.72, 0.80]) * 0.6

    def grand(im):
        """Agrandit en gardant les traits d'encre nets."""
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
        return np.clip(im + 0.55 * (im - cv2.GaussianBlur(im, (0, 0), 1.7)), 0, 1)

    @lru_cache(maxsize=3)
    def film(img):
        f = dessins / f"{img}.mp4"
        if not f.exists():
            return None
        lecteur, images = cv2.VideoCapture(str(f)), []
        while True:
            ok, im = lecteur.read()
            if not ok:
                return images
            images.append(im)

    @lru_cache(maxsize=6)
    def image(img, k):
        return grand(film(img)[k] if k >= 0 else cv2.imread(str(dessins / f"{img}.png")))

    @lru_cache(maxsize=3)
    def profondeur(img):
        z = cv2.imread(str(dessins / f"{img}_z.png"), cv2.IMREAD_GRAYSCALE)
        if z is None:
            return np.zeros((H, W), np.float32)
        z = cv2.GaussianBlur(cv2.dilate(z, np.ones((9, 9))), (0, 0), 5).astype(np.float32) / 255
        return cv2.resize(z, (W, H)) - 0.45

    @lru_cache(maxsize=300)
    def texte(mots, actif, taille, contour, fond):
        police = ImageFont.truetype(police_, taille)
        ligne = " ".join(mots)
        while police.getlength(ligne) > 940:
            taille -= 4
            police = ImageFont.truetype(police_, taille)
        im = Image.new("RGBA", (W, int(taille * 2)))
        d = ImageDraw.Draw(im)
        x = (W - police.getlength(ligne)) / 2
        for q, m in enumerate(mots):
            d.text((x, im.height / 2), m, font=police, anchor="lm", fill="#ffc21a" if q == actif else "white", stroke_width=contour, stroke_fill=fond)
            x += police.getlength(m + " ")
        a = np.asarray(im).astype(np.float32) / 255
        return a[..., [2, 1, 0]] * a[..., 3:], a[..., 3:]

    def coller(im, calque, y):
        c, a = calque
        im[y: y + c.shape[0]] = im[y: y + c.shape[0]] * (1 - a) + c

    def paquets(mots):
        sortie, courant = [], []
        for m in mots:
            courant.append(m)
            if len(courant) == 3 or len(" ".join(courant)) > 13 or m[-1] in ".!?:,":
                sortie.append(courant)
                courant = []
        return sortie + ([courant] if courant else [])

    ffmpeg = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(IPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", str(dossier / f"morceau{numero}.mp4")], stdin=subprocess.PIPE)
    v, q, total = 0, 0, int(plan["duree"] * IPS)
    for n in range(total * numero // MONTEURS, total * (numero + 1) // MONTEURS):
        t = n / IPS
        while v + 1 < len(vues) and t >= vues[v + 1]["debut"]:
            v += 1
        while q + 1 < len(repliques) and t >= repliques[q + 1]["debut"]:
            q += 1
        vue, fx = vues[v], vues[v].get("fx", {})
        tv = t - vue["debut"]
        u = min(1, tv / vue["duree"])
        sens = {"avant": u, "arriere": 1 - u}.get(vue["mv"], 0.4)
        zoom = 1.04 + 0.09 * sens + 0.05 * max(0, 1 - tv / 0.16) ** 2
        choc = fx.get("secousse", 0) * (np.exp(-tv * 3.2) + 0.08)
        ox = 4 * np.sin(t * 1.3) + choc * np.sin(t * 47)
        oy = 5 * np.sin(t * 0.9 + 1) + choc * np.sin(t * 59 + 1)
        images = film(vue["img"])
        if images and "jusque" in fx:  # on s'arrête avant que l'animation ne sorte du cadre
            images = images[: int(len(images) * fx["jusque"])]
        if images:  # le film est étiré à la durée du plan, deux images voisines fondues
            pos = (tv * 24) % (len(images) - 1) if fx.get("boucle") else min(tv * 24, u * (len(images) - 1)) if vue["duree"] < len(images) / 24 and not fx.get("tout") else u * (len(images) - 1)
            k = int(pos)
            a, b = image(vue["img"], k), image(vue["img"], min(k + 1, len(images) - 1))
            source, ampleur = a + (b - a) * (pos - k), 0.45
            if fx.get("echo"):  # traînée : les images précédentes restent un instant
                source = np.minimum(source, 0.45 * source + 0.55 * image(vue["img"], (k - 3) % len(images) if fx.get("boucle") else max(0, k - 3)))
        else:
            source, ampleur = image(vue["img"], -1), 1.0
        rel = profondeur(vue["img"]) * ampleur
        cote = 1 if v % 2 else -1
        ech = 1 / (zoom * (1 + 0.10 * (sens - 0.3) * rel))
        onde = 1.6 * np.sin(gy / 150 + t * 1.7) * (1 - ampleur * 0.0) * (not images)
        mx = (gx - W / 2 - ox) * ech + W / 2 - cote * 62 * (u - 0.5) * rel + onde
        my = (gy - H * 0.5 - oy) * ech + H * 0.5
        im = cv2.remap(source, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

        # la lumière chaude vacille comme une flamme
        chaud = np.clip(im[..., 2:3] - im[..., 0:1] * 1.15 - 0.12, 0, 1)
        flamme = 0.5 + 0.28 * np.sin(t * 11) + 0.22 * np.sin(t * 17.3 + 2)
        petit = cv2.GaussianBlur(cv2.resize(im * chaud, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9)
        im = im * (1 + 0.16 * (flamme - 0.5) * (chaud > 0.05)) + (0.55 + 0.35 * flamme) * cv2.resize(petit, (W, H))
        # neige devant l'objectif
        calque = np.zeros((H // 2, W // 2), np.float32)
        for x0, y0, g, ph in neige if plan.get("neige", True) else []:
            if vue["img"] == "p19a":  # le temps s'est arrêté
                y, x = y0, x0
            else:
                y, x = (y0 + t * (0.10 + 0.34 * g)) % 1.1 - 0.05, (x0 + 0.03 * np.sin(t * 0.9 + ph) - t * 0.02 * (1 + 2 * g)) % 1.0
            cv2.circle(calque, (int(x * W / 2), int(y * H / 2)), int(1 + 9 * g), float(0.75 - 0.45 * g), -1, cv2.LINE_AA)
        calque = cv2.resize(calque * 0.6 + 0.6 * cv2.GaussianBlur(calque, (0, 0), 2.2), (W, H))[..., None]
        im = im * (1 - 0.8 * calque) + calque * np.float32([1.0, 0.96, 0.9]) * 0.8
        if v and v % 3 == 0 and tv < 0.12:
            im = cv2.blur(im, (1 + 2 * int(110 * (1 - tv / 0.12)), 1))
        if v and tv < 0.05 and choc:
            im = im * 1.5 + 0.12
        if vue["replique"] in plan.get("pluie", []) and vue["img"] != "o19b":
            im = pluie(im, t)
        if fx.get("lignes"):
            im = lignes(im, fx["lignes"], n)
        if fx.get("impact"):  # deux images négatives en noir, blanc et orange, puis un éclair qui retombe
            phase = int(tv * IPS)
            if phase < 2 * fx["impact"]:
                clair = (im.mean(axis=2, keepdims=True) < 0.30).astype(np.float32)
                im = clair * (np.float32([0.92, 0.97, 1.0]) if phase % 2 == 0 else np.float32([0.10, 0.52, 1.0])) + 0.02
            else:
                im = im + 0.55 * fx["impact"] * np.exp(-(tv - 2 * fx["impact"] / IPS) * 11)
        if choc > 9:  # les couleurs se décalent sous le choc
            dec = int(min(14, choc / 3))
            im = np.dstack([np.roll(im[..., 0], -dec, axis=1), im[..., 1], np.roll(im[..., 2], dec, axis=1)])
        gris = im.mean(axis=2, keepdims=True)
        im = np.clip(gris + (im - gris) * 1.08, 0, 1)
        dx, dy = (n * 37) % 64, (n * 23) % 64
        im = im * vignette + grain[dy: dy + H, dx: dx + W]

        rep = repliques[q]
        tr = t - rep["debut"] - 0.04
        if tr < rep["voix"] + 0.25:
            actif = max(0, int(np.searchsorted(rep["instants"], tr + 0.03, side="right")) - 1)
            base = 0
            for bloc in paquets(rep["mots"]):
                if actif < base + len(bloc):
                    coller(im, texte(tuple(bloc), actif - base, 98, 13, "#07060f"), 1270)
                    break
                base += len(bloc)
        # compte à rebours calé sur la voix : [réplique, secondes affichées, décalage] ; il se relance à la dernière phrase
        reperes, reste = [(repliques[r[0]]["debut"] + (r[2] if len(r) > 2 else 0), r[1]) for r in plan.get("chrono") or []], None
        if reperes and reperes[0][0] <= t < reperes[-1][0] + 0.7:
            reste = float(np.interp(t, *zip(*reperes)))
        if plan.get("chrono_fin") and t >= repliques[plan["chrono_fin"][0]]["debut"] + 0.5:
            reste = plan["chrono_fin"][1] - (t - repliques[plan["chrono_fin"][0]]["debut"] - 0.5)
        if reste is not None:
            urgence = reste <= 10
            s_ = int(np.ceil(reste))
            battre = 1 + (0.10 if urgence else 0.04) * max(0, 1 - (s_ - reste) / 0.25)
            coller(im, texte((f"{s_ // 60:02d}:{s_ % 60:02d}",), 0 if urgence else -1, int((190 if urgence else 150) * battre), 17, "#07060f"), 250)
        if t < 2.6:
            grossir = 1 + 0.35 * max(0, 1 - t / 0.16)
            for r_, ligne in enumerate(plan["accroche"]):
                coller(im, texte((ligne,), 0 if r_ else -1, int(124 * grossir), 17, "#07060f"), plan["accroche_y"] + r_ * 150 - int(124 * (grossir - 1)))
        ffmpeg.stdin.write((np.clip(im, 0, 1) * 255).astype(np.uint8).tobytes())
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg a échoué")


if __name__ == "__main__":
    morceau(sys.argv[2], int(sys.argv[3])) if sys.argv[1] == "morceau" else relief(sys.argv[2])
