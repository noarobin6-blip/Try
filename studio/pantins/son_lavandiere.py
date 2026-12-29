"""Bande-son de « La lavandière de la nuit ». python3 studio/pantins/son_lavandiere.py sorties/histoires/lavandiere"""
import json, pathlib, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve
ICI = pathlib.Path(__file__).resolve().parent; R = ICI.parents[1]; sys.path[:0] = [str(R / "studio"), str(ICI)]
import assembler as A
from bruits import *
from faster_whisper import WhisperModel
A.VITESSE.update(conteur=1.27, mamgoz=1.18, laveuse=1.10, maison=1.12, trepied=1.12, balai=1.15, eau=1.08, chaussette=1.1); A.SERRE = "silenceremove=stop_periods=-1:stop_duration=0.22:stop_silence=0.16:stop_threshold=-40dB,"; dossier = R / sys.argv[1]
h = json.loads((R / "histoires/lavandiere.json").read_text())["scenes"]
PAUSE = {0: .12, 1: .35, 2: .60, 3: .20, 4: .30, 5: .30, 6: .20, 7: .35, 8: .12, 9: .45, 10: 1.0, 11: .45, 12: .25, 13: .22, 14: .30, 15: .22, 16: .30, 17: .22, 18: .45, 19: .75, 20: .30, 21: .35, 22: .20, 23: .65, 24: .45, 25: .45, 26: .30, 27: .45, 28: .45, 29: 2.4}
def etaler(inst, w, fin):
    i = 0
    while i < len(inst):
        j = i + 1
        while j < len(inst) and inst[j] - inst[i] < .05: j += 1
        if j - i > 1: b = inst[j] if j < len(inst) else fin; q = np.cumsum([0] + [len(m) + 2 for m in w[i:j]]); inst[i:j] = [inst[i] + (b - inst[i]) * float(v) / float(q[-1]) for v in q[:-1]]
        i = j
    return inst
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); t, D, F, mots, voix, faibles = .5, [], [], [], [], []
for i, s in enumerate(h):
    x, inst, accord, ent = A.replique(m, s); w = A.decoupe(s["texte"]); D.append(t); voix.append(x); F.append(t + x.size / SR); k = 0; inst = etaler([min(v, x.size / SR) for v in inst], w, x.size / SR)
    if accord < .8: faibles.append((i, round(accord, 2), ent))
    while k < len(w):
        j = k + 1
        while j < len(w) and j - k < 3 and len(" ".join(w[k:j + 1])) < 17 and w[j - 1][-1] not in ".!?:,": j += 1
        mots.append({"mots": w[k:j], "instants": [t + v for v in inst[k:j]], "debut": t + inst[k], "fin": t + (inst[j] if j < len(w) else x.size / SR + .15)}); k = j
    t += x.size / SR + PAUSE[i]
