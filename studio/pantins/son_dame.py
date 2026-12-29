"""Bande-son de « La Dame blanche » : pluie, moteur, essuie-glaces, silences. python3 studio/pantins/son_dame.py sorties/histoires/dame"""
import json, pathlib, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve
ICI = pathlib.Path(__file__).resolve().parent; R = ICI.parents[1]; sys.path[:0] = [str(R / "studio"), str(ICI)]
import assembler as A
from bruits import *
from faster_whisper import WhisperModel
A.VITESSE.update(conteur=1.21, papa=1.12, dame=.97); A.SERRE = "silenceremove=stop_periods=-1:stop_duration=0.30:stop_silence=0.24:stop_threshold=-40dB,"; dossier = R / sys.argv[1]
h = json.loads((R / "histoires/dame.json").read_text())["scenes"]
m_ = lambda r: r + (r >= 2) + 3 * (r >= 19) # anciennes répliques -> nouvelles
PAUSE = {m_(k): v for k, v in {0: .30, 1: .45, 2: .20, 3: .15, 4: .50, 5: .35, 6: .25, 7: .50, 8: .45, 9: .60, 10: .55, 11: .45, 12: .45, 13: .12, 14: .50, 15: 2.1, 16: .80, 17: .40, 18: .70, 19: .65, 20: .85, 21: .35, 22: 1.1}.items()} | {2: .30, 20: .25, 21: .55, 22: .70, 27: 1.0}
def etaler(inst, w, fin):
    i = 0
    while i < len(inst):
        j = i + 1
        while j < len(inst) and inst[j] - inst[i] < .05: j += 1
        if j - i > 1: b = inst[j] if j < len(inst) else fin; q = np.cumsum([0] + [len(m) + 2 for m in w[i:j]]); inst[i:j] = [inst[i] + (b - inst[i]) * float(v) / float(q[-1]) for v in q[:-1]]
        i = j
    return inst
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); t, D, F, mots, voix, faibles = .9, [], [], [], [], []
for i, s in enumerate(h):
    n0 = A.VITESSE["conteur"]; A.VITESSE["conteur"] = .98 if s.get("calme") else n0; x, inst, accord, ent = A.replique(m, s); A.VITESSE["conteur"] = n0; w = A.decoupe(s["texte"]); D.append(t); voix.append(x); F.append(t + x.size / SR); k = 0; inst = etaler([min(v, x.size / SR) for v in inst], w, x.size / SR)
    if accord < .8: faibles.append((i, round(accord, 2), ent))
    while k < len(w):
        j = k + 1
        while j < len(w) and j - k < 3 and len(" ".join(w[k:j + 1])) < 17 and w[j - 1][-1] not in ".!?:,": j += 1
        mots.append({"mots": w[k:j], "instants": [t + v for v in inst[k:j]], "debut": t + inst[k], "fin": t + (inst[j] if j < len(w) else x.size / SR + .15)}); k = j
    t += x.size / SR + PAUSE[i]
