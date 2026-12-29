"""Bande-son de « Lou Drapé », version cinéma. python3 studio/pantins/son_drape2.py sorties/histoires/drape2"""
import json, pathlib, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve
ICI = pathlib.Path(__file__).resolve().parent; R = ICI.parents[1]; sys.path[:0] = [str(R / "studio"), str(ICI)]
import assembler as A
from bruits import *
from faster_whisper import WhisperModel
A.VITESSE.update(conteur=1.02); A.SERRE = "silenceremove=stop_periods=-1:stop_duration=0.55:stop_silence=0.50:stop_threshold=-40dB,"; dossier = R / sys.argv[1]
h = json.loads((R / "histoires/drape2.json").read_text())["scenes"]
PAUSE = {0: .45, 1: .40, 2: .55, 3: .45, 4: .40, 5: .55, 6: .70, 7: 1.5, 8: .70, 9: .55, 10: 1.1, 11: .60, 12: .60, 13: .80, 14: .70, 15: 1.9, 16: .60, 17: 1.3, 18: .55, 19: 1.4, 20: 1.1}
def etaler(inst, w, fin):
    i = 0
    while i < len(inst):
        j = i + 1
        while j < len(inst) and inst[j] - inst[i] < .05: j += 1
        if j - i > 1: b = inst[j] if j < len(inst) else fin; q = np.cumsum([0] + [len(m) + 2 for m in w[i:j]]); inst[i:j] = [inst[i] + (b - inst[i]) * float(v) / float(q[-1]) for v in q[:-1]]
        i = j
    return inst
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); t, D, F, mots, voix, faibles = .85, [], [], [], [], []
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
(ICI / "temps_drape2.json").write_text(json.dumps({"t": D, "fin": fin, "mots": mots, "env": env}, ensure_ascii=False))
C = json.loads(subprocess.run(["node", "film_drape2.js", "coupes"], cwd=ICI, capture_output=True, text=True, check=True).stdout); P = {}
for x in C: P.setdefault(x["r"], []).append((x["d"], x["f"]))
print(len(C), "plans,", round(fin / len(C), 2), "s par plan"); F0 = F; z_ = P[20][0][0]; d = lambda r, k=0: P[r][k][0]; f = lambda r, k=0: P[r][k][1]; L = lambda r, k, u: d(r, k) + u * (f(r, k) - d(r, k))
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
def craque(k=7): y = np.zeros(int(.9 * SR)); [y.__setitem__(slice(i, i + os_().size), y[i:i + os_().size] + os_()[: max(0, y.size - i)]) for i in sorted(g.integers(0, int(.72 * SR), k))]; return y + .06 * grince(.9)[: y.size]
def eau(s, bas=250, haut=1500): q = temps(s); return bruit(s, bas, haut) * (.45 + .3 * np.sin(2 * np.pi * .43 * q) + .25 * np.sin(2 * np.pi * .71 * q + 1))
def page(): q = temps(.7); return bruit(.7, 1200, 7000) * np.sin(np.pi * q / .7) ** 2 * (1 + .7 * np.sin(2 * np.pi * 19 * q))
def bois(): q = temps(.5); return (np.sin(2 * np.pi * 105 * q) + .5 * np.sin(2 * np.pi * 231 * q)) * np.exp(-q * 14) + .3 * bruit(.5, 300, 2200) * np.exp(-q * 30)
def ecoule(s): y = np.zeros(int(s * SR)); [y.__setitem__(slice(i, i + 8820), y[i:i + 8820] + goutte(350 + 60 * int(g.integers(0, 14)))[: max(0, y.size - i)] * g.uniform(.3, 1)) for i in sorted(g.integers(0, max(1, y.size - 8820), int(s * 7)))]; return y
def profond(s): q = temps(s); return (np.sin(2 * np.pi * 41 * q) + .6 * np.sin(2 * np.pi * 61.5 * q + np.sin(q))) * np.minimum(1, q * 2) * np.minimum(1, (s - q) * 2)
nuit_ = lambda a, b, v=.10: poser(vent(b - a + .3), a, v)
for a, b in ((0, d(1)), (d(2), d(16)), (d(18), z_)): nuit_(a, b); poser(eau(b - a), a, .028, -.2)
poser(boum, .3, .7); poser(cloche(73), .35, .20); poser(boum, d(0, 1), .4); poser(boum, d(0, 2), .8); poser(profond(f(0, 2) - d(0, 2)), d(0, 2), .10); poser(souffle(1.2), d(0, 2) + .6, .10, -.5)
poser(feu(f(1, 1) - d(1)), d(1), .05, .3); poser(page(), d(1) + .05, .16); poser(page(), d(1, 1) - .15, .22, .3); poser(cloche(98), d(1) + .3, .07); poser(bois(), L(2, 1, .62), .30, .2); poser(bois(), L(2, 1, .92), .5); poser(grince(.8), L(2, 1, .45), .05)
def aile(): q = temps(.13); return bruit(.13, 260, 2400) * np.sin(np.pi * q / .13) ** 1.5
def cri_(): q = temps(.16); fr = 430 + 90 * np.sin(np.pi * q / .16) + g.uniform(-60, 60); ph = np.cumsum(fr) / SR; return (np.sign(np.sin(2 * np.pi * ph)) * .5 + np.sin(4 * np.pi * ph)) * np.sin(np.pi * q / .16) * (1 + .5 * np.sin(2 * np.pi * 47 * q))
for r_, k_, v_ in ((3, 0, 1.0), (2, 0, .35)):
    a_, b_ = d(r_, k_), f(r_, k_); [poser(aile(), q, .10 * v_ * g.uniform(.4, 1), g.uniform(-.8, .8)) for q in g.uniform(a_, b_ + .2, int((b_ - a_) * 30))]; [poser(cri_(), q, .030 * v_, g.uniform(-.8, .8)) for q in g.uniform(a_, b_, int((b_ - a_) * 7))]
