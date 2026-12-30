#!/usr/bin/env python3
"""Bandeau d'état en haut de l'image (PROBLÈME en rouge, RÉGLÉ en vert) : python3 bandeau.py film — lit prof.json : [[début, fin, texte, couleur BGR]…]"""
import json, sys; n = sys.argv[1]; O = f"/home/user/Try/sorties/histoires/{n}/"; A = json.load(open(O + "prof.json")); h = lambda t: f"{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}"; s = open(O + "titres.ass").read()
s = "\n".join(x for x in s.split("\n") if ",B,," not in x and not x.startswith("Style: B,")); s = s.replace("[Events]", "Style: B,Baloo 2,92,&H00FFFFFF,&H00151515,&H00151515,0,3,20,0,8,40,40,215\n[Events]"); L = []
for a, b, x, c in A:
    g = 124 if x.startswith("RÉGLÉ") else min(96, int(96 * 21 / max(21, len(x)))); enc = "&H00FFFFFF&" ; L.append(f"Dialogue: 1,{h(a)},{h(b)},B,,0,0,0,,{{\\fs{g}\\3c&H{c}&\\c&HFFFFFF&\\fscx60\\fscy60\\t(0,110,\\fscx108\\fscy108)\\t(110,190,\\fscx100\\fscy100)}}{x}")
open(O + "titres.ass", "w").write(s + "\n" + "\n".join(L)); print(len(L), "bandeaux")
