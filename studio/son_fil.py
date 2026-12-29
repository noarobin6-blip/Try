"""Bande-son d'un film muet « Suis le rouge » : bruitages synthétisés calés sur les plans + musique de Scott Buckley (CC-BY 4.0).
python3 son_fil.py plan.json sortie.wav dossier_musique
plan.json : {"plans":[{"n":"s01","t":0,"d":2.0}…],"fin":35,"sons":[["nom",instant,gain_db]…],"musique":[["fichier",debut_fichier,debut,fin,gain_db]…],"silences":[[a,b]]}"""
import json, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
P = json.load(open(sys.argv[1])); SR = 48000; N = int(P["fin"] * SR); r = np.random.default_rng(3); db = lambda x: 10 ** (x / 20)
f = lambda y, a, b, o=2: sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), y).astype(np.float32); lp = lambda y, a: sosfilt(butter(3, a, "low", fs=SR, output="sos"), y).astype(np.float32)
T = lambda d: np.arange(int(d * SR)) / SR; br = lambda d: r.normal(0, 1, int(d * SR))
def bal(y, a, b, n=40):  # filtre mobile : souffle qui passe
    o = np.zeros(len(y)); L = len(y) // n; w = np.hanning(2 * L)
    for k in range(n - 1): c = a * (b / a) ** (k / n); s = y[k * L:(k + 2) * L]; o[k * L:k * L + len(s)] += f(s, c * .7, min(c * 1.4, 20000)) * w[:len(s)]
    return o
S = {
"tension": lambda: (lambda x: (np.sin(2 * np.pi * (180 * x + 260 * x ** 2)) * .25 + f(br(.7), 900, 2600) * (r.random(len(x)) > .93) * 2.2) * x ** 1.5)(T(.7)),
"claque": lambda: f(br(.35), 1200, 7000) * np.exp(-T(.35) * 38) * 1.6 + np.sin(2 * np.pi * 70 * T(.35)) * np.exp(-T(.35) * 16),
"corde": lambda: (lambda x: np.sin(2 * np.pi * 92 * x + 3 * np.sin(2 * np.pi * 7 * x)) * np.exp(-x * 2.2) * .5 + np.sin(2 * np.pi * 276 * x) * np.exp(-x * 5) * .3)(T(1.6)),
"vent": lambda: bal(br(1.5), 300, 2400) * np.hanning(int(1.5 * SR)) * 1.4,
"passe": lambda: bal(br(.8), 2600, 260) * np.hanning(int(.8 * SR)) * 2.2,
"verre": lambda: sum((np.pad(np.sin(2 * np.pi * q * T(.5)) * np.exp(-T(.5) * r.uniform(9, 26)) * r.uniform(.04, .16), (int(s * SR), int((.7 - s) * SR)))[:int(1.2 * SR) - 9] for q, s in zip(r.uniform(2200, 9500, 60), r.uniform(0, .5, 60) ** 2)), 0) + np.pad(f(br(.4), 2500, 9000) * np.exp(-T(.4) * 14), (0, int(1.2 * SR) - 9 - int(.4 * SR))),
"grince": lambda: (lambda x: f(np.sign(np.sin(2 * np.pi * (60 + 25 * np.sin(3 * x)) * x)) * r.uniform(.6, 1, len(x)), 380, 1700) * np.hanning(len(x)) * .9)(T(1.4)),
"ciseaux": lambda: f(br(.16), 3500, 11000) * np.exp(-T(.16) * 28) * 1.6 + np.sin(2 * np.pi * 4100 * T(.16)) * np.exp(-T(.16) * 22) * .4,
"boum": lambda: (lambda x: np.sin(2 * np.pi * (38 * x + 9 * (1 - np.exp(-x * 9)))) * np.exp(-x * 1.7) + .3 * lp(br(3), 200) * np.exp(-x * 5) * 3)(T(3)),
"vague": lambda: (lambda x: (lp(br(5.5), 260) * 5 + f(br(5.5), 260, 2200) * .55) * np.minimum(1, (x / 3.2) ** 2) * np.minimum(1, (5.5 - x) / 1.2))(T(5.5)),
"eau": lambda: f(br(1.6), 500, 5000) * np.exp(-T(1.6) * 3) * np.minimum(1, T(1.6) * 40) * .9,
"goutte": lambda: np.sin(2 * np.pi * (700 * T(.25) + 1500 * T(.25) ** 2)) * np.exp(-T(.25) * 26) * .5,
"coeur": lambda: (lambda x: np.sin(2 * np.pi * 50 * x) * np.exp(-x * 22) + .7 * np.where(x > .2, np.sin(2 * np.pi * 44 * (x - .2)) * np.exp(-(x - .2) * 22), 0))(T(.7)),
"souffle": lambda: f(br(1.1), 500, 2400) * np.hanning(int(1.1 * SR)) * .5,
"geant": lambda: (lambda x: f(np.sign(np.sin(2 * np.pi * 27 * x + 4 * np.sin(2 * np.pi * 1.3 * x))) + br(3.4) * .4, 45, 420) * np.hanning(len(x)) * 1.3)(T(3.4)),
"corbeaux": lambda: sum(np.pad(f(np.sign(np.sin(2 * np.pi * (520 - 160 * T(.22)) * q * T(.22))) * br(.22), 700, 3400) * np.hanning(int(.22 * SR)) * g, (int(s * SR), int((1.5 - s) * SR)))[:int(1.7 * SR)] for q, s, g in ((1, .05, .5), (1.1, .4, .4), (.93, .62, .5), (1.05, 1.1, .3))),
}
m = np.zeros((N, 2)); amb = f(r.normal(0, 1, N), 80, 520) * .035 * (1 + .5 * np.sin(np.arange(N) / SR * .9)); m += amb[:, None]
def pose(y, t, g, p=0.):
    i = int(t * SR); y = np.asarray(y)[:max(0, N - i)] * db(g); m[i:i + len(y), 0] += y * (1 - max(p, 0)); m[i:i + len(y), 1] += y * (1 + min(p, 0))
for k, (n, t, g) in enumerate(P["sons"]): pose(S[n](), t, g, .35 * np.sin(k * 2.1))
ir = br(1.8) * np.exp(-T(1.8) * 3.6); ir = f(ir, 200, 5200); L = 2 ** int(np.ceil(np.log2(N + len(ir)))); H = np.fft.rfft(ir / np.sqrt((ir ** 2).sum()), L); m += np.stack([np.fft.irfft(np.fft.rfft(m[:, c], L) * H, L)[:N] for c in (0, 1)], 1) * .26  # rue vide : longue réverbération
mu = np.zeros((N, 2))
for fic, ss, a, b, g in P["musique"]:
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(b - a), "-i", f"{sys.argv[3]}/{fic}", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).copy(); n = len(y); e = np.minimum(1, np.minimum(np.arange(n) / (.5 * SR), (n - np.arange(n)) / (.12 * SR if b < P["fin"] - 1 else 1.6 * SR))); i = int(a * SR); y = (y * e[:, None] * db(g))[:N - i]; mu[i:i + len(y)] += y
q = np.ones(N)
for a, b in P.get("silences", []): t = np.arange(N) / SR; q *= 1 - np.clip(np.minimum((t - a) / .04, (b - t) / .15), 0, 1) * .97
m = m * (.15 + .85 * q[:, None]) + mu * q[:, None]; m[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))[:, None]
w = wave.open("/tmp/_fil.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m / max(1, np.abs(m).max()) * .9, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_fil.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=14,aresample=48000", sys.argv[2]], check=True); print("son", P["fin"], "s")
