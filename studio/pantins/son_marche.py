"""Bande-son de « La douzième marche ». python3 studio/pantins/son_ys.py sorties/histoires/ys"""
import json, pathlib, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve
ICI = pathlib.Path(__file__).resolve().parent; R = ICI.parents[1]; sys.path[:0] = [str(R / "studio"), str(ICI)]
import assembler as A
from bruits import *
from faster_whisper import WhisperModel
A.VITESSE.update(conteur=1.02); A.SERRE = "silenceremove=stop_periods=-1:stop_duration=0.55:stop_silence=0.50:stop_threshold=-40dB,"; dossier = R / sys.argv[1]
h = json.loads((R / "histoires/marche.json").read_text())["scenes"]
PAUSE = {0: .30, 1: .25, 2: .20, 3: .22, 4: .20, 5: .25, 6: .45, 7: .35, 8: .70, 9: .75, 10: .55, 11: .45, 12: .80, 13: .25, 14: .20, 15: .35, 16: .55, 17: .25, 18: .45, 19: .55, 20: .55, 21: .35, 22: .35, 23: 2.0}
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
(ICI / "temps_marche.json").write_text(json.dumps({"t": D, "fin": fin, "mots": mots, "env": env}, ensure_ascii=False))
C = json.loads(subprocess.run([sys.argv[2], "film_marche.py", "liste"], cwd=R / "studio/forge", capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]); P = {}
for x in C: P.setdefault(x[3], []).append((x[1], x[2]))
print(len(C), "plans,", round(fin / len(C), 2), "s par plan"); F0 = F; d = lambda r, k=0: P[r][k][0]; f = lambda r, k=-1: P[r][k][1]; L = lambda r, k, u: d(r, k) + u * (f(r, k) - d(r, k))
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


