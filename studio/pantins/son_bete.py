"""Bande-son de « La Bête du Gévaudan » : aucune pause, un bruitage par plan ou presque. python3 studio/pantins/son_bete.py sorties/histoires/bete"""
import json, pathlib, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve
ICI = pathlib.Path(__file__).resolve().parent; R = ICI.parents[1]; sys.path[:0] = [str(R / "studio"), str(ICI)]
import assembler as A
from bruits import *
from faster_whisper import WhisperModel
A.VITESSE.update(conteur=1.36, gaston=1.24); A.SERRE = "silenceremove=stop_periods=-1:stop_duration=0.13:stop_silence=0.09:stop_threshold=-40dB,"; dossier = R / sys.argv[1]
h = json.loads((R / "histoires/bete.json").read_text())["scenes"]
def etaler(inst, w, fin):
    """Des mots collés au même instant (mal reconnus) sont répartis jusqu'au mot suivant bien placé."""
    i = 0
    while i < len(inst):
        j = i + 1
        while j < len(inst) and inst[j] - inst[i] < .05: j += 1
        if j - i > 1:
            b = inst[j] if j < len(inst) else fin; poids = np.cumsum([0] + [len(m) + 2 for m in w[i:j]]); inst[i:j] = [inst[i] + (b - inst[i]) * float(q) / float(poids[-1]) for q in poids[:-1]]
        i = j
    return inst
PAUSE = {2: .22, 7: .06, 11: .05, 14: .05, 17: .06, 20: .38, 21: .05, 23: .05, 24: .06, 25: .06, 30: .9}
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); t, D, fins, mots, voix, faibles = .55, [], [], [], [], []
for i, s in enumerate(h):
    x, inst, accord, ent = A.replique(m, s); fin_x = np.flatnonzero(np.abs(x) > .012); x = x[: fin_x[-1] + int(.03 * SR)] if fin_x.size else x
    D.append(t); voix.append(x); fins.append(t + x.size / SR); w = A.decoupe(s["texte"]); k = 0; inst = [min(v, x.size / SR) for v in inst]; inst = etaler(inst, w, x.size / SR)
    if accord < .8: faibles.append((i, round(accord, 2), ent))
    while k < len(w):
        j = k + 1
        while j < len(w) and j - k < 3 and len(" ".join(w[k:j + 1])) < 17 and w[j - 1][-1] not in ".!?:,": j += 1
        mots.append({"mots": w[k:j], "instants": [t + v for v in inst[k:j]], "debut": t + inst[k], "fin": t + (inst[j] if j < len(w) else x.size / SR + .06)}); k = j
    if i == 3: # la date en chiffres
        a = [b for b in mots if b["debut"] >= t - 1e-6]; q = next(k for k, b in enumerate(a) if any("quatre" in y for y in b["mots"])); mots[len(mots) - len(a): len(mots) - len(a) + q + 1] = [{"mots": ["1764."], "instants": [t], "debut": t, "fin": a[q]["fin"]}]
    t += x.size / SR + PAUSE.get(i, .0)
