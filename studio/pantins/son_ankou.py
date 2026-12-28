"""Bande-son de « L'Ankou » en stéréo : voix, bruitages fabriqués par calcul, musiques composées. Écrit temps_ankou.json pour l'image.
    python3 studio/pantins/son_ankou.py sorties/histoires/ankou"""
import json, pathlib, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
ICI = pathlib.Path(__file__).resolve().parent; R = ICI.parents[1]; sys.path[:0] = [str(R / "studio")]
import assembler as A
from faster_whisper import WhisperModel
SR = A.SR; g = np.random.default_rng(4); dossier = R / sys.argv[1]
def filtre(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def temps(d): return np.arange(int(d * SR)) / SR
def grince(d=0.85, f=410):
    t = temps(d); u = t / d; fr = f * (1 + 0.35 * np.sin(np.pi * u) + 0.05 * np.sin(2 * np.pi * 23 * t)); ph = np.cumsum(fr) / SR
    x = sum(np.sin(2 * np.pi * ph * k) / k for k in (1, 2, 3, 5, 7)) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (38 + 30 * u) * t)))
    return filtre(x + 0.15 * g.normal(size=t.size), 300, 4200) * np.sin(np.pi * u) ** 0.6
def coup(f=74): t = temps(0.5); return np.sin(2 * np.pi * f * t * (1 + 0.5 * np.exp(-t * 60))) * np.exp(-t * 14) + 0.5 * filtre(g.normal(size=t.size), 200, 1400) * np.exp(-t * 55)
def tic(h=1): t = temps(0.09); return filtre(g.normal(size=t.size), 1500 * h, 5200) * np.exp(-t * 90) + 0.4 * np.sin(2 * np.pi * 900 * h * t) * np.exp(-t * 80)
def pas_neige(): t = temps(0.2); return filtre(g.normal(size=t.size), 900, 5200) * np.sin(np.pi * t / 0.2) ** 2 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 95 * t)))
def cloche(f=294): t = temps(4.5); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((0.5, .5, .7), (1, 1, 1), (1.19, .6, 1.4), (1.5, .4, 1.7), (2, .5, 2.2), (2.74, .3, 3)))
def aboi(): t = temps(0.2); f = 330 + 240 * np.sin(np.pi * t / 0.2); p = np.cumsum(f) / SR; return filtre(np.sign(np.sin(2 * np.pi * p)) + 0.6 * g.normal(size=t.size), 350, 2600) * np.sin(np.pi * t / 0.2) ** 0.7
def feu(d): x = filtre(g.normal(size=int(d * SR)), 80, 500) * 0.25; [x.__setitem__(slice(i, i + 220), x[i:i + 220] + g.uniform(.3, 1.2) * g.normal(size=len(x[i:i + 220])) * np.exp(-np.arange(len(x[i:i + 220])) / 40)) for i in g.integers(0, len(x) - 300, int(d * 9))]; return x
def vent(d, a=0.13): t = temps(d); return filtre(g.normal(size=t.size), 160, 720) * (0.55 + 0.45 * np.sin(2 * np.pi * a * t) * np.sin(2 * np.pi * 0.31 * a * t + 1))
def porte(): return np.concatenate([grince(0.7, 190), grince(0.9, 150)])
def ding(): t = temps(0.9); return np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 7) + .5 * np.sin(2 * np.pi * 1980 * t) * np.exp(-t * 9)
def souffle(d=0.6): t = temps(d); return filtre(g.normal(size=t.size), 350, 2200) * np.sin(np.pi * t / d) ** 2
def salle(d=1.7): t = temps(d); return g.normal(size=t.size) * np.exp(-t * 5 / d)

