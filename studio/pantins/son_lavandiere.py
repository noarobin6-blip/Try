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
m_ = lambda r: r + (r >= 1)
PAUSE = {m_(k): v for k, v in {0: .22, 1: .18, 2: .22, 3: .12, 4: .16, 5: .16, 6: .28, 7: .95, 8: .20, 9: .32, 10: .20, 11: .22, 12: .20, 13: .22, 14: .20, 15: .32, 16: .70, 17: .22, 18: .22, 19: .14, 20: .30, 21: .45, 22: .30, 23: .55, 24: .18, 25: .55, 26: 1.0, 27: .40, 28: 1.7}.items()} | {1: .22, 30: 1.0}
def etaler(inst, w, fin):
    i = 0
    while i < len(inst):
        j = i + 1
        while j < len(inst) and inst[j] - inst[i] < .05: j += 1
        if j - i > 1: b = inst[j] if j < len(inst) else fin; q = np.cumsum([0] + [len(m) + 2 for m in w[i:j]]); inst[i:j] = [inst[i] + (b - inst[i]) * float(v) / float(q[-1]) for v in q[:-1]]
        i = j
    return inst
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); t, D, F, mots, voix, faibles = .28, [], [], [], [], []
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
(ICI / "temps_lavandiere.json").write_text(json.dumps({"t": D, "fin": fin, "mots": mots, "env": env}, ensure_ascii=False))
C = json.loads(subprocess.run(["node", "film_lavandiere.js", "coupes"], cwd=ICI, capture_output=True, text=True, check=True).stdout); P = {}
for x in C: P.setdefault(x["r"], []).append((x["d"], x["f"]))
print(len(C), "plans,", round(fin / len(C), 2), "s par plan"); N = P; P = {r: N[m_(r)] for r in range(29)}; F0 = F; F = [F0[m_(r)] for r in range(29)]; e_, z_ = N[1][0][0], N[30][0][0]; d = lambda r, k=0: P[r][k][0]; f = lambda r, k=0: P[r][k][1]; L = lambda r, k, u: d(r, k) + u * (f(r, k) - d(r, k))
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
def rire(): return np.concatenate([np.concatenate([bruit(.09, 500, 2600) * np.hanning(int(.09 * SR)) + .5 * np.sin(2 * np.pi * (330 - 14 * k) * temps(.09)) * np.hanning(int(.09 * SR)), np.zeros(int(.075 * SR))]) for k in range(7)])
def essore(s): q = temps(s); return grince(s)[: q.size] * .8 + bruit(s, 600, 3800) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 3 * q))) * .5
for r in (0, 3, 4, 5, 7, 16, 17, 18, 19, 20, 21, 24, 26): poser(feu(P[r][-1][1] - P[r][0][0]), P[r][0][0], .045, .3)
[poser(toc(), L(0, 0, u), 1.15, .15) or poser(boum, L(0, 0, u), .5) for u in (.06, .36, .66)]; poser(boum, d(0, 1), .5); poser(cloche(147), d(0, 1), .06); poser(essore(f(0, 2) - d(0, 2)), d(0, 2), .30); poser(plouf(), d(0, 2) + .3, .35)
[poser(clap(), q, .2) for q in np.arange(d(1), f(1, 0) - .1, .33)]; poser(cloche(123), d(1, 1), .07); poser(boum, d(1, 1), .4); [poser(goutte(), q, .05, .4) for q in np.arange(d(1), f(2), .47)]; poser(vent(f(2) - d(2)), d(2), .16, .5); poser(coeur, d(2) + .1, .6)
poser(boum, d(3), .4); poser(souffle(.35), d(3, 1), .16); poser(ressort(200), d(4), .08); poser(boum, d(5, 1), .4); [poser(poc(420 + 90 * k), d(5, 1) + .15 + k * .2, .12) for k in range(5)]; [poser(souffle(.35), d(6, k), .16, .4 - .3 * k) for k in range(3)]; poser(fer(), L(6, 0, .4), .22, -.2); poser(poc(170), L(6, 1, .5), .35, .3); poser(ressort(200), d(6, 1), .10); poser(plouf(), L(6, 2, .25), .5, .4)
poser(boum, d(7), .8); poser(coeur, d(7) + .1, .8); [poser(toc(), L(7, 1, u), 1.1, .15) or poser(boum, L(7, 1, u), .4) for u in (.38, .58, .78)]; poser(grince(.7), d(8), .06, -.4); poser(coeur, d(8, 1), .8); poser(ressort(700), d(9), .14); poser(ressort(820), d(9) + .3, .10)
for r, v in ((10, .22), (12, .34), (14, .5)): poser(vent(f(r) - d(r) + .3), d(r), v); poser(boum, d(r), .4 + v)
poser(bruit(f(14) - d(14), 35, 120), d(14), .7); poser(fer(), d(11), .20); poser(balaye(), d(13), .25); poser(ressort(300), d(13), .10); poser(plouf(), d(15), .3); [poser(goutte(500 + 80 * k), d(15) + .15 * k, .08) for k in range(5)]
poser(ding(1175, 1568), d(16), .10); poser(cloche(110), d(16, 1), .05); q0 = L(16, 1, .62); [poser(poc(700), q0 + k * .07, .16) for k in range(2)]; poser(ressort(420), d(17), .22, -.3); poser(souffle(.4), d(17), .2); poser(boum, d(18), .6)
[poser(ressort(340 + 30 * (k % 3)), d(19) + k * .385, .16, -.4 + .2 * k) for k in range(int((f(19) - d(19)) / .385))]; [poser(poc(360), q, .16, .4) for q in np.arange(d(19, 1), f(19, 1), .28)]
poser(grince(.8), d(20), .24, .4); poser(vent(f(20) - d(20) + .2), d(20), .40, .4); poser(boum, d(20), .8); [poser(poc(130 + 20 * (k % 3)), d(20, 1) + k * .13, .16, .5 - .1 * k) for k in range(10)]; [poser(coeur, d(20, 2) + k * .45, 1.0) for k in range(2)]; poser(montee, d(20, 1), .3)
poser(souffle(.9), d(21), .35); poser(boum, d(21, 1), 1.0); poser(clap(), L(21, 1, .15), .5); poser(ressort(520), L(21, 1, .15), .2); poser(poc(240), d(22), .3); poser(ressort(180), F[22] + .02, .12)
cl = L(23, 0, .30); poser(coup(60), cl, 1.0); poser(boum, cl, 1.0); poser(toc(), cl, .9, .3); poser(cri(1.0), d(23, 1), .11); poser(cri(.8), d(23, 1) + .05, .07, .6); poser(vent(1.4), d(23, 1), .5)
poser(ding(), d(25) - .02, .20); poser(coup(140), L(25, 0, .6), .25); poser(coeur, d(26) + .2, .7); poser(rire(), d(26, 1) + .1, .34, .3); poser(rire(), F[26] + .15, .26, .3); poser(vent(1.6), d(26, 1), .14); poser(coeur, d(27) + .1, .9); poser(coeur, d(28, 1), 1.0)
poser(ding(), d(28) - .06, .22); poser(coup(130), d(28, 1) + .1, .4, .4); poser(grince(1.0), d(28, 2), .26, .4); poser(vent(1.4), d(28, 2), .4, .4); noirq = L(28, 2, .93); poser(boum, noirq, 1.2)
poser(cloche(196), e_, .12); poser(cloche(294), e_ + .06, .06); poser(souffle(.7), e_ - .1, .22); poser(ding(784, 1175), e_ + .25, .08); poser(cloche(147), z_, .12); [poser(ding(660 + 55 * (k % 6), 990), z_ + .15 + k * .09, .035, .6 - .06 * k) for k in range(18)]
def morceau(nom, a, b, v, depart=0.0, entree=.4, sortie=.3):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("porte", 0, d(1), 1.0, 8, .05, .06); morceau("lavoir", z_, fin, .8, 1, .1, .8); morceau("lavoir", d(1), d(3), .95, 1, .05, .06); morceau("panique", d(3), d(7) - .02, .95, 2, .03, .03); morceau("porte", d(8), d(16), .95, 1, .2, .04); morceau("panique", d(17), d(23) + .05, 1.05, 12, .02, .03); morceau("matin", d(24), L(25, 0, .6), .8, 1, .05, .03); morceau("porte", d(26, 1), d(27) + .3, .85, 5, .2, .2)
q = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, q, "same")) * 9, 0, 1), np.ones(8820) / 8820, "same"); MU *= .60 - .37 * pr; MU[int(noirq * SR):int(z_ * SR)] = 0
ir = salle(1.3); ir /= np.sqrt((ir ** 2).sum()); fant = np.zeros(n)
for i, s in enumerate(h):
    if s["voix"] == "laveuse": a, b = int(D[i] * SR), int((F0[i] + .1) * SR); fant[a:b] = V[a:b]
rev = [fftconvolve(E[k] * .5 + .03 * V + .40 * fant, np.roll(ir, 900 * k))[:n] * .13 for k in (0, 1)]; dl = int(.012 * SR); MS = np.stack([MU, np.concatenate([np.zeros(dl), MU[:-dl]]) * .5 + MU * .5])
Y = np.tanh(1.12 * (np.stack([V, V]) + E * .85 + np.stack(rev) + MS)); Y[:, -SR // 4:] *= np.linspace(1, 0, SR // 4); Y *= .84 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
