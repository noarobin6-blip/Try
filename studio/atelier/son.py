"""Son d'un film de l'atelier : bruitages et musique entièrement synthétisés. from son import *"""
import numpy as np, wave, json
SR = 48000; R = np.random.default_rng(5); T = lambda d: np.arange(int(d * SR)) / SR
def filt(y, a, b):  # passe-bande en fréquence
    F = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); return np.fft.irfft(F / (1 + (a / np.maximum(f, 1)) ** 4) / (1 + (f / b) ** 4), len(y))
br = lambda d, a=20, b=16000: filt(R.normal(0, 1, int(d * SR)), a, b); nz = lambda y: y / (np.abs(y).max() + 1e-9); gl = lambda d, f0, f1, p=1.: np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.linspace(0, 1, int(d * SR)) ** p) / SR)
def passe(d=.5, aigu=1.): t = np.linspace(0, 1, int(d * SR)); e = np.sin(np.pi * t ** .8) ** 2; return nz(sum(br(d, 300 * k * aigu, 700 * k * aigu) * np.exp(-((t - c) / .22) ** 2) for k, c in ((1, .2), (2, .45), (3.4, .6), (2, .8))) * e)
def plouf(d=1.3, g=1.): t = T(d); b = br(d, 250, 5200) * np.exp(-t * 4.5) * np.minimum(1, t * 60); b += .9 * np.sin(2 * np.pi * 62 * np.exp(-t * 3) * t) * np.exp(-t * 9) * g; [b.__setitem__(slice(i, i + 2400), b[i:i + 2400] + .22 * gl(.05, 500 + 900 * R.random(), 1400, 1) * np.hanning(2400)) for i in (R.random(14) * (len(t) - 9000) * .7 + 5000).astype(int)]; return nz(b)
def pop(f=520): t = T(.13); return nz(gl(.13, f, f * 2.1, .6) * np.exp(-t * 26) * np.minimum(1, t * 900))
def boum(d=.7, f=70): t = T(d); return nz(np.sin(2 * np.pi * (f * t + 9 * (1 - np.exp(-t * 22)) / 2.2)) * np.exp(-t * 7) + .3 * br(d, 60, 1500) * np.exp(-t * 26))
def clang(f=310, d=.9): t = T(d); return nz(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in ((1, 1, 6), (2.76, .7, 8), (5.4, .5, 12), (8.9, .3, 18))) + .5 * br(d, 1500, 9000) * np.exp(-t * 60))
def clic(): t = T(.03); return nz(br(.03, 1800, 9000) * np.exp(-t * 210))
def grince(d=.8): t = T(d); return nz(np.sign(np.sin(2 * np.pi * np.cumsum(170 + 60 * np.sin(t * 9) + 50 * t) / SR)) * .3 * np.sin(np.pi * t / d) + 0) * .6
def moteur(d): t = T(d); return nz(filt(np.sign(np.sin(2 * np.pi * 46 * t + 3 * np.sin(t * 40))) * (1 + .5 * np.sign(np.sin(2 * np.pi * 12 * t))) + .5 * R.normal(0, 1, len(t)), 40, 900) * np.minimum(1, t * 6) * np.minimum(1, (d - t) * 8))
def eau(d): t = T(d); return nz(br(d, 400, 7000) * (1 + .3 * np.sin(t * 23) * np.sin(t * 7)) * np.minimum(1, t * 8) * np.minimum(1, (d - t) * 5))
def siffle(d=1.2): t = T(d); return nz((gl(d, 900, 2300, .5) + .5 * gl(d, 910, 2330, .5) + .35 * br(d, 2500, 9000)) * np.minimum(1, t * 3) * np.minimum(1, (d - t) * 9))
def tada(): return nz(sum(np.pad(corde(f, 1.6, .25), (int(k * .07 * SR), 0))[:int(1.6 * SR)] for k, f in enumerate((523, 659, 784, 1046))))
def brebis(): t = T(.7); f = 420 + 30 * np.sin(2 * np.pi * 9 * t); return nz(filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 500, 2600) * np.sin(np.pi * t / .7) ** .6 * (1 + .5 * np.sin(2 * np.pi * 9 * t)))
def coin(): t = T(.16); return nz(filt(np.sign(np.sin(2 * np.pi * np.cumsum(330 - 500 * t) / SR)), 600, 3400) * np.sin(np.pi * t / .16))
def corde(f, d=.6, doux=.5):  # corde pincée
    n = int(SR / f); b = filt(R.uniform(-1, 1, n * 8), 60, 2500 + 5000 * (1 - doux))[:n]; N = int(d * SR); y = np.zeros(N + n); y[:n] = b
    for i in range(n, N + n, n): m = min(n, N + n - i); p = y[i - n:i]; y[i:i + m] = (.5 * (p + np.roll(p, 1)) * .992)[:m]
    y = y[:N]; return nz(y * np.minimum(1, (N - np.arange(N)) / 1500))