fin = t; n = int(fin * SR); print("à vérifier", faibles); print("durée", round(fin, 1), "s")
V, E, MU = np.zeros(n), np.zeros((2, n)), np.zeros(n)
for q, x in zip(D, voix): i = int(q * SR); x = x[: n - i]; V[i:i + len(x)] += x
env = [round(float(np.sqrt((V[int(k / 30 * SR): int(k / 30 * SR) + SR // 20] ** 2).mean() + 1e-12) * 7), 2) for k in range(int(fin * 30) - 2)]
(ICI / "temps_bete.json").write_text(json.dumps({"t": D, "fin": fin, "mots": mots, "env": env}, ensure_ascii=False))
C = json.loads(subprocess.run(["node", "film_bete.js", "coupes"], cwd=ICI, capture_output=True, text=True, check=True).stdout); P = {}
for x in C: P.setdefault(x["r"], []).append((x["d"], x["f"]))
print(len(C), "plans,", round(fin / len(C), 2), "s par plan")
def poser(x, q, v=1.0, pan=0.0):
    i = int(max(0, q) * SR); x = np.asarray(x)[: max(0, n - i)]; E[0, i:i + len(x)] += v * x * np.sqrt((1 - pan) / 2) * 1.41; E[1, i:i + len(x)] += v * x * np.sqrt((1 + pan) / 2) * 1.41
def d(r, k=0): return P[r][k][0]
def f(r, k=0): return P[r][k][1]
def milieu(r, k, u): return d(r, k) + (f(r, k) - d(r, k)) * u
def course(a, b, v, p0=0, p1=0, c=2.4):
    for i, q in enumerate(np.arange(a, b, 1 / c / 2)): p = p0 + (p1 - p0) * (q - a) / max(.1, b - a); poser(galop(), q, v, p); poser(galop(), q + .07, v * .8, p)
boum = A.bande.bruit("boum")
for x in C:
    if x["w"]: poser(fouette(.24), x["d"] - .07, .30, -.4)
poser(grogne(1.1), 0, .30); poser(vent(d(3)), 0, .06); poser(grillons(d(3)), 0, .010); course(d(0), f(0), .30, .7, .1); poser(grogne(.8), d(0, 1), .42); poser(boum, d(0, 1), .6); poser(boum, d(1, 1), .35); poser(boum, d(2), 1.0); poser(grogne(1.2), d(2) + .1, .45); [poser(tic(1.4), d(2) + .12 + i * .024, .07) for i in range(20)]
poser(fanfare(), d(3) - .1, .10); course(d(3, 1), f(3, 1), .28, -.5, .4); poser(boing(), d(3, 2) + .1, .10); poser(souffle(1.0), d(3, 3) + .1, .35); poser(grogne(.7), d(3, 3), .25)
poser(scratch(), d(4), .22); poser(boum, d(4) + .08, .8); course(d(4, 1), f(4, 1), .24, -.5, .5, 3.2); course(d(5), f(5), .28, -.5, .7, 3); poser(ding(), d(5, 2) + .12, .22); poser(souffle(.35), d(5, 3) + .12, .22); poser(fanfare(), d(5, 3) + .3, .10)
poser(boing(), d(6), .16); poser(souffle(.2), d(6, 1), .2); [poser(poc(380 + 60 * i), d(6, 2) + .1 + i * .13, .12) for i in range(4)]; poser(tic(.7), d(6, 3) + .25, .22); poser(tic(.5), d(6, 3) + .37, .22)
poser(boing(), milieu(7, 0, .4), .12); poser(halete(2), d(7), .06); poser(grillons(f(7, 1) - d(7, 1)), d(7, 1), .05); course(d(7, 2), f(7, 2), .12, .1, .7, 1.2)
poser(tic(.6), d(8) + .1, .25); poser(tic(.4), d(8) + .24, .3); poser(ding(), d(8, 1), .16); poser(coup_feu(), d(8, 2), .55); poser(boum, d(8, 3) + .1, .9)
poser(cigale(d(12) - d(9)), d(9), .022); poser(boing(), d(9, 1) + .1, .10); [poser(coup(120), d(9, 2) + .08 + i * .2, .22) for i in range(3)]; poser(boum, d(10, 1), .45); poser(boum, d(11, 2), .7)
poser(grillons(d(19) - d(12)), d(12), .012); poser(ding(), d(12) + .05, .08); poser(fouette(.3), milieu(12, 1, .42), .35); poser(siffle(.8), d(13), .05); poser(poc(200), milieu(13, 1, .55), .3); poser(grogne(.5), milieu(13, 1, .7), .22, .5)
[poser(poc(330 - 20 * i), d(14) + .05 + i * .13, .26 - .03 * i, .6 - .15 * i) for i in range(5)]; poser(boum, d(14, 1), .75); [poser(poc(700 + 90 * (i % 3)), d(15) + .1 + i * .19, .07) for i in range(6)]
poser(fouette(.25), d(16) + .1, .35); poser(siffle(.45, 1500, 2300), d(16, 1), .06); poser(fouette(.2), d(16, 2), .3, .5); poser(coup(230), d(16, 3) + .18, .7); poser(boing(), d(16, 3) + .2, .2); [poser(ding(), d(16, 3) + .35 + i * .14, .05) for i in range(3)]
poser(fouette(.25), f(17, 0) - .08, .35); poser(siffle(.45), d(17, 1), .06); poser(grillons(f(17, 2) - d(17, 2)), d(17, 2), .05); poser(fouette(.3), d(17, 3), .5, .6); poser(boum, d(17, 3) + .3, 1.0); poser(coup(70), d(17, 3) + .3, .8); poser(grogne(.8), d(18, 1), .20)
poser(vent(f(19, 3) - d(19)), d(19), .16); poser(A.bande.bruit("coeur"), d(19), .8); poser(boum, d(19, 1), .8); poser(grogne(1.2), d(19, 1), .55); poser(coup(300), d(19, 2) + .08, .4); poser(boum, d(19, 2), .7); poser(souffle(.6), d(19, 3), .25)
poser(scratch(), d(20) - .08, .22); [poser(poc(180), d(20) + .1 + i * .19, .2) for i in range(6)]; poser(halete(5), d(20) + .1, .22); poser(halete(3), d(21), .14, .3); poser(poc(260), milieu(21, 1, .4), .4); poser(siffle(.3, 900, 300), d(21, 2), .08); poser(boum, d(21, 2) + .3, 1.1); poser(filtre(g.normal(size=int(.7 * SR)), 300, 3000) * np.exp(-temps(.7) * 5), d(21, 2) + .3, .5)
course(d(22, 1), f(22, 1), .2); poser(halete(3), d(22, 3), .16); [poser(tic(1.2), d(23) + i * .06, .10) for i in range(int((f(23) - d(23)) * .8 / .06))]; poser(ding(), milieu(23, 0, .82), .2)
poser(grince(.4, 260), d(24), .16); poser(boum, d(24, 1) + .1, .8); poser(boing(), d(24, 1) + .16, .14); poser(fouette(.5), d(24, 3) + .05, .6); poser(siffle(1.0, 700, 2400), d(24, 3) + .1, .06); poser(ding(), f(24, 3) - .14, .30)
poser(boum, d(25), .3); poser(grince(.3, 180), d(26) + .1, .12); [poser(fouette(.18), d(26, k), .4) for k in (1, 2, 3)]; poser(boing(), d(26, 4) + .12, .22); poser(ding(), milieu(27, 0, .5), .12); poser(boum, d(28, 1), .5); poser(filtre(g.normal(size=int(.7 * SR)), 90, 420) * np.sin(np.pi * temps(.7) / .7), milieu(28, 2, .1), .6)
poser(fouette(.25), milieu(29, 0, .35), .35); course(d(29, 1), f(29, 2), .26, -.3, .4, 2.6); poser(halete(4), d(29, 1), .12); poser(cigale(fin - d(30)), d(30), .02); poser(halete(3), d(30), .10, .4); poser(boum, d(30, 1), .5); poser(halete(5), milieu(30, 1, .45), .3, .4)
def morceau(nom, a, b, v, depart=0.0, entree=.06, sortie=.10):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("menace", 0, d(3), 1.0, 4); morceau("gazette", d(3), d(4), 1.0); morceau("gazette", d(4) + .35, d(7), 1.0, 8); morceau("gazette", d(8), d(9), 1.0, 18); morceau("copain", d(9), d(12), .8, 6); morceau("malice", d(12), d(14, 1), 1.0); morceau("malice", d(15), d(17, 2), 1.0, 9); morceau("malice", d(18), d(19), .9, 22)
morceau("menace", d(19), d(20) - .06, 1.0, 14); morceau("copain", d(20) + .2, d(24), 1.0, 0, .02); morceau("copain", d(24, 2), d(29), 1.0, 16); morceau("menace", d(29), d(30), 1.0, 20); morceau("copain", d(30), fin, 1.0, 30, .02, .5)
q = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, q, "same")) * 9, 0, 1), np.ones(6000) / 6000, "same"); MU *= .60 - .36 * pr
ir = salle(1.1); ir /= np.sqrt((ir ** 2).sum()); rev = [fftconvolve(E[k] + .04 * V, np.roll(ir, 700 * k))[:n] * .07 for k in (0, 1)]; dl = int(.011 * SR)
MS = np.stack([MU, np.concatenate([np.zeros(dl), MU[:-dl]]) * .5 + MU * .5]); Y = np.tanh(1.12 * (np.stack([V, V]) + E * .85 + np.stack(rev) + MS)); Y[:, -SR // 5:] *= np.linspace(1, 0, SR // 5); Y *= .87 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