fin = t; n = int(fin * SR); print("à vérifier", faibles); print("durée", round(fin, 1), "s", [round(b - a, 1) for a, b in zip(D, F)])
V, E, MU = np.zeros(n), np.zeros((2, n)), np.zeros(n)
for q, x in zip(D, voix): i = int(q * SR); x = x[: n - i]; V[i:i + len(x)] += x
env = [round(float(np.sqrt((V[int(k / 30 * SR): int(k / 30 * SR) + SR // 20] ** 2).mean() + 1e-12) * 7), 2) for k in range(int(fin * 30) - 2)]
(ICI / "temps_lavandiere.json").write_text(json.dumps({"t": D, "fin": fin, "mots": mots, "env": env}, ensure_ascii=False))
C = json.loads(subprocess.run(["node", "film_lavandiere.js", "coupes"], cwd=ICI, capture_output=True, text=True, check=True).stdout); P = {}
for x in C: P.setdefault(x["r"], []).append((x["d"], x["f"]))
print(len(C), "plans,", round(fin / len(C), 2), "s par plan"); d = lambda r, k=0: P[r][k][0]; f = lambda r, k=0: P[r][k][1]; L = lambda r, k, u: d(r, k) + u * (f(r, k) - d(r, k))
def poser(x, q, v=1.0, pan=0.0):
    i = int(max(0, q) * SR); x = np.asarray(x)[: max(0, n - i)]; E[0, i:i + len(x)] += v * x * np.sqrt((1 - pan) / 2) * 1.41; E[1, i:i + len(x)] += v * x * np.sqrt((1 + pan) / 2) * 1.41
def bruit(s, a, b): return filtre(g.normal(size=int(s * SR)), a, b)
def clap(): q = temps(.2); return bruit(.2, 500, 6000) * np.exp(-q * 45)
def toc(): q = temps(.35); return (np.sin(2 * np.pi * 92 * q) + .6 * np.sin(2 * np.pi * 148 * q)) * np.exp(-q * 17) + .4 * bruit(.35, 300, 1800) * np.exp(-q * 60)
def balaye(): q = temps(.22); return bruit(.22, 1500, 7000) * np.sin(np.pi * q / .22) ** 2
def ding(a=880, b=1320): q = temps(.55); return (np.sin(2 * np.pi * a * q) * np.exp(-q * 9) + np.where(q > .11, np.sin(2 * np.pi * b * (q - .11)) * np.exp(-np.maximum(0, q - .11) * 8), 0)) * np.minimum(1, q * 200)
def ressort(a=260): q = temps(.32); return np.sin(2 * np.pi * np.cumsum(a + a * 2.4 * q / .32 + 40 * np.sin(2 * np.pi * 26 * q)) / SR) * np.exp(-q * 7)
def grince(s=.9): q = temps(s); fr = 330 + 130 * np.sin(2 * np.pi * 1.3 * q) + 60 * q; ph = np.cumsum(fr) / SR; return np.sign(np.sin(2 * np.pi * ph)) * .3 * (.5 + .5 * np.sin(2 * np.pi * 27 * q)) * np.sin(np.pi * q / s)
def goutte(a=900): q = temps(.2); return np.sin(2 * np.pi * (a + a * q / .2) * q) * np.exp(-q * 24)
def plouf(): q = temps(.7); return bruit(.7, 250, 3200) * np.exp(-q * 6) + .4 * np.sin(2 * np.pi * (160 - 90 * q) * q) * np.exp(-q * 8)
def cri(s=1.3): q = temps(s); y = np.zeros(q.size); [y.__iadd__(np.sin(2 * np.pi * np.cumsum(fr * (1 + .16 * np.sin(np.pi * q / s)) * (1 + .03 * np.sin(2 * np.pi * 23 * q + k))) / SR) / (1 + .4 * k)) for k, fr in enumerate((740, 930, 1190, 1660))]; return (y + bruit(s, 900, 4500)) * np.minimum(1, q * 20) * np.exp(-q * 1.5)
def fer(a=310): q = temps(1.0); return sum(np.sin(2 * np.pi * a * r * q) * np.exp(-q * (4 + 2 * k)) / (1 + k) for k, r in enumerate((1, 2.76, 5.4)))
def feu(s): x = bruit(s, 200, 1200) * .3; [x.__setitem__(slice(k, k + 300), x[k:k + 300] + g.normal(size=300)[: max(0, x.size - k)] * np.exp(-np.arange(300) / 40)[: max(0, x.size - k)]) for k in g.integers(0, max(1, x.size - 300), int(s * 9))]; return x
boum = A.bande.bruit("boum"); coeur = A.bande.bruit("coeur"); SALLE = [0, 1, 6, 7, 9, 10, 12, 19, 20, 21, 22, 23, 26, 29]
for r in SALLE: poser(feu(P[r][-1][1] - P[r][0][0]), P[r][0][0], .045, .3)
[poser(balaye(), q, .16, w) for q, w in ((.05, -.5), (.5, -.2), (.95, .1), (1.4, .3))]; [poser(poc(150), q, .18) for q in (.25, .7, 1.15)]; poser(grince(.8), d(1) + .1, .16, .3); poser(vent(1.4), d(1, 1), .35, .3); poser(boum, d(1, 1) + .12, .6); poser(cloche(147), d(1, 1) + .15, .06)
poser(boum, d(2), .7); [poser(goutte(700 + 60 * (k % 5)), d(2) + .1 + k * .13, .07, .5 - k % 3 * .5) for k in range(12)]; [poser(poc(420 + 14 * k), d(2) + .2 + k * .035, .04) for k in range(20)]
poser(A.bande.bruit("montee"), d(3) - .1, .12); poser(plouf(), L(3, 0, .31), .45); [poser(pasv, d(3, 1) + k * .4, .12, -.3 + .15 * k) for k, pasv in enumerate([coup(90)] * 4)]; [poser(clap(), q, .2) for q in np.arange(d(3, 2), f(3, 2) - .1, .33)]; [poser(goutte(), q, .05, .4) for q in np.arange(d(3, 2), f(5, 1), .47)]
poser(cloche(123), d(4), .07); poser(boum, d(4), .4); poser(plouf(), d(4, 1) - .1, .3, .5); poser(vent(1.6), d(4, 1), .15, .5); poser(souffle(.8), d(5, 1), .14, .5); [poser(goutte(520 + 70 * k), d(5, 1) + k * .22, .08, .5) for k in range(5)]
poser(ding(), d(7), .20); poser(coup(140), L(7, 0, .55), .2); poser(ding(1320, 1760), d(7, 1), .10); poser(boum, d(8), .4); poser(coeur, d(8, 1), .7); poser(vent(2), d(8, 1), .18)
[poser(souffle(.35), d(9, k), .16, .4 - .3 * k) for k in range(4)]; poser(fer(), L(9, 1, .4), .22, -.2); poser(ressort(200), d(9, 2), .10); poser(poc(170), L(9, 2, .5), .35, .3); poser(plouf(), L(9, 3, .25), .5, .4)
[poser(toc(), L(10, 0, u), 1.1, .15) or poser(boum, L(10, 0, u), .35) for u in (.38, .58, .78)]; poser(coeur, d(10) + .05, .7); poser(coeur, d(11, 1), .8); poser(grince(.7), d(11), .06, -.4); poser(coeur, d(12), .9); [poser(goutte(600), d(12, 1) + .3 * k, .05) for k in range(4)]
for r, v in ((13, .22), (15, .34), (17, .5)): poser(vent(f(r) - d(r) + .3), d(r), v); poser(boum, d(r), .4 + v)
poser(tremble := bruit(f(17) - d(17), 35, 120), d(17), .7); poser(fer(), d(14), .20); poser(poc(300), d(14), .2); poser(balaye(), d(16), .25); poser(ressort(300), d(16), .10); poser(plouf(), d(18), .3); [poser(goutte(500 + 80 * k), d(18) + .15 * k, .08) for k in range(5)]
poser(cloche(110), d(19, 1), .05); q0 = L(19, 1, .62); [poser(poc(700), q0 + k * .07, .16) for k in range(2)]; poser(ressort(420), d(20), .22, -.3); poser(souffle(.4), d(20), .2); poser(boum, d(21), .6); poser(coup(80), d(21), .4)
[poser(ressort(340 + 30 * (k % 3)), d(22) + k * .385, .16, -.4 + .2 * k) for k in range(int((f(22) - d(22)) / .385))]; [poser(poc(360), q, .16, .4) for q in np.arange(d(22, 1), f(22, 1), .28)]; poser(grince(.6), d(22, 2) + .1, .14, .4); poser(vent(.8), d(22, 2), .2, .4)
poser(souffle(.9), d(23), .35); poser(A.bande.bruit("montee"), d(23) - .2, .2); poser(boum, d(23, 1), 1.0); poser(clap(), L(23, 1, .15), .5); poser(ressort(520), L(23, 1, .15), .2); poser(poc(240), d(24), .3); poser(ressort(180), F[24] + .02, .12)
poser(cri(1.2), d(25) + .05, .10); poser(cri(1.0), d(25) + .1, .06, .6); poser(vent(f(25) - d(25)), d(25), .5); poser(boum, d(25), .9); [poser(oiseau, d(25, 2) + k * .33, .05, .5 - .4 * k) for k, oiseau in enumerate([goutte(1900), goutte(2200), goutte(1700), goutte(2300)])]; poser(ding(1175, 1568), L(25, 2, .3), .10)
[poser(ding(1568, 2093), d(26) + .1 + .3 * k, .05, .5 - .5 * k) for k in range(3)]; poser(vent(2.4), d(27), .16); poser(cloche(123), d(27), .06); poser(coeur, d(27, 1), .8); poser(coeur, d(28) + .1, .9); poser(coeur, d(29, 1), 1.0)
poser(ding(), d(29) - .06, .22); poser(coup(130), d(29, 1) + .1, .4, .4); poser(grince(1.0), d(29, 2), .26, .4); poser(vent(1.4), d(29, 2), .4, .4); noirq = L(29, 2, .93); poser(boum, noirq, 1.2)
def morceau(nom, a, b, v, depart=0.0, entree=.4, sortie=.3):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("lavoir", 0, d(8), .95, 1, .1, .1); morceau("panique", d(8), L(10, 0, .34), .95, 2, .05, .04); morceau("porte", d(11), d(19, 1), .95, 1, .3, .05); morceau("panique", d(20), d(24), 1.05, 12, .02, .03); morceau("porte", d(25), d(25, 2) - .02, .9, 20, .1, .05); morceau("matin", d(25, 2), d(27) - .02, .95, 1, .05, .08); morceau("porte", d(27) + .1, d(28) + .1, .85, 5, .3, .1)
q = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, q, "same")) * 9, 0, 1), np.ones(8820) / 8820, "same"); MU *= .60 - .37 * pr; MU[int(noirq * SR):] = 0
ir = salle(1.3); ir /= np.sqrt((ir ** 2).sum()); fant = np.zeros(n)
for i, s in enumerate(h):
    if s["voix"] == "laveuse": a, b = int(D[i] * SR), int((F[i] + .1) * SR); fant[a:b] = V[a:b]
rev = [fftconvolve(E[k] * .5 + .03 * V + .40 * fant, np.roll(ir, 900 * k))[:n] * .13 for k in (0, 1)]; dl = int(.012 * SR); MS = np.stack([MU, np.concatenate([np.zeros(dl), MU[:-dl]]) * .5 + MU * .5])
Y = np.tanh(1.12 * (np.stack([V, V]) + E * .85 + np.stack(rev) + MS)); Y[:, -SR // 4:] *= np.linspace(1, 0, SR // 4); Y *= .84 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