def lame(f, d=.5): t = T(d); return nz(np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22) + .1 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60))
class Piste:
    def __init__(s, d): s.y = np.zeros((int(d * SR) + SR, 2))
    def met(s, x, t, db=0, p=0.):
        i = int(max(0, t) * SR); n = min(len(x), len(s.y) - i); g = 10 ** (db / 20)
        if n > 0: s.y[i:i + n, 0] += x[:n] * g * min(1, 1 - p); s.y[i:i + n, 1] += x[:n] * g * min(1, 1 + p)
NIV = {0: (.0, .0, .55), 1: (.0, .75, .85), 2: (.6, .9, 1.), 3: (1., 1., 1.)}  # intensité → batterie, basse, mélodie ; à 0 la mélodie passe « sous l'eau »
def theme(d, parties, dossier):  # vraie musique composée (voir theme.py) : elle se retient sur les problèmes et repart sur le temps
    lire = lambda k: (lambda w: np.frombuffer(w.readframes(10 ** 9), np.int16).reshape(-1, 2).astype(float) / 32768)(wave.open(f"{dossier}/{k}.wav")); P = [lire(k) for k in ("batterie", "basse", "melodie")]; g = np.array(json.load(open(dossier + "/grille.json"))["temps"]); n = int((d + 1) * SR)
    pas = np.polyfit(np.arange(len(g)), g, 1)[0]; g0 = g[0]; dispo = len(P[0]) / SR - g0 - .05; N = int(dispo // (16 * pas)) * 16 or int(dispo // (4 * pas)) * 4; lg = int(N * pas * SR); i0 = int(g0 * SR); X = 480  # boucle d'un nombre entier de mesures, raccord fondu
    def boucle(y): z = y[i0:i0 + lg + X].copy(); z[lg:] *= np.linspace(1, 0, len(z) - lg)[:, None]; o = np.zeros((n + lg + 2 * X, 2)); [o.__setitem__(slice(k, k + len(z)), o[k:k + len(z)] + (z if k == 0 else np.concatenate([z[:X] * np.linspace(0, 1, X)[:, None], z[X:]]))) for k in range(0, n, lg)]; return o[:n]
    P = [boucle(y) for y in P]; g = np.arange(0, d + 2, pas); doux = np.stack([filt(P[2][:, c], 30, 620) for c in (0, 1)], 1) * 1.5; G = np.zeros((4, n)); avant = 9
    for i, (t, v) in enumerate(sorted(parties)):
        if v > avant: u = g[g >= t - .06]; t = u[0] if len(u) and u[0] - t < .5 else t  # reprise calée sur un temps
        k = max(0, int(t * SR)); a, b, c = NIV[v]; G[:, k:] = np.array([a, b, 0 if v == 0 else c, c if v == 0 else 0])[:, None]; avant = v
    f = np.hanning(1201); f /= f.sum(); G = [np.convolve(np.pad(x, 600, "edge"), f, "valid")[:, None] for x in G]; y = P[0] * G[0] + P[1] * G[1] + P[2] * G[2] + doux * G[3]; q = int(1.1 * SR); e = np.ones(n); fin = int(d * SR); e[fin - q:fin] = np.linspace(1, 0, q) ** .7; e[fin:] = 0
    return y * e[:, None] * 1.15  # environ 16 dB sous la voix
def musique(d, parties, bpm=118):  # THEME=<dossier> : musique composée ; sinon, ancienne boucle de synthèse
    import os
    if os.environ.get("THEME"): return theme(d, parties, os.environ["THEME"])
    return boucle_synthe(d, parties, bpm)
def boucle_synthe(d, parties, bpm=118):  # parties : [(t, intensité 0-3)] ; pizzicato, lames, basse, claps
    P = Piste(d); b = 60 / bpm; acc = [(261.6, 329.6, 392), (220, 261.6, 329.6), (174.6, 220, 261.6), (196, 246.9, 293.7)]; mel_ = [0, None, 2, 1, None, 2, 0, None, 1, None, 2, None, 1, 0, None, 2]; C = {}; N = lambda g, f, *a: C.setdefault((g, round(f), a), g(f, *a)); k = 0
    while k * b / 2 < d - .3:
        t = k * b / 2; I = [i for q, i in parties if q <= t + .01][-1]; A = acc[(k // 8) % 4]; m = k % 8
        if I >= 1:
            if m in (0, 3, 4, 6): P.met(N(corde, A[0] / 2, .45, .8), t, -9)
            if m % 2: [P.met(N(corde, f, .3, .5), t + .004 * j, -17, (j - 1) * .4) for j, f in enumerate(A)]
        if I >= 2:
            n = mel_[(k + (k // 16) * 3) % 16]
            if n is not None: P.met(N(lame, A[n] * (4 if (k // 8) % 2 and m > 4 else 2), .5), t, -14, .35 * math_sin(k))
            P.met(br(.05, 5000, 14000) * np.exp(-T(.05) * 90) * .3, t, -21 if m % 2 else -25, .3)
        if I >= 3:
            if m in (2, 6): P.met(nz(br(.14, 900, 5000) * np.exp(-T(.14) * 34)), t, -19)
            if m in (0, 4): P.met(boum(.25, 58), t, -11)
        if I == 0 and m == 0: P.met(N(corde, A[0] / 2, .9, .9), t, -12)
        k += 1
    return P.y
math_sin = lambda k: float(np.sin(k * 1.7))
