#!/usr/bin/env python3
"""Horloge du film : python3 voix.py roue → sorties/histoires/roue/{voix.wav,temps.json} (phrases et mots minutés)."""
import json, sys, wave; from pathlib import Path; import numpy as np
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "studio")); import assembler as A
from faster_whisper import WhisperModel
nom, vit = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.14; EQ = dict(copain7="equalizer=f=230:t=q:w=1.1:g=-3,equalizer=f=3200:t=q:w=1.1:g=5,highshelf=f=5200:g=6,"); A.SERRE = EQ.get(json.load(open(R / f"histoires/{nom}.json"))["scenes"][0]["voix"], "") + A.SERRE; A.VITESSE["chaude"] = A.VITESSE["complice"] = A.VITESSE["guide"] = A.VITESSE["copain7"] = vit; S = json.load(open(R / f"histoires/{nom}.json"))["scenes"]; m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); t, Y, P = .0, [], []
for i, s in enumerate(S):
    A.VITESSE[s['voix']] = s.get('vit', vit)
    x, d, acc, ent = A.replique(m, s); g = s.get("pause", .11); mots = A.decoupe(s["texte"]); P.append(dict(t=round(t, 3), fin=round(t + len(x) / A.SR, 3), texte=s["texte"], mots=[[w, round(t + a, 3)] for w, a in zip(mots, d)])); Y += [x, np.zeros(int(g * A.SR))]; t += len(x) / A.SR + g
    if acc < .86: print("à réécouter", i, round(acc, 2), s["texte"], "→", ent)
Y.append(np.zeros(int(.9 * A.SR))); y = np.concatenate(Y); o = R / f"sorties/histoires/{nom}"; o.mkdir(parents=True, exist_ok=True); w = wave.open(str(o / "voix.wav"), "wb"); w.setparams((1, 2, A.SR, 0, "NONE", "")); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); json.dump(dict(fin=round(len(y) / A.SR, 3), p=P), open(o / "temps.json", "w"), ensure_ascii=False); print("durée", round(len(y) / A.SR, 1)); [print(i, p["t"], p["texte"][:60]) for i, p in enumerate(P)]
