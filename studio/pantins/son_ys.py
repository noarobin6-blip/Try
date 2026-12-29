"""Bande-son de « La ville d'Ys ». python3 studio/pantins/son_ys.py sorties/histoires/ys"""
import json, pathlib, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve
ICI = pathlib.Path(__file__).resolve().parent; R = ICI.parents[1]; sys.path[:0] = [str(R / "studio"), str(ICI)]
import assembler as A
from bruits import *
from faster_whisper import WhisperModel
A.VITESSE.update(conteur=1.02); A.SERRE = "silenceremove=stop_periods=-1:stop_duration=0.55:stop_silence=0.50:stop_threshold=-40dB,"; dossier = R / sys.argv[1]
h = json.loads((R / "histoires/ys.json").read_text())["scenes"]
PAUSE = {0: .35, 1: .30, 2: .40, 3: .40, 4: .75, 5: .55, 6: .45, 7: .70, 8: 4.3, 9: .30, 10: .30, 11: .55, 12: .65, 13: 1.5, 14: 1.7, 15: 1.8, 16: .55, 17: 1.1, 18: .95, 19: 1.1}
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
(ICI / "temps_ys.json").write_text(json.dumps({"t": D, "fin": fin, "mots": mots, "env": env}, ensure_ascii=False))
C = json.loads(subprocess.run(["node", "film_ys.js", "coupes"], cwd=ICI, capture_output=True, text=True, check=True).stdout); P = {}
for x in C: P.setdefault(x["r"], []).append((x["d"], x["f"]))
print(len(C), "plans,", round(fin / len(C), 2), "s par plan"); F0 = F; z_ = P[19][0][0]; d = lambda r, k=0: P[r][k][0]; f = lambda r, k=-1: P[r][k][1]; L = lambda r, k, u: d(r, k) + u * (f(r, k) - d(r, k))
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

def rugit(s, a=40, b=900): q = temps(s); return (bruit(s, a, b) * 1.2 + .5 * bruit(s, 900, 5200)) * (.7 + .3 * np.sin(2 * np.pi * 1.1 * q)) * np.minimum(1, q * 4) * np.minimum(1, (s - q) * 5)
def tonnerre(): q = temps(2.6); return (bruit(2.6, 30, 240) * 1.6 * np.exp(-q * 1.5) * (1 + .6 * np.sin(2 * np.pi * 5 * q)) + bruit(2.6, 700, 6000) * np.exp(-q * 16))
def sabots(a, b, v=.5):  # galop à quatre temps
    for x in np.arange(a, b, 1 / 1.75):
        for k, u in enumerate((0, .10, .20, .33)):
            if x + u < b: poser(poc(120 - 14 * (k % 2)), x + u, v * (1 if k != 3 else 1.3), .15 * (-1) ** k); poser(plouf() * .5, x + u, v * .10)
