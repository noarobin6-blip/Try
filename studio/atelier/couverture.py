#!/usr/bin/env python3
"""Couverture 1080×1920 : python3 couverture.py film instant sortie.jpg "LIGNE 1" "LIGNE 2" (dernière ligne en jaune), texte dans la zone visible de la grille"""
import subprocess, sys, tempfile; from PIL import Image, ImageDraw, ImageFont, ImageEnhance
f, t, o, *L = sys.argv[1:]; Y0 = int(L.pop(0)[2:]) if L[0].startswith("y=") else 1190; d = tempfile.mkdtemp(); A = "/home/user/Try/studio/atelier/"; subprocess.run(["node", A + "rendre.js", A + f"films/{f}.js", f"/home/user/Try/sorties/histoires/{f}/temps.json", d, "1080", "1920", "30", "images", t], check=True); im = ImageEnhance.Color(Image.open(d + "/00000.jpg")).enhance(1.08); g = ImageDraw.Draw(im); y = Y0
for i, l in enumerate(L):
    s = 190
    while ImageFont.truetype(A + "police.ttf", s).getlength(l) > 960: s -= 4
    F = ImageFont.truetype(A + "police.ttf", s); g.text((540, y), l, font=F, anchor="mt", fill="#ffd01f" if i == len(L) - 1 else "white", stroke_width=16, stroke_fill="#14161b"); y += int(s * 1.02)
im.save(o, quality=93)
