"""Bande-son de « Noyé dans l'espace » : radio d'origine, narrateur sans accélération, musique de Scott Buckley (CC-BY 4.0),
respiration et eau synthétisées. python3 son_casque.py <dossier sources> <dossier sortie>"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "studio")); import voix_qwen as VQ
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True); SR = 48000; rng = np.random.default_rng(4)
T = [s["texte"] for s in json.loads((R / "histoires/casque.json").read_text())["scenes"]]
def lire(f, ss=0, t=None, filtre=None, ch=1):
    c = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", str(f)] + (["-af", filtre] if filtre else []) + ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy(); return y.reshape(-1, 2) if ch == 2 else y
db = lambda x: 10 ** (x / 20)
def fondu(y, a=.01, b=.02):
    y = y.copy(); n, m = int(a * SR), int(b * SR); f = np.ones(len(y), np.float32); f[:n] = np.linspace(0, 1, n); f[-m:] = np.linspace(1, 0, m); return y * (f[:, None] if y.ndim == 2 else f)
def niveau(y, cible): return y * db(cible) / (np.sqrt((y[np.abs(y) > .01] ** 2).mean()) + 1e-6)
VOIX = "silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.08,areverse,highpass=f=65,equalizer=f=130:t=q:w=0.9:g=2,equalizer=f=320:t=q:w=1.1:g=-2.2,equalizer=f=4200:t=q:w=1.2:g=2,acompressor=threshold=-21dB:ratio=2.6:attack=8:release=140:makeup=1.5"
def voix(k): return niveau(fondu(lire(VQ.cle("doc_h", T[k]), filtre=VOIX), .005, .04), -18.5)
def radio(a, b): return niveau(fondu(lire(SRC / "malf.mov", a, b - a, "highpass=f=260,lowpass=f=4300,afftdn=nf=-28,acompressor=threshold=-24dB:ratio=4:attack=4:release=90,equalizer=f=1900:t=q:w=1:g=3"), .02, .05), -18.5)
# (genre, donnée, silence après, sous-titre radio)
SEQ = [("r", (195.30, 197.96), .22, "Je sens beaucoup d'eau derrière ma tête."), ("v", 0, .55), ("v", 1, .35), ("v", 2, .30), ("r", (206.84, 208.60), .28, "On dirait qu'il y a beaucoup d'eau."), ("v", 3, .22),
       ("r", (280.46, 281.72), .32, "Mais je peux transpirer combien, moi ?"), ("v", 4, .28), ("r", (362.62, 364.36), .45, "On va interrompre la sortie."), ("v", 5, .35), ("v", 6, .9), ("v", 7, .55), ("v", 8, .75), ("a", 1.9, .0), ("v", 9, .6), ("v", 10, .5), ("v", 11, .4), ("v", 12, 1.5)]
def ecr(z):
    for a, b in (("deux mille treize", "2013"), ("deux mille vingt-sept", "2027"), ("quatre cents kilomètres", "400 kilomètres"), ("vingt-trois", "23"), ("Artemis trois", "Artemis III"), ("un litre et demi", "1,5 litre")): z = z.replace(a, b)
    return z
t, ev = .04, []
for s in SEQ:
    y = voix(s[1]) if s[0] == "v" else radio(*s[1]) if s[0] == "r" else np.zeros(int(s[1] * SR), np.float32)
    ev.append(dict(g=s[0], k=s[1] if s[0] == "v" else None, t=round(t, 3), d=round(len(y) / SR, 3), st=s[3] if len(s) > 3 else None, y=y)); t += len(y) / SR + s[2]
FIN = t; N = int(FIN * SR); V = {e["k"]: e for e in ev if e["g"] == "v"}; A = next(e for e in ev if e["g"] == "a")["t"]
piste = lambda: np.zeros((N, 2), np.float32)
def pose(p, y, t, g=0., pan=0.):
    i = int(t * SR); y = y if y.ndim == 2 else np.stack([y * (1 - max(pan, 0)), y * (1 + min(pan, 0))], 1)
    if i < 0: y = y[-i:]; i = 0
    y = y[:max(0, N - i)]; p[i:i + len(y)] += y * db(g)
filt = lambda y, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), y, axis=0).astype(np.float32)
bas = lambda y, f: sosfilt(butter(3, f, "low", fs=SR, output="sos"), y, axis=0).astype(np.float32)
def impact(d=2.6, f=46): x = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * (f * x + 22 * (1 - np.exp(-x * 9)) / 9 * 4)) * np.exp(-x * 2.3) + .25 * bas(rng.normal(0, 1, len(x)), 240) * np.exp(-x * 7)).astype(np.float32) * .6
def souffle(d, inspire): x = np.linspace(0, 1, int(d * SR)); e = np.sin(np.pi * x ** (.75 if inspire else .5)) ** 1.5; n = rng.normal(0, 1, len(x)); return (filt(n, 700, 2600) * .5 + filt(n, 260, 700) * (.25 if inspire else .7)).astype(np.float32) * e * .35
def coeur(): x = np.arange(int(.5 * SR)) / SR; b = lambda q, f: np.where(x > q, np.sin(2 * np.pi * f * (x - q)) * np.exp(-(np.maximum(x - q, 0)) * 26), 0); return (b(0, 52) + .7 * b(.17, 44)).astype(np.float32)
def bulles(d, n):
    y = np.zeros(int(d * SR), np.float32)
    for _ in range(n): u = rng.uniform(.03, .12); x = np.arange(int(u * SR)) / SR; f = rng.uniform(280, 900); b = np.sin(2 * np.pi * (f * x + f * 2.2 * x * x)) * np.exp(-x * 40) * rng.uniform(.2, 1); i = rng.integers(0, max(1, len(y) - len(b))); y[i:i + len(b)] += b.astype(np.float32)
    return bas(y, 1500)
parole, fx, mus = piste(), piste(), piste()
for e in ev:
    if e["g"] == "a": continue
    pose(parole, e["y"], e["t"])
    if e["g"] == "r": n = lire(SRC / "malf.mov", 211.95, .7, "highpass=f=300,lowpass=f=4000"); pose(fx, fondu(np.tile(n, 6)[:int((e["d"] + .1) * SR)], .02, .08), e["t"] - .04, 6)
# ambiance : ventilation de la combinaison, puis respiration étouffée quand il n'y voit plus
n = rng.normal(0, 1, (N, 2)).astype(np.float32); air = filt(n, 90, 420) * .05; pose(fx, air, 0, -9)
d0, d1 = V[5]["t"] + 1.0, V[8]["t"]; q, k = d0, 0
while q < d1:
    a = q - d0; u = 1.25 - .35 * min(1, a / 12); pose(fx, bas(souffle(u, k % 2 == 0), 1500), q, -11 + 5 * min(1, a / 8), .15 * (-1) ** k); q += u * 1.12; k += 1
q = V[6]["t"]
while q < V[8]["t"] + 2: pose(fx, coeur(), q, -7); q += .82
for a, b, m, g in ((.0, 4., 14, -16), (V[1]["t"] + V[1]["d"] - 2.2, 3, 18, -15), (V[2]["t"], V[2]["d"], 60, -16), (V[5]["t"] + .6, V[5]["d"] + 3, 90, -13)): pose(fx, bulles(b, m), a, g)
import re
for t_, g in ((V[0]["t"] + V[0]["d"] * .56, -7), (V[4]["t"] - .05, -13), (V[5]["t"] + V[5]["d"], -8), (A, -6), (V[10]["t"] - .1, -11), (V[12]["t"] + V[12]["d"] + .1, -9)): pose(fx, impact(), t_, g)
# vraie prise de son de la cabine pendant le sauvetage
cab = lire(SRC / "malf.mov", 445, 24, "highpass=f=120,volume=1.0", 2); cab = niveau(cab, -27); pose(fx, fondu(cab[:int((V[10]["t"] - A) * SR)], .05, 1.2), A, 0)
# musique
M = R.parent and SRC.parent / "mus"
def env(pts): x, y = zip(*pts); return db(np.interp(np.arange(N) / SR, x, y)).astype(np.float32)[:, None]
m1 = lire(M / "soundcloud-428578143.mp3", 3.5, None, None, 2); m2 = lire(M / "adrift-among-infinite-stars.mp3", 48, None, None, 2); p1, p2 = piste(), piste(); pose(p1, m1, 0); pose(p2, m2, A - .3)
nuit = V[5]["t"] + V[5]["d"]; p1 *= env([(0, -3), (V[1]["t"], -4), (nuit - 6, -6), (nuit, -5), (nuit + .25, -60), (V[7]["t"], -60), (V[7]["t"] + 2, -12), (A - .4, -9), (A, -60), (FIN, -60)]); p2 *= env([(0, -60), (A, -60), (A + 1.5, -6), (V[10]["t"], -11), (V[11]["t"], -6), (V[12]["t"] - .2, -5), (V[12]["t"] + V[12]["d"] - .75, -7), (V[12]["t"] + V[12]["d"] - .55, -50), (V[12]["t"] + V[12]["d"] + .1, -8), (FIN - .6, -9), (FIN, -40)]); mus = p1 + p2
# la musique s'efface sous la voix
e = np.abs(parole).max(1); e = sosfiltfilt(butter(1, 3.2, "low", fs=SR, output="sos"), e); duck = (1 / (1 + 11 * np.clip(e, 0, .25)))[:, None].astype(np.float32); mix = parole + mus * .62 * duck + fx * (.45 + .55 * duck)
f = np.ones(N, np.float32); f[-int(.25 * SR):] = np.linspace(1, 0, int(.25 * SR)); mix *= f[:, None]
sf = OUT / "brut.wav"; w = wave.open(str(sf), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix * .7, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sf), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000", str(OUT / "son.wav")], check=True)
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=3); ecoute = []
for x in ev:
    if x["g"] == "v":
        y = np.interp(np.arange(0, len(x["y"]), 3), np.arange(len(x["y"])), x["y"]).astype(np.float32); W = [z for s in m.transcribe(y, language="fr", beam_size=2, word_timestamps=True)[0] for z in s.words]; ecoute.append(f"{x['k']}: " + "".join(z.word for z in W))
        c = ecr(T[x["k"]]).split(); L = np.cumsum([0] + [len(z) for z in c]); wl = np.cumsum([0] + [len(z.word.strip()) for z in W]); xs, ys = wl / wl[-1], [W[0].start] + [z.end for z in W]; g, i = [], 0
        while i < len(c):
            j = i + 1
            while j < len(c) and j - i < 4 and len(" ".join(c[i:j + 1])) <= 20 and c[j - 1][-1] not in ".,?!:": j += 1
            if c[j - 1] in ("?", "!"): pass
            while j < len(c) and c[j] in ("?", "!", ":"): j += 1
            g.append(dict(m=" ".join(c[i:j]), t=round(x["t"] + float(np.interp(L[i] / L[-1], xs, ys)), 3))); i = j
        for a, b in zip(g, g[1:] + [dict(t=x["t"] + x["d"] + .12)]): a["f"] = round(b["t"], 3)
        x["mots"] = g
print("\n".join(ecoute)); json.dump(dict(fin=round(FIN, 3), ev=[{k: v for k, v in x.items() if k != "y"} for x in ev]), open(OUT / "temps.json", "w"), ensure_ascii=False, indent=0); print("FIN", round(FIN, 2), [(x["g"], x["k"], x["t"], x["d"]) for x in ev])
