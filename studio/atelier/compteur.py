#!/usr/bin/env python3
"""Ajoute le compteur de profondeur en haut des sous-titres : python3 compteur.py trou (lit prof.json : [[t, mètres]…], -1 = caché)"""
import json, sys; n = sys.argv[1]; O = f"/home/user/Try/sorties/histoires/{n}/"; A = json.load(open(O + "prof.json")); h = lambda t: f"{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}"; s = open(O + "titres.ass").read(); L = []; i = 0
while i < len(A):
    j = i
    while j + 1 < len(A) and A[j + 1][1] == A[i][1]: j += 1
    if A[i][1] >= 0: v = A[i][1]; c = "FFFFFF" if v < 8000 else "4A9BFF" if v < 11000 else "3A4DFF"; L.append(f"Dialogue: 1,{h(A[i][0])},{h(A[j][0] + .1)},C,,0,0,0,,{{\\c&H{c}&}}− {v:,} m".replace(",", " ", 0).replace(f"{v:,}", f"{v:,}".replace(",", " ")))
    i = j + 1
s = "\n".join(x for x in s.split("\n") if ",C,," not in x and not x.startswith("Style: C,")); s = s.replace("[Events]", "Style: C,Baloo 2,128,&H00FFFFFF,&H00151515,&H80000000,0,1,11,4,8,30,30,250\n[Events]"); open(O + "titres.ass", "w").write(s + "\n" + "\n".join(L)); print(len(L), "valeurs")