h = json.loads((R / "histoires/ankou.json").read_text())["scenes"]
PAUSE = {0: .25, 1: .55, 2: 1.7, 3: .45, 4: .5, 5: .55, 6: .35, 7: 1.0, 8: .35, 9: .55, 10: .5, 11: 1.0, 12: 1.3, 13: .9, 14: .6, 15: .9, 16: .8, 17: 2.0, 18: 1.6, 19: 1.0, 20: .9, 21: 1.3, 22: .7, 23: 5.6, 24: .9, 25: .3, 26: .9, 27: .6, 28: 1.3, 29: .45, 30: 1.9}
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); t, debuts, fins, mots, voix, faibles = 2.4, [], [], [], [], []
for i, s in enumerate(h):
    x, inst, accord, ent = A.replique(m, s); debuts.append(t); voix.append(x); fins.append(t + x.size / SR); w = A.decoupe(s["texte"]); k = 0
    if accord < 0.8: faibles.append((i, round(accord, 2), ent))
    while k < len(w):
        j = k + 1
        while j < len(w) and j - k < 3 and len(" ".join(w[k:j + 1])) < 17 and w[j - 1][-1] not in ".!?:,": j += 1
        mots.append({"mots": w[k:j], "instants": [t + v for v in inst[k:j]], "debut": t + inst[k], "fin": t + (inst[j] if j < len(w) else x.size / SR + 0.25)}); k = j
    t += x.size / SR + PAUSE[i]
fin = t + 0.3; n = int(fin * SR); print("à vérifier", faibles); print("durée", round(fin, 1), "s")
V, E, MU = np.zeros(n), np.zeros((2, n)), np.zeros(n)
def poser(x, q, v=1.0, pan=0.0):
    i = int(q * SR); x = np.asarray(x)[: max(0, n - i)]; E[0, i:i + len(x)] += v * x * np.sqrt((1 - pan) / 2) * 1.41; E[1, i:i + len(x)] += v * x * np.sqrt((1 + pan) / 2) * 1.41
for q, x in zip(debuts, voix): i = int(q * SR); x = x[: n - i]; V[i:i + len(x)] += x
D, F = debuts, fins
def charrette(a, b, v, p0=0.0, p1=0.0):
    for q in np.arange(a, b - .5, 1.61): p = p0 + (p1 - p0) * (q - a) / max(.1, b - a); poser(grince(.8, 400), q, v, p); poser(grince(.55, 300), q + .82, v * .75, p)
