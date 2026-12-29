"""Bande-son de « Lou Drapé ». python3 studio/pantins/son_drape.py sorties/histoires/drape"""
import json, pathlib, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve
ICI = pathlib.Path(__file__).resolve().parent; R = ICI.parents[1]; sys.path[:0] = [str(R / "studio"), str(ICI)]
import assembler as A
from bruits import *
from faster_whisper import WhisperModel
A.VITESSE.update(conteur=1.10, jeanne=1.08, spectre=1.0); A.SERRE = "silenceremove=stop_periods=-1:stop_duration=0.34:stop_silence=0.28:stop_threshold=-40dB,"; dossier = R / sys.argv[1]
h = json.loads((R / "histoires/drape.json").read_text())["scenes"]
PAUSE = {0: .30, 1: .55, 2: .25, 3: .35, 4: .30, 5: .25, 6: .45, 7: .75, 8: .45, 9: .65, 10: .40, 11: .30, 12: .30, 13: .55, 14: .70, 15: 1.15, 16: .45, 17: .35, 18: 1.0, 19: .60, 20: 1.5, 21: 1.0}
def etaler(inst, w, fin):
    i = 0
    while i < len(inst):
        j = i + 1
        while j < len(inst) and inst[j] - inst[i] < .05: j += 1
        if j - i > 1: b = inst[j] if j < len(inst) else fin; q = np.cumsum([0] + [len(m) + 2 for m in w[i:j]]); inst[i:j] = [inst[i] + (b - inst[i]) * float(v) / float(q[-1]) for v in q[:-1]]
        i = j
    return inst
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); t, D, F, mots, voix, faibles = .75, [], [], [], [], []
for i, s in enumerate(h):
    n0 = A.VITESSE["conteur"]; A.VITESSE["conteur"] = .98 if s.get("calme") else n0; x, inst, accord, ent = A.replique(m, s); A.VITESSE["conteur"] = n0; w = A.decoupe(s["texte"]); D.append(t); voix.append(x); F.append(t + x.size / SR); k = 0; inst = etaler([min(v, x.size / SR) for v in inst], w, x.size / SR)
    if accord < .8: faibles.append((i, round(accord, 2), ent))
    while k < len(w):
        j = k + 1
        while j < len(w) and j - k < 3 and len(" ".join(w[k:j + 1])) < 17 and w[j - 1][-1] not in ".!?:,": j += 1
        mots.append({"mots": w[k:j], "instants": [t + v for v in inst[k:j]], "debut": t + inst[k], "fin": t + (inst[j] if j < len(w) else x.size / SR + .15)}); k = j
    t += x.size / SR + PAUSE[i]