def pas_(v=.5): poser(bois(), v[0], .30 * v[1], v[2] if len(v) > 2 else 0); poser(plouf() * .6, v[0] + .04, .20 * v[1]); poser(grince(.5), v[0] + .10, .035 * v[1])
def tic(a, b, v=.03): [poser(toc() * np.exp(-temps(.35) * 30), x, v * (1 if i % 2 else .7), .5) for i, x in enumerate(np.arange(a, b, .5))]
def porte_g(s=1.4): q = temps(s); fr = 120 + 90 * q + 30 * np.sin(2 * np.pi * 2.1 * q); ph = np.cumsum(fr) / SR; return (np.sign(np.sin(2 * np.pi * ph)) * .25 + .15 * bruit(s, 400, 2500)) * (.5 + .5 * np.sin(2 * np.pi * 19 * q)) * np.sin(np.pi * q / s)
def miaou(): q = temps(.5); fr = 620 + 260 * np.sin(np.pi * q / .5) - 200 * q; ph = np.cumsum(fr) / SR; return (np.sin(2 * np.pi * ph) + .5 * np.sin(4 * np.pi * ph) + .3 * np.sin(6 * np.pi * ph)) * np.sin(np.pi * q / .5) ** .7
def clochette(m, s=1.4): q = temps(s); fr = 440 * 2 ** ((m - 69) / 12); return (np.sin(2 * np.pi * fr * q) + .35 * np.sin(2 * np.pi * fr * 3 * q) * np.exp(-q * 6)) * np.exp(-q * 4)
def respire(s=1.1): q = temps(s); return bruit(s, 250, 1500) * np.sin(np.pi * q / s) ** 2
poser(vent(d(19)), 0, .035); tic(d(1), d(9), .028)
pas_((L(0, 0, .16), 1.7, -.2)); poser(boum, L(0, 0, .16), .5); pas_((L(0, 0, .62), 1.9, .2)); poser(boum, L(0, 0, .62), .6); poser(balaye(), d(0, 1), .10); [poser(goutte(1100), d(1) + .4 + k * .9, .05, .4) for k in range(3)]; [poser(fer(1900) * np.exp(-temps(1.0) * 30) + bruit(1.0, 2500, 7000) * np.exp(-temps(1.0) * 18), L(1, 1, .12) + k * .22, .05) for k in range(2)]
poser(vent(f(2) - d(2)), d(2), .10); poser(cloche(86), d(2) + .1, .06); poser(porte_g(1.2), d(3) + .1, .10); poser(balaye(), d(3, 1), .10); [poser(goutte(900), d(3, 1) + .3 + k * .62, .14) for k in range(3)]; poser(goutte(700), L(4, 0, .55), .16); poser(balaye(), d(4, 1), .10); poser(ressort(230), L(4, 1, .16), .10); poser(poc(90), L(4, 1, .57), .3)
[poser(porte_g(.35), d(5) + .1 + k * .42, .10) for k in range(3)]; poser(bois(), L(5, 0, .75), .55); poser(poc(110), L(5, 1, .28), .22); poser(miaou(), L(5, 1, .50), .035); pas_((d(6) + .05, 1.7, 0)); poser(boum, d(6) + .05, .6); poser(miaou(), L(6, 0, .46), .06, .3); [poser(poc(170), L(6, 0, .50) + k * .07, .22, -.2 - .15 * k) for k in range(5)]
pas_((L(7, 0, .28), 1.5, -.2)); pas_((L(7, 0, .58), 1.8, .2)); [poser(coeur, x, .55 + .04 * i) for i, x in enumerate(np.arange(d(7), d(9), .86))]; [poser(respire(), x, .20) for x in np.arange(d(7, 1), f(8), 1.35)]; poser(eau(f(8) - d(7), 200, 900), d(7), .03); poser(porte_g(1.0), L(8, 0, .5), .08)
poser(fer(700) * np.exp(-temps(1.0) * 6), L(9, 0, .22), .12); poser(porte_g(.9), L(9, 0, .30), .16); poser(toc(), L(9, 0, .64), .5); poser(coeur, L(9, 0, .74), 1.0); sil = L(9, 0, .80)
poser(porte_g(2.0), d(10) - .15, .22); poser(boum, d(10) + .1, .5); [poser(bois(), d(10, k) + .22, .8, .2) or poser(plouf(), d(10, k) + .25, .45) or poser(fer(420), d(10, k) + .22, .07) or poser(boum, d(10, k) + .22, .6) for k in (1, 2)]; poser(porte_g(1.6), d(11) - .4, .16); poser(boum, d(11) + .1, 1.1); poser(cloche(49), d(11) + .1, .20); poser(profond(f(11) - d(11)), d(11), .14)
[poser(goutte(800 + 60 * k), d(12, 1) + .4 + k * 1.1, .07) for k in range(4)]; poser(goutte(600), L(15, 0, .22), .20); poser(eau(f(15) - d(15), 300, 1200), d(15), .03); poser(goutte(1300), L(17, 0, .92), .10); poser(souffle(.8), d(18) + .1, .05)
poser(balaye(), d(19) - .08, .20); g0 = L(19, 0, .46); poser(ressort(180), g0 - .28, .10); poser(plouf(), g0, .50); poser(bruit(.4, 80, 700) * np.exp(-temps(.4) * 12), g0, .8); poser(boum, g0, .5); [poser(goutte(300 + 40 * k), g0 + .25 + k * .09, .10, .5 - .2 * k) for k in range(6)]
for x in np.arange(d(20) + .1, L(20, 1, .85), .165): q = temps(.13); poser((np.sin(2 * np.pi * (330 + 50 * np.sin((x - d(20)) * 5)) * q) + .6 * np.sin(2 * np.pi * 660 * q) + .4 * bruit(.13, 500, 2500)) * np.sin(np.pi * q / .13), x, .030)
[poser(clochette(m), d(20, 1) + .15 + k * .13, .05, .6 * (-1) ** k) for k, m in enumerate((74, 78, 81, 86, 85, 90, 93, 98, 97, 93, 98, 102, 105, 110))]; poser(eau(1.6, 500, 3500) * np.linspace(1, 0, int(1.6 * SR)), d(20, 1), .10)
[poser(bruit(.12, 2800, 5200) * np.sin(np.pi * temps(.12) / .12) * np.sin(2 * np.pi * 34 * temps(.12)), d(21) + .3 + k * .37 + .1 * (k % 3), .035, .7 * (-1) ** k) for k in range(18)]; poser(poc(120), d(22) + .1, .12); poser(clochette(86), d(23) + .2, .05); poser(clochette(93), d(23, 1) + .2, .05)
def morceau(nom, a, b, v, depart=0.0, entree=.4, sortie=.3):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("escalier", 0, d(7) - .02, 1.15, 1, .05, .25); morceau("porte", d(7), sil, 1.25, 1, .8, .03); morceau("porte", d(10), d(11) + .1, 1.1, 22, .3, .1); morceau("mamie", d(12), d(19), 1.05, 1, 1.2, .3); morceau("mamie", d(19) + .02, g0 - .02, .8, 24, .1, .02); morceau("mamie", d(20), fin, 1.25, 28, .25, 1.0)
q = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, q, "same")) * 9, 0, 1), np.ones(8820) / 8820, "same"); MU *= .72 - .42 * pr; MU[int(noirq * SR):int(z_ * SR)] = 0
ir = salle(2.2); ir /= np.sqrt((ir ** 2).sum()); fant = np.zeros(n)
for i, s in enumerate(h):
    if False: a, b = int(D[i] * SR), int((F0[i] + .1) * SR); fant[a:b] = V[a:b]
rev = [fftconvolve(E[k] * .5 + .10 * V + .5 * fant, np.roll(ir, 900 * k))[:n] * .13 for k in (0, 1)]; dl = int(.012 * SR); MS = np.stack([MU, np.concatenate([np.zeros(dl), MU[:-dl]]) * .5 + MU * .5])
Y = np.tanh(1.12 * (np.stack([V, V]) + E * .85 + np.stack(rev) + MS)); Y[:, -SR // 4:] *= np.linspace(1, 0, SR // 4); Y *= .84 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
