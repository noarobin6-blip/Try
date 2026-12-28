"""Bande-son de l'essai : voix, grincement de roue, vent, musique ; écrit aussi l'instant de chaque mot."""
import json, sys, pathlib
import wave
import numpy as np
from scipy.signal import butter, sosfilt
R = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "studio")]
import assembler as A
from faster_whisper import WhisperModel
SR = A.SR; g = np.random.default_rng(4)
def bande(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def grince(d=0.85, f=410):
    n = int(d * SR); t = np.arange(n) / SR; u = t / d
    fr = f * (1 + 0.35 * np.sin(np.pi * u) + 0.05 * np.sin(2 * np.pi * 23 * t)); ph = np.cumsum(fr) / SR
    x = sum(np.sin(2 * np.pi * ph * k) / k for k in (1, 2, 3, 5, 7)) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (38 + 30 * u) * t)))
    return bande(x + 0.15 * g.normal(size=n), 300, 4200) * np.sin(np.pi * u) ** 0.6
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
S = json.loads(pathlib.Path(sys.argv[1]).read_text())["scenes"]; t = 2.3; debuts, mots, voix = [], [], []
for s, pause in zip(S, (0.35, 0.7, 1.5)):
    x, inst, accord, ent = A.replique(m, s); print(round(accord, 2), ent); debuts.append(t); voix.append((t, x)); w = A.decoupe(s["texte"]); k = 0
    while k < len(w):
        j = k + 1
        while j < len(w) and j - k < 3 and len(" ".join(w[k:j + 1])) < 17 and w[j - 1][-1] not in ".!?:,": j += 1
        mots.append({"mots": w[k:j], "instants": [t + v for v in inst[k:j]], "debut": t + inst[k], "fin": t + (inst[j] if j < len(w) else x.size / SR + 0.25)}); k = j
    t += x.size / SR + pause
n = int(t * SR); y = np.zeros(n + SR)
def poser(x, q, v): i = int(q * SR); x = x[: len(y) - i]; y[i: i + len(x)] += v * x
for q, x in voix: poser(x, q, 1.0)
for k, q in enumerate(np.arange(0.15, debuts[1], 1.61)): poser(grince(0.8, 400), q, 0.20 if q < 2.2 else 0.05); poser(grince(0.55, 300), q + 0.82, 0.15 if q < 2.2 else 0.04)
v = bande(g.normal(size=n), 180, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR)); poser(v, 0, 0.05)
mus = A.lire(R / "sorties/histoires/geant/musique/nuit.wav")[: n]; mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-9); poser(mus * np.minimum(1, np.arange(len(mus)) / SR / 2.5), 0, 0.028)
poser(A.bande.bruit("boum"), debuts[2], 0.6); y = np.tanh(1.15 * y[:n]); y[-SR // 2:] *= np.linspace(1, 0, SR // 2)
w = wave.open(sys.argv[2], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y / np.abs(y).max() * 0.9 * 32767).astype(np.int16).tobytes()); w.close()
json.dump({"t": debuts, "fin": t, "mots": mots}, open("mots.json", "w"), ensure_ascii=False)
print("durée", round(t, 1), debuts)