charrette(.12, 2.3, .22); charrette(D[0], D[2] - .4, .05); poser(vent(D[3]), 0, .09)
poser(A.bande.bruit("boum"), D[2], .8); poser(vent(D[6] - D[3]), D[3], .05)
for q in np.arange(D[3] + .2, D[3] + 2.6, .43): poser(pas_neige(), q, .10, .3)
a5, l5 = D[5], D[6] - D[5]; poser(grince(.4, 620), a5 + .3, .07); poser(grince(.4, 560), a5 + 1.0, .07); poser(ding(), a5 + l5 * .60 + l5 * .4 * .47, .22)
a7, l7 = D[7], D[8] - D[7]
for q in np.arange(D[6], D[8], 1.0): poser(tic(1 if int(q) % 2 else .8), q, .10 if a7 + l7 * .3 < q < a7 + l7 * .62 else .035)
poser(coup(150), a7 + l7 * (.33 + .27 * .46), .30); poser(grince(.8, 400), a7 + l7 * .72, .13, .5); poser(grince(.6, 300), a7 + l7 * .84, .10, .5)
poser(feu(D[8] - D[6]), D[6], .045)
for i, f in ((8, 294), (9, 262), (10, 294), (11, 220)): poser(cloche(f), D[i], .07)
q = D[9] + (D[10] - D[9]) * .44; [poser(coup(90), q + k * .3, .20) for k in range(3)]
# la nuit
poser(vent(D[18] - D[12]), D[12], .11); [poser(tic(1 if k % 2 else .8), D[12] + k * .5, .13) for k in range(int((D[13] - D[12]) * .5 / .5) + 1)]
charrette(D[12] + 1.0, D[13] + .4, .20, .9, .4); poser(aboi(), D[13] + .05, .10, -.4); poser(aboi(), D[13] + .38, .10, -.4)
poser(coup(60), D[13] + (D[14] - D[13]) * .72, .25); charrette(D[14], D[15] - .6, .10, .4, .1); poser(A.bande.bruit("coeur"), D[14] + .1, .7); poser(A.bande.bruit("coeur"), D[14] + 1.6, .7)
poser(A.bande.bruit("jeu"), D[15] + (D[16] - D[15]) * .42, .42); [poser(tic(2), D[15] + k * .085, .05) for k in range(16)]
for k in range(9): poser(tic(.6), D[16] + .25 + k * .13, .13, .4)
poser(souffle(.4), D[16] + (D[17] - D[16]) * .36, .2, .4)
coups = [F[17] + .25, F[17] + .75, F[17] + 1.25]; [poser(coup(66), q, 1.0) for q in coups]
a18, l18 = D[18], D[19] - D[18]; poser(porte(), a18 + l18 * .68, .16, .3); poser(vent(D[19] - a18 - l18 * .7 + 1.5), a18 + l18 * .72, .26); poser(feu(D[25] - D[18]), D[18], .06)
s21 = D[21] + (D[22] - D[21]) * .56; [poser(tic(1 if k % 2 else .8), D[21] + k * .5, .20) for k in range(int((s21 - D[21]) / .5) + 1)]; poser(coup(110), s21, .5); poser(ding(), s21 + .03, .05)
for k in range(3): poser(souffle(.25), D[24] + (D[25] - D[24]) * (.26 + .12 * k), .22)
poser(vent(D[29] - D[25]), D[25], .05); poser(aboi(), D[27] + 2.0, .05, .6); poser(souffle(1.0), D[28] + (D[29] - D[28]) * .8, .28)
charrette(D[29], D[30] - .2, .15, -.4, .2); poser(vent(D[30] - D[29]), D[29], .08); a30 = D[30] + (fin - D[30]) * .42; poser(grince(.4, 520), a30 + (fin - a30) * .72, .10); poser(coup(130), a30 + (fin - a30) * .93, .4); poser(grince(.8, 400), a30 + (fin - a30) * .55, .05, -.7)
# musique : [début, fin, morceau, volume]
def morceau(nom, a, b, v, depart=0.0, entree=.5, sortie=.8):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("lande", .3, D[3] + .2, .8); morceau("village", D[3], D[8] - .3, .75); morceau("lande", D[8] - .2, D[12] - .1, .9, 14); morceau("nuit", D[12] + .4, D[15], 1.0); morceau("nuit", D[16], D[17] + .3, 1.0, 16); morceau("valse", D[19] + .2, D[21] + .2, .55, 0, 1.5, 1.2); morceau("valse", s21 + .5, D[25] + .3, 1.15, 0, 1.2, 1.5); morceau("village", D[25] + .1, D[29] - .15, .6, 18); morceau("lande", D[29], fin, .9, 2)
f = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, f, "same")) * 9, 0, 1), np.ones(8820) / 8820, "same"); MU *= .62 - .40 * pr
ir = salle(); ir /= np.sqrt((ir ** 2).sum()); rev = [fftconvolve(E[k] + .06 * V, np.roll(ir, 900 * k))[:n] * .10 for k in (0, 1)]
deph = int(.011 * SR); MS = np.stack([MU, np.concatenate([np.zeros(deph), MU[:-deph]]) * .5 + MU * .5]); Y = np.stack([V, V]) + E * .9 + np.stack(rev) + MS; Y = np.tanh(1.12 * Y); Y[:, -SR // 3:] *= np.linspace(1, 0, SR // 3); Y *= .92 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
env = [round(float(np.sqrt((V[int(k / 30 * SR): int(k / 30 * SR) + SR // 20] ** 2).mean() + 1e-12) * 7), 2) for k in range(int(fin * 30) + 2)]
(ICI / "temps_ankou.json").write_text(json.dumps({"t": debuts, "fin": fin, "mots": mots, "coups": coups, "env": env}, ensure_ascii=False))