poser(cloche(82), d(3, 1), .10); poser(souffle(1.3), d(3, 2), .22, .3); [poser(goutte(420), d(3, 3) + .2 + k * .8, .09, .2) for k in range(3)]; poser(boum, d(4, 1), .6); poser(souffle(1.0), d(4, 1) + .25, .28, .4); poser(cloche(65), d(4, 1), .15)
poser(souffle(.8), d(5) + .3, .14, .4); [poser(poc(90), d(5, k) + .35, .12) for k in (1, 2)]; [poser(coeur, q, .55 + .1 * i) for i, q in enumerate(np.arange(d(6, 1), f(6), .95))]
cr = d(7) + .25; poser(craque(16), cr, .85); poser(craque(14), cr + .55, .75, .3); poser(craque(9), cr + 1.2, .5, -.3); poser(profond(f(7) - d(7)), d(7), .22); poser(boum, cr, .9); poser(boum, d(7, 1), .8); poser(cloche(58), d(7, 1), .25)
poser(feu(f(8, 0) - d(8)), d(8), .06, -.3); [poser(goutte(380 + 40 * (k % 3)), d(8, 1) + k * .47, .06, .3) for k in range(6)]; poser(coeur, d(9) + .1, .8); poser(coeur, d(9) + 1.0, .8); poser(boum, d(9, 1), .8); poser(cloche(73), d(9, 1), .2); poser(montee, d(9, 1) - .6, .25); [poser(souffle(1.1), q, .07, .7 * (-1) ** i) for i, q in enumerate(np.arange(d(9, 1), f(9), .62))]
poser(profond(f(9) - d(9, 1)), d(9, 1), .08); [poser(goutte(300), q, .10, .5 - .3 * (i % 4)) for i, q in enumerate(np.arange(d(9, 3), f(10), .41))]; poser(boum, d(10), .7); poser(profond(f(10) - d(10)), d(10), .12); poser(cloche(49), F[10] + .1, .3)
poser(souffle(1.6), d(11), .2); poser(eau(f(11) - d(11), 200, 900), d(11), .06); poser(goutte(500), L(11, 1, .5), .12)
poser(plouf(), d(12) + .15, .34); poser(plouf(), d(12) + .95, .28, .4); poser(ecoule(f(12) - d(12)), d(12), .14); poser(boum, d(12, 1), .6); [poser(eau(f(13, k) - d(13, k), 180, 1300 - 330 * k), d(13, k), .12 + .05 * k) or poser(plouf(), d(13, k), .20 + .06 * k) or poser(coeur, d(13, k) + .15, .8 + .15 * k) for k in range(3)]; poser(ecoule(f(13) - d(13)), d(13), .13)
[poser(coeur, q, .9) for q in np.arange(d(14), f(14), .72)]; poser(eau(f(14) - d(14), 150, 700), d(14), .11); poser(coeur, d(15) + .1, 1.0); sil = L(15, 1, .10); poser(plouf() * .7, sil, .3); [poser(goutte(260 + 30 * (k % 4)), sil + .3 + k * .17, .11 * .9 ** k, .5 - .3 * (k % 4)) for k in range(11)]; poser(cloche(49), sil + .5, .22)
poser(eau(f(16) - d(16), 300, 1100), d(16), .03); [poser(goutte(2300 + 170 * (k % 5)) * .5, d(16) + .5 + k * .73, .045, .6 - .4 * (k % 4)) for k in range(9)]; poser(vent(f(16) - d(16)), d(16), .05); poser(souffle(1.0), d(16, 2) + .2, .10)
poser(profond(f(17) - d(17)), d(17), .24); poser(bruit(f(17) - d(17), 60, 320), d(17), .28); [poser(goutte(180 + 25 * (k % 6)), d(17) + .2 + k * .31, .13, .6 - .4 * (k % 4)) for k in range(12)]; poser(boum, d(17), .8)
poser(bruit(d(19) - d(18), 80, 260), d(18), .05); poser(boum, d(18, 1), .5); poser(boum, d(18, 2), .7); poser(souffle(1.4), d(18, 2) + .4, .32); poser(cloche(65), d(18, 2), .14); noirq = L(19, 1, .88); poser(coeur, d(19, 1), 1.0); poser(coeur, d(19, 1) + .62, 1.1); poser(boum, noirq, 1.2); poser(cloche(49), noirq, .35); poser(craque(10), d(19) + .5, .35)
poser(feu(fin - z_), z_, .05, .3); poser(page(), z_ - .1, .2); poser(cloche(98), z_ + .2, .08)
def morceau(nom, a, b, v, depart=0.0, entree=.4, sortie=.3):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("conte", 0, d(7) + .2, 1.05, 1, .6, .12); morceau("monte", d(8), d(10), 1.0, 2, .8, .4); morceau("monte", d(11), sil - .02, 1.1, 14, .8, .02); morceau("noyade", sil + .9, d(18), 1.1, 2, 1.2, .8); morceau("conte", d(18), noirq, .95, 30, .6, .02); morceau("conte", z_, fin, .9, 1, .3, 1.0)
q = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, q, "same")) * 9, 0, 1), np.ones(8820) / 8820, "same"); MU *= .72 - .42 * pr; MU[int(noirq * SR):int(z_ * SR)] = 0
ir = salle(2.2); ir /= np.sqrt((ir ** 2).sum()); fant = np.zeros(n)
for i, s in enumerate(h):
    if False: a, b = int(D[i] * SR), int((F0[i] + .1) * SR); fant[a:b] = V[a:b]
rev = [fftconvolve(E[k] * .5 + .10 * V + .75 * fant, np.roll(ir, 900 * k))[:n] * .13 for k in (0, 1)]; dl = int(.012 * SR); MS = np.stack([MU, np.concatenate([np.zeros(dl), MU[:-dl]]) * .5 + MU * .5])
Y = np.tanh(1.12 * (np.stack([V, V]) + E * .85 + np.stack(rev) + MS)); Y[:, -SR // 4:] *= np.linspace(1, 0, SR // 4); Y *= .84 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