fin = t; assert fin > 61.5, fin; n = int(fin * SR); print("à vérifier", faibles); print("durée", round(fin, 1), "s", [round(b - a, 1) for a, b in zip(D, F)])
V, E, MU = np.zeros(n), np.zeros((2, n)), np.zeros(n)
for q, x in zip(D, voix): i = int(q * SR); x = x[: n - i]; V[i:i + len(x)] += x
env = [round(float(np.sqrt((V[int(k / 30 * SR): int(k / 30 * SR) + SR // 20] ** 2).mean() + 1e-12) * 7), 2) for k in range(int(fin * 30) - 2)]
(ICI / "temps_drape.json").write_text(json.dumps({"t": D, "fin": fin, "mots": mots, "env": env}, ensure_ascii=False))
C = json.loads(subprocess.run(["node", "film_drape.js", "coupes"], cwd=ICI, capture_output=True, text=True, check=True).stdout); P = {}
for x in C: P.setdefault(x["r"], []).append((x["d"], x["f"]))
print(len(C), "plans,", round(fin / len(C), 2), "s par plan"); F0 = F; e_, z_ = P[2][0][0], P[21][0][0]; d = lambda r, k=0: P[r][k][0]; f = lambda r, k=0: P[r][k][1]; L = lambda r, k, u: d(r, k) + u * (f(r, k) - d(r, k))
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
boum = A.bande.bruit("boum"); coeur = A.bande.bruit("coeur"); montee = A.bande.bruit("montee")
def os_(): q = temps(.14); return bruit(.14, 700, 5200) * np.exp(-q * 60) + .7 * np.sin(2 * np.pi * 210 * q) * np.exp(-q * 45)
def craque(k=7): y = np.zeros(int(.9 * SR)); [y.__setitem__(slice(i, i + os_().size), y[i:i + os_().size] + os_()[: max(0, y.size - i)]) for i in sorted(g.integers(0, int(.72 * SR), k))]; return y + .10 * grince(.9)[: y.size]
def sabot(a=150): q = temps(.16); return np.sin(2 * np.pi * a * q) * np.exp(-q * 38) + .5 * bruit(.16, 300, 2400) * np.exp(-q * 70)
def galope(a, b, v, pas=.36, eau=0):
    for q in np.arange(a, b, pas):
        for k, w in ((0, 1), (.09, .7), (.18, .85)): poser(sabot(140 + 14 * k * 10), q + k, v * w, .3 * np.sin(q * 3)); eau and poser(bruit(.2, 700, 5000) * np.exp(-temps(.2) * 18), q + k, v * .5 * w, -.3 * np.sin(q * 3))
def hennit(s=1.5): q = temps(s); fr = 620 + 520 * np.exp(-q * 1.6) + 85 * np.sin(2 * np.pi * 11 * q); ph = np.cumsum(fr) / SR; return (np.sin(2 * np.pi * ph) + .7 * np.sin(4 * np.pi * ph) + .45 * np.sin(6 * np.pi * ph) + .5 * bruit(s, 700, 4200)) * (.65 + .35 * np.sin(2 * np.pi * 11 * q)) * np.minimum(1, q * 14) * np.exp(-q * 1.7)
def foule(s): q = temps(s); y = np.zeros(q.size); [y.__iadd__(np.sin(2 * np.pi * np.cumsum(fr * (1 + .09 * np.sin(2 * np.pi * (2.1 + .3 * k) * q + k)) * (1 - .10 * q / s)) / SR) * (.6 + .4 * np.sin(2 * np.pi * (3 + k * .7) * q + k))) for k, fr in enumerate((520, 590, 660, 740, 830, 930, 1040))]; return (y / 4 + .4 * bruit(s, 700, 3200)) * np.minimum(1, q * 8) * np.minimum(1, (s - q) * 6)
boum = A.bande.bruit("boum"); coeur = A.bande.bruit("coeur"); montee = A.bande.bruit("montee")
poser(vent(fin), 0, .10); poser(boum, .05, .6); poser(souffle(.9), 0, .2); poser(cloche(98), .1, .10); poser(craque(), d(0, 1) + .2, .22); poser(craque(11), d(1) + .1, .55); poser(boum, d(1), .5)
poser(boum, d(3, 1), .4); [poser(sabot(120), d(3, 1) + .3 + k * .42, .05) for k in range(3)]; [poser(souffle(.35), d(4, k), .16, .3) or poser(craque(6), d(4, k) + .22, .45, -.2) for k in range(3)]; poser(craque(12), d(4, 3), .60)
[poser(coeur, q, .8) for q in np.arange(d(6, 1), f(6), .8)]; poser(ding(1568, 2093), d(6, 1) + .1, .04); poser(souffle(.4), d(7), .2); poser(boum, L(7, 0, .45), 1.1); poser(cloche(82), L(7, 0, .45), .22); poser(craque(10), L(7, 0, .55), .5)
galope(d(8), d(9), .13); galope(d(9), f(9), .11); [poser(souffle(.8), d(9) + k * .33, .08, .6 - .2 * (k % 7)) for k in range(9)]; tq = L(9, 1, .42); poser(boum, tq, 1.0); poser(cri(.7), tq, .06); poser(cloche(73), tq, .25); poser(coeur, d(10) + .1, .7); poser(coeur, d(10) + 1.5, .7)
galope(d(11), d(13), .30, .32, 1); poser(montee, d(11), .35); poser(hennit(1.2), d(11, 1), .12); poser(vent(d(13) - d(11)), d(11), .32); galope(d(13), f(13), .34, .32, 1); poser(vent(f(13) - d(13)), d(13), .4); [poser(coeur, d(14) + k * .5, 1.1) for k in range(3)]
poser(plouf(), d(15) + .35, .5); poser(plouf(), d(15) + .75, .35, .4); [poser(goutte(300 + 40 * (k % 5)), d(15) + .9 + k * .14, .10, .5 - .25 * (k % 4)) for k in range(9)]; poser(cloche(98), d(16), .12); poser(souffle(1.4), d(16), .22); poser(ding(988, 1318), L(16, 0, .62), .06); poser(coup(140), L(16, 0, .62), .15)
[poser(sabot(170), d(17) + .1 + k * .3, .16, -.4 + .1 * k) for k in range(5)]; poser(foule(f(17, 1) - d(17, 1)), d(17, 1), .15); poser(foule(f(17, 1) - d(17, 1)), d(17, 1) + .04, .10, .6); poser(boum, d(17, 1), .9); poser(hennit(1.6), F[18] - .35, .22, -.2); poser(foule(1.3) * np.linspace(1, .2, int(1.3 * SR))[: foule(1.3).size], F[18] - .2, .035)
poser(boum, d(19), .5); poser(cloche(82), d(19) + .05, .2); poser(craque(12), d(20) + .1, .55); poser(montee, d(20, 1) - .3, .5); noirq = L(20, 1, .90); poser(hennit(1.1), noirq - .75, .22); poser(cri(.8), noirq - .6, .08); poser(boum, noirq, 1.3); poser(cloche(65), noirq, .3)
poser(cloche(196), e_, .12); poser(cloche(294), e_ + .06, .06); poser(souffle(.7), e_ - .1, .22); poser(ding(784, 1175), e_ + .25, .08); poser(cloche(147), z_, .12); [poser(ding(660 + 55 * (k % 6), 990), z_ + .15 + k * .09, .035, .6 - .06 * k) for k in range(18)]
def morceau(nom, a, b, v, depart=0.0, entree=.4, sortie=.3):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("berceuse", 0, L(7, 0, .45), 1.0, 1, .1, .05); morceau("vide", d(8), d(11), .9, 4, .3, .05); morceau("galop", d(11), d(14) - .02, 1.05, 3, .03, .03); morceau("vide", d(15) + .2, d(17, 1), 1.0, 14, .5, .1); morceau("galop", d(17, 1), d(18) - .02, .8, 16, .02, .02); morceau("berceuse", d(19), noirq, 1.0, 22, .2, .03); morceau("berceuse", z_, fin, .7, 1, .2, .8)
q = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, q, "same")) * 9, 0, 1), np.ones(8820) / 8820, "same"); MU *= .60 - .37 * pr; MU[int(noirq * SR):int(z_ * SR)] = 0
ir = salle(1.3); ir /= np.sqrt((ir ** 2).sum()); fant = np.zeros(n)
for i, s in enumerate(h):
    if s["voix"] == "spectre": a, b = int(D[i] * SR), int((F0[i] + .1) * SR); fant[a:b] = V[a:b]
rev = [fftconvolve(E[k] * .5 + .03 * V + .75 * fant, np.roll(ir, 900 * k))[:n] * .13 for k in (0, 1)]; dl = int(.012 * SR); MS = np.stack([MU, np.concatenate([np.zeros(dl), MU[:-dl]]) * .5 + MU * .5])
Y = np.tanh(1.12 * (np.stack([V, V]) + E * .85 + np.stack(rev) + MS)); Y[:, -SR // 4:] *= np.linspace(1, 0, SR // 4); Y *= .84 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