def valse(a, b): [poser(toc(), q, .05 if i % 3 else .12) for i, q in enumerate(np.arange(a, b, 60 / 108))]
poser(eau(fin, 120, 700), 0, .02); T0, T1 = d(0), f(0, 2)
poser(rugit(T1 - T0), T0 - .2, .11); poser(tonnerre(), d(0) + .35, .5); sabots(T0, f(0, 1), .45); poser(boum, d(0, 1), .6); poser(montee, d(0, 2) - .3, .25); poser(tonnerre(), d(0, 2) + .9, .5, -.4); poser(boum, d(0, 2) + .1, .9)
poser(page(), d(1) - .1, .22); poser(page(), d(1) + .25, .14, .3); poser(cloche(98), d(1) + .2, .10); poser(vent(f(2, 1) - d(1, 1)), d(1, 1), .10); poser(eau(f(2, 0) - d(1, 1), 150, 1400), d(1, 1), .10); poser(boum, d(2, 1), .7); poser(grince(1.0), d(2, 1) + .4, .05); poser(feu(f(2, 1) - d(2, 1)), d(2, 1), .06); [poser(fer(2100 + 230 * (k % 3)), d(2, 2) + .2 + k * .28, .025) for k in range(5)]
valse(d(3), f(3, 1)); poser(feu(f(3) - d(3)), d(3), .03); poser(balaye(), d(3, 1), .12); poser(balaye(), d(3, 2), .14)
[poser(coeur, x, .6 + .10 * k) for k, x in enumerate(np.arange(d(4), L(4, 0, .84), .52))]; poser(craque(12), L(4, 0, .30), .35); poser(craque(16), L(4, 0, .62), .6); poser(boum, L(4, 0, .86), 1.1); poser(craque(6), L(4, 0, .86), 1.0); poser(toc(), d(4, 1) + .2, .4); poser(bois(), d(4, 1) + .5, .25); poser(souffle(1.0), d(4, 1) + .3, .10)
poser(bois(), d(5), .8); poser(grince(1.0), d(5) + .05, .08); poser(boum, d(5) + .25, .8); [poser(toc(), d(5) + .7 + .5 * k, .3) for k in range(2)]; poser(balaye(), d(5, 1), .12); poser(profond(f(6, 0) - d(5, 2)), d(5, 2), .14); poser(boum, d(5, 2), .7); poser(cloche(65), L(5, 2, .62), .25); poser(coeur, d(6), .8); poser(fer(1650), d(6, 1), .10); poser(cloche(98), d(6, 1), .10); poser(boum, d(6, 1), .5)
poser(vent(f(7) - d(7)), d(7), .05); [poser(souffle(1.4), x, .06, -.5) for x in np.arange(d(7), f(7), 1.9)]; [poser(toc(), d(7) + .4 + .55 * k, .10, .5 - .2 * k) for k in range(3)]; poser(fer(2300), L(7, 1, .45), .07); [poser(coeur, x, .7) for x in np.arange(d(7, 1), f(7), .85)]
poser(fer(240), d(8) + .1, .20); poser(bois(), d(8) + .35, .9); poser(boum, d(8) + .35, .8); br = d(8, 1); poser(montee, br - .7, .3); poser(boum, br, 1.3); poser(tonnerre(), br, .9); poser(rugit(f(8) - br + .6, 30, 1400), br, .42); poser(craque(16), br + .2, .5); poser(craque(16), br + 1.0, .5, .4); poser(boum, d(8, 2), 1.1); poser(tonnerre(), d(8, 2) + .3, .5, .5); [poser(cloche(82), d(8, 2) + .4 + k * .8, .16, -.3) for k in range(3)]; poser(plouf(), d(8, 2) + .2, .3)
a, b = d(9), f(13, 0); sabots(d(9), f(10), .55); poser(rugit(f(11) - d(9)), d(9), .13); poser(cri(.9), d(9) + .02, .035, .3); poser(balaye(), d(9, 1), .3); poser(boum, d(9, 1) + .3, .5); poser(boum, d(10), .6); poser(tonnerre(), d(10) + .7, .5, .4); poser(boum, d(10, 1), .8); poser(tonnerre(), d(11) - .5, .7); poser(boum, d(11) - .1, .8); poser(cloche(49), d(11), .16); sabots(d(11, 1), f(12, 0), .5); poser(rugit(f(12, 0) - d(12) + .1), d(12), .12)
poser(balaye(), L(12, 0, .40), .5); poser(boum, L(12, 0, .42), .7); poser(profond(f(12) - d(12, 1)), d(12, 1), .16); poser(coeur, d(12, 1) + .1, 1.0); [poser(coeur, x, .8) for x in np.arange(d(12, 2) + .2, f(12), 1.0)]; poser(vent(f(13, 0) - d(12, 1)), d(12, 1), .10); poser(eau(f(13, 1) - d(13, 1), 300, 1100), d(13, 1), .05); poser(cloche(110), d(13, 1), .08)
la = L(14, 0, .40); poser(coeur, d(14) + .2, 1.0); poser(coeur, d(14) + 1.1, 1.1); poser(balaye(), la, .25); poser(plouf(), d(15) - .12, .7); poser(boum, d(15), .9); poser(profond(f(15, 0) - d(15)), d(15), .20); poser(bruit(f(15, 0) - d(15), 60, 340), d(15), .24); poser(ecoule(f(15, 0) - d(15)), d(15), .12); poser(rugit(.9), d(15, 1) - .9, .2); poser(cloche(49), d(15, 1) + .1, .16)
poser(eau(f(16) - d(16), 200, 800), d(16), .06); [poser(goutte(1700 + 170 * (k % 5)) * .5, d(16) + .5 + k * .8, .04, .6 - .4 * (k % 4)) for k in range(6)]; poser(souffle(1.2), d(16, 1) + .3, .10)
poser(eau(f(17, 0) - d(17), 200, 900), d(17), .06); [poser(cloche(110), d(17) + .9 + k * 1.5, .16, -.3 + .3 * k) for k in range(2)]; poser(bruit(f(17) - d(17, 1), 60, 320), d(17, 1), .20); [poser(cloche(65), d(17, 1) + .05 + k * 1.1, .42, .3) for k in range(2)]
poser(vent(f(18) - d(18)), d(18), .07); pa = d(18, 1); poser(boum, pa, .8); poser(profond(f(18, 1) - pa), pa, .16); poser(eau(f(18, 1) - pa, 120, 900), pa, .14); re = d(18, 2); poser(rugit(f(18) - re, 30, 700), re, .26); poser(ecoule(f(18) - re), re, .16); poser(montee, re, .3); [poser(cloche(82), re + .5 + k * .75, .28, .3 * (-1) ** k) for k in range(3)]; noirq = L(18, 2, .93); poser(boum, noirq, 1.1)
z_ = P[19][0][0]; poser(feu(fin - z_), z_, .05, .3); poser(page(), z_ - .1, .2); poser(cloche(98), z_ + .2, .08)
def morceau(nom, a, b, v, depart=0.0, entree=.4, sortie=.3):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("deluge", 0, f(0), 1.15, 20, .05, .12); morceau("ville", d(1), d(3), 1.0, 2, .5, .4); morceau("bal", d(3), L(4, 0, .855), 1.05, 2, .4, .02); morceau("bal", d(4, 1) + .3, d(7), .9, 18, .8, .5); morceau("ville", d(7), d(8, 1) - .05, .85, 20, .5, .03); morceau("deluge", d(8, 1), d(12, 1), 1.35, 10, .03, .10); morceau("baie", d(12, 1) + .4, d(15) - .05, 1.15, 2, .8, .03); morceau("baie", d(15) + .5, d(18, 1), 1.05, 16, 1.0, .8); morceau("ville", d(18, 1), noirq, 1.15, 30, .3, .02); morceau("ville", z_, fin, .9, 1, .3, 1.0)
q = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, q, "same")) * 9, 0, 1), np.ones(8820) / 8820, "same"); MU *= .72 - .42 * pr; MU[int(noirq * SR):int(z_ * SR)] = 0
ir = salle(2.2); ir /= np.sqrt((ir ** 2).sum()); fant = np.zeros(n)
for i, s in enumerate(h):
    if i == 11: a, b = int(D[i] * SR), int((F0[i] + .1) * SR); fant[a:b] = V[a:b]
rev = [fftconvolve(E[k] * .5 + .10 * V + .5 * fant, np.roll(ir, 900 * k))[:n] * .13 for k in (0, 1)]; dl = int(.012 * SR); MS = np.stack([MU, np.concatenate([np.zeros(dl), MU[:-dl]]) * .5 + MU * .5])
Y = np.tanh(1.12 * (np.stack([V, V]) + E * .85 + np.stack(rev) + MS)); Y[:, -SR // 4:] *= np.linspace(1, 0, SR // 4); Y *= .84 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
