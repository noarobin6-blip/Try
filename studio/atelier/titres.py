#!/usr/bin/env python3
"""Sous-titres ASS : 1 ou 2 mots en grosses capitales, mot-clé en couleur changeante. python3 titres.py roue"""
import json, sys, re; n = sys.argv[1]; J = json.load(open(f"/home/user/Try/sorties/histoires/{n}/temps.json")); L = []; COU = ('1FD0FF', 'FFD84A', '6BF08A', 'E08BFF'); h = lambda t: f"{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}"; PET = set("un une le la les de du des et à au aux en dans sur t'as tu y a ton ta tes son sa ses que qui ça c'est pas il elle se est par pour comme si mais alors donc ces cette".split())
for p in J["p"]:
    W = p["mots"]; G = []; g = []
    for i, (w, t) in enumerate(W):
        g.append((w, t)); s = " ".join(x for x, _ in g)
        if len(g) == 3 or len(s) >= 9 or re.search(r"[,.:?!…]$", w) or i == len(W) - 1 or len(s) + len(W[i + 1][0]) > 13: G.append(g); g = []
    for k, g in enumerate(G):
        a = g[0][1]; b = G[k + 1][0][1] if k + 1 < len(G) else p["fin"] + .06; c = max(range(len(g)), key=lambda i: (len(re.sub(r"\W", "", g[i][0])) if g[i][0].lower().strip(",.?!:") not in PET else 0)); t = " ".join(("{\\c&H" + COU[len(L) % 4] + "&}" + w.strip(",.:").upper() + "{\\c&HFFFFFF&}") if i == c else w.strip(",.:").upper() for i, (w, _) in enumerate(g)); L.append(f"Dialogue: 0,{h(a)},{h(b)},S,,0,0,0,,{{\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)}}{t}")
open(f"/home/user/Try/sorties/histoires/{n}/titres.ass", "w").write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: S,Baloo 2,148,&H00FFFFFF,&H00151515,&H80000000,0,1,12,4,2,30,30,610\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(L)); print(len(L), "titres")