fin = t; assert fin > 61.5, fin; n = int(fin * SR); print("à vérifier", faibles); print("durée", round(fin, 1), "s")
V, E, MU = np.zeros(n), np.zeros((2, n)), np.zeros(n)
voix[m_(14)] = np.tanh(voix[m_(14)] * 1.6)
for q, x in zip(D, voix): i = int(q * SR); x = x[: n - i]; V[i:i + len(x)] += x
env = [round(float(np.sqrt((V[int(k / 30 * SR): int(k / 30 * SR) + SR // 20] ** 2).mean() + 1e-12) * 7), 2) for k in range(int(fin * 30) - 2)]
(ICI / "temps_dame.json").write_text(json.dumps({"t": D, "fin": fin, "mots": mots, "env": env}, ensure_ascii=False))
C = json.loads(subprocess.run(["node", "film_dame.js", "coupes"], cwd=ICI, capture_output=True, text=True, check=True).stdout); P = {}
for x in C: P.setdefault(x["r"], []).append((x["d"], x["f"]))
print(len(C), "plans,", round(fin / len(C), 2), "s par plan"); N = P; P = {r: N[m_(r)] for r in range(23)}; D0, F0 = D, F; F = [F0[m_(r)] for r in range(23)]; d = lambda r, k=0: P[r][k][0]; f = lambda r, k=0: P[r][k][1]; e = lambda r, k=0: N[r][k][0]
def poser(x, q, v=1.0, pan=0.0):
    i = int(max(0, q) * SR); x = np.asarray(x)[: max(0, n - i)]; E[0, i:i + len(x)] += v * x * np.sqrt((1 - pan) / 2) * 1.41; E[1, i:i + len(x)] += v * x * np.sqrt((1 + pan) / 2) * 1.41
def fondu(x, a=.25): k = min(int(a * SR), x.size // 3); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x
def pluie(s, dedans=False): x = g.normal(size=int(s * SR)); return fondu(filtre(x, 300, 2400) * .9 if dedans else filtre(x, 700, 7800))
def moteur(s, a=62, b=62): q = temps(s); fr = np.linspace(a, b, q.size) * (1 + .012 * np.sin(2 * np.pi * 5 * q)); ph = np.cumsum(fr) / SR; return fondu(sum(np.sin(2 * np.pi * ph * k) / k for k in (1, 2, 3, 4)) + .35 * filtre(g.normal(size=q.size), 60, 300))
def balai(): q = temps(.42); return filtre(g.normal(size=q.size), 500, 1900) * np.sin(np.pi * q / .42) ** 2
def tonnerre(s=2.8): q = temps(s); return filtre(g.normal(size=q.size), 35, 260) * np.exp(-q * 1.7) * (1 + .7 * np.sin(2 * np.pi * 7 * q) * np.exp(-q)) * 2.2
def crisse(s=.9): q = temps(s); fr = 1050 + 160 * np.sin(2 * np.pi * 3 * q) - 330 * q; ph = np.cumsum(fr) / SR; return (np.sin(2 * np.pi * ph) + .6 * np.sin(2 * np.pi * ph * 1.51) + .5 * filtre(g.normal(size=q.size), 900, 4200)) * np.minimum(1, q * 30) * np.exp(-q * 1.5)
def cri(s=1.15): q = temps(s); y = np.zeros(q.size); [y.__iadd__(np.sin(2 * np.pi * np.cumsum(fr * (1 + .10 * np.sin(np.pi * q / s)) * (1 + .02 * np.sin(2 * np.pi * 31 * q + k))) / SR) / (1 + .4 * k)) for k, fr in enumerate((1180, 1420, 1770, 2360))]; return (y + .8 * filtre(g.normal(size=q.size), 1100, 5200)) * np.minimum(1, q * 40) * np.exp(-q * 1.8)
def clic(): q = temps(.12); return filtre(g.normal(size=q.size), 1800, 7000) * np.exp(-q * 90) + .6 * np.sin(2 * np.pi * 2400 * q) * np.exp(-q * 60)
def goutte(): q = temps(.22); return np.sin(2 * np.pi * (900 + 900 * q / .22) * q) * np.exp(-q * 22)
def portiere(): return np.concatenate([coup(85) + .4 * np.pad(clic(), (0, int(.5 * SR) - clic().size))])
def claque(): q = temps(.5); return filtre(g.normal(size=q.size), 900, 9000) * np.exp(-q * 16)
def gel(s=1.2): q = temps(s); y = np.zeros(q.size); [y.__setitem__(slice(k, k + 900), y[k:k + 900] + (filtre(g.normal(size=900), 3000, 9500) * np.exp(-np.arange(900) / 160))[: max(0, y.size - k)]) for k in g.integers(0, q.size - 900, 46)]; return y
def papier_(): q = temps(.32); return filtre(g.normal(size=q.size), 1500, 8000) * np.sin(np.pi * q / .32) * (1 + .6 * np.sin(2 * np.pi * 34 * q))
boum = A.bande.bruit("boum"); coeur = A.bande.bruit("coeur"); arret = d(15, 2) + .30 * (f(15, 2) - d(15, 2))
DEDANS = {3, 4, 8, 9, 10, 11, 12, 13, 14, 17, 18, 19, 20, 22}
for r, L in P.items(): a, b = L[0][0], L[-1][1]; poser(pluie(b - a + .25, r in DEDANS), a, .085 if r in DEDANS else .105)
poser(moteur(d(6) - 0 + .4), 0, .035); poser(moteur(f(6) - d(6), 62, 34), d(6), .035); poser(moteur(d(14) - d(8) + .2, 40, 68), d(8), .036); poser(moteur(fin - d(21)), d(21), .026); poser(moteur(e(21) - e(20) + .3, 70, 95), e(20), .02)
for a, b in ((d(2), d(6)), (d(8), d(14)), (d(21, 2), d(22))): [poser(balai(), q, .075, -.4 if i % 2 else .4) for i, q in enumerate(np.arange(a, b, .604))]
[poser(tonnerre(1.6), q * D0[0], v, w) or poser(claque(), q * D0[0], .5 * v, w) for q, v, w in ((0, .55, -.3), (.36, .7, .4), (.68, .95, 0))]; poser(cri(.5), .68 * D0[0], .05); poser(tonnerre(3), d(1, 1) + .1, .4); poser(boum, d(1), .5); poser(cloche(147), d(5, 2), .05); poser(boum, d(5, 1), .35); poser(coeur, d(5, 2), .8)
poser(crisse(.5), d(6), .035, -.3); poser(portiere(), d(8) - .35, .40, .5); [poser(goutte(), d(8, 1) + .1 + k * .31, .07, .4) for k in range(4)]; poser(coeur, d(10), .9); poser(coeur, d(11, 1) + .1, .9); poser(cloche(123), d(11, 1), .05)
poser(vent(d(14) - d(12)), d(12), .12); poser(boum, d(12), .55); poser(A.bande.bruit("montee"), d(13), .5)
poser(cri(.5), F[14] - .05, .12); poser(cri(.45), F[14] - .02, .07, .6); poser(tonnerre(2.5), F[14] - .05, .16); poser(boum, F[14], .3)
poser(crisse(max(.8, f(15, 1) - d(15))), d(15) + .1, .045); poser(crisse(1.2), F[15] + .05, .15, -.4); poser(crisse(1.0), F[15] + .45, .13, .5); poser(crisse(.6), d(15, 2), .12); poser(boum, arret, 1.0); poser(coup(60), arret, .7); poser(tonnerre(3), arret - .02, 1.0); poser(claque(), arret, .5); poser(cloche(110), arret + .05, .10); poser(vent(1.6), arret, .22)
poser(tonnerre(2.2), d(1) + .35, .45, -.5); poser(claque(), d(1) + .35, .25, -.5); poser(tonnerre(2.2), d(7) + .7, .35, .5)
[poser(gel(1.3), q, .10, w) for q, w in ((d(8), -.6), (d(8, 1), .6), (d(10), 0), (d(11, 1), -.4), (d(12), .4))]; poser(claque(), d(8) + .2, .2, .5); poser(souffle(.8), d(8), .12, .5)
[poser(papier_(), q, .16, w) for q, w in ((e(20), -.4), (e(20, 1), .3), (e(21), 0), (d(19), .3))]; poser(vent(1.4), e(21), .16); L22 = (d(19) - e(22)) / 4; [(poser(papier_(), e(22) + k * L22, .15), poser(cloche(330 + 40 * k), e(22) + k * L22, .05), poser(souffle(.7), e(22) + (k + .15) * L22, .09)) for k in range(4)]
poser(vent(d(17) - d(16) + .6, .3), d(16), .30); [poser(poc(180 - 12 * k), d(16) + .3 + k * .28, .10 * .85 ** k, .3) for k in range(8)]; poser(tonnerre(3), d(16, 1) + .4, .7)
poser(boum, d(18) + .25, .5); [poser(goutte(), q, .12, .5) for q in np.arange(d(18) + .5, d(20), .52) if not e(20) - .2 < q < d(19)]; poser(clic(), d(19, 1) + .25, .22); poser(coeur, d(20), 1.0)
a22 = d(22, 1) + (f(22, 1) - d(22, 1)) * .56; poser(souffle(.6), a22 - .6, .10, .5); poser(clic(), a22, .75); poser(coup(120), a22, .22); poser(tonnerre(2.5), a22 + .15, .25)
def ding(a=880, b=1320): q = temps(.55); return (np.sin(2 * np.pi * a * q) * np.exp(-q * 9) + np.where(q > .11, np.sin(2 * np.pi * b * (q - .11)) * np.exp(-np.maximum(0, q - .11) * 8), 0)) * np.minimum(1, q * 200)
e_, z_ = e(2), e(27)
poser(cloche(196), e_, .12); poser(cloche(294), e_ + .06, .06); poser(souffle(.7), e_ - .1, .22); poser(ding(784, 1175), e_ + .25, .08); poser(cloche(147), z_, .12); [poser(ding(660 + 55 * (k % 6), 990), z_ + .15 + k * .09, .035, .6 - .06 * k) for k in range(18)]
def morceau(nom, a, b, v, depart=0.0, entree=.5, sortie=.4):
    x = A.lire(dossier / f"musique/{nom}.wav").astype(np.float64); x *= .17 / (np.sqrt((x ** 2).mean()) + 1e-9); k = int((b - a) * SR); y = np.take(x, np.arange(int(depart * SR), int(depart * SR) + k), mode="wrap") * v
    e, s = int(entree * SR), int(sortie * SR); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s); i = int(a * SR); y = y[: n - i]; MU[i:i + len(y)] += y
morceau("route", 0, d(10), .85, 2, .3, .15); morceau("danger", d(10, 0) + .5, d(15) - .02, 1.0, max(0, 14 - (d(15) - d(10))), .8, .03); morceau("merci", d(17), d(20) - .05, 1.0, 0, .6, .1); morceau("merci", d(20) + .5, fin, 1.0, 12, .8, 1.2)
q = np.ones(4410) / 4410; pr = np.convolve(np.clip(np.sqrt(np.convolve(V ** 2, q, "same")) * 9, 0, 1), np.ones(8820) / 8820, "same"); MU *= .60 - .36 * pr
ir = salle(1.5); ir /= np.sqrt((ir ** 2).sum()); rv = V.copy(); fant = np.zeros(n)
for i in (12, 14): a, b = int(D0[m_(i)] * SR), int((F[i] + .1) * SR); fant[a:b] = V[a:b]
rev = [fftconvolve(E[k] * .6 + .04 * V + .55 * fant, np.roll(ir, 900 * k))[:n] * .13 for k in (0, 1)]; dl = int(.012 * SR); MS = np.stack([MU, np.concatenate([np.zeros(dl), MU[:-dl]]) * .5 + MU * .5]) # la voix de la Dame résonne
Y = np.tanh(1.12 * (np.stack([V, V]) + E * .9 + np.stack(rev) + MS)); Y[:, -SR // 2:] *= np.linspace(1, 0, SR // 2); Y *= .87 / np.abs(Y).max()
w = wave.open(str(dossier / "son.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y.T * 32767).astype("<i2").tobytes()); w.close()
