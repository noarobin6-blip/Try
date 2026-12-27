#!/usr/bin/env python3
"""Miniature 9:16 : python3 studio/miniature.py image.jpg sortie.jpg "PETITE LIGNE" "GROS MOT" [badge]

Le texte reste dans le carré central, visible même quand la grille du profil recadre en 3:4 ou 4:5.
"""

import subprocess
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

W, H = 1080, 1920
POLICE = subprocess.run(["fc-match", "-f", "%{file}", "Inter:weight=black"], capture_output=True,
                        text=True, check=True).stdout


def texte(dessin, contenu, y, largeur, couleur, contour):
    taille = 260
    while True:
        police = ImageFont.truetype(POLICE, taille)
        if dessin.textlength(contenu, font=police) <= largeur:
            break
        taille -= 4
    dessin.text((W / 2 + 10, y + 14), contenu, font=police, anchor="mm", fill="#12061f",
                stroke_width=20, stroke_fill="#12061f")
    dessin.text((W / 2, y), contenu, font=police, anchor="mm", fill=couleur, stroke_width=16, stroke_fill=contour)


def miniature(source, sortie, haut, fort, badge="", remonte="0"):
    remonte = int(remonte)  # pixels : décale le décor vers le haut pour libérer la place du texte
    im = Image.open(source).convert("RGB")
    echelle = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * echelle), round(im.height * echelle)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width + W) // 2, (im.height + H) // 2))
    if remonte:
        cadre = Image.new("RGB", (W, H))
        cadre.paste(im, (0, -remonte))
        cadre.paste(im.crop((0, H - remonte, W, H)).transpose(Image.FLIP_TOP_BOTTOM), (0, H - remonte))
        im = cadre
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.18)).enhance(1.08)
    voile = Image.new("L", (1, H))
    for y in range(H):
        voile.putpixel((0, y), int(170 * max(0, 1 - abs(y - 1500) / 380)))
    im = Image.composite(Image.new("RGB", (W, H), "#0b0416"), im, voile.resize((W, H)))
    d = ImageDraw.Draw(im)
    texte(d, haut, 1405, 940, "#ffffff", "#d0105a")
    texte(d, fort, 1575, 1000, "#ffe81f", "#12061f")
    if badge:
        police = ImageFont.truetype(POLICE, 50)
        l = d.textlength(badge, font=police) + 70
        d.rounded_rectangle((W / 2 - l / 2, 80, W / 2 + l / 2, 175), 45, fill="#d0105a", outline="white", width=6)
        d.text((W / 2, 128), badge, font=police, anchor="mm", fill="white")
    im.save(sortie, quality=92)


if __name__ == "__main__":
    miniature(*sys.argv[1:])
