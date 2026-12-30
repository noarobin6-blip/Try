#!/usr/bin/env python3
"""Prépare une musique pour l'atelier : sépare batterie, basse et mélodie, trouve la grille des temps.
python theme.py musique.wav dossier   → batterie.wav, basse.wav, melodie.wav, grille.json (à lancer avec l'environnement qui contient demucs et librosa)"""
import sys, json, os, warnings; warnings.filterwarnings("ignore")
import numpy as np, torch, librosa, soundfile as sf
from demucs.pretrained import get_model; from demucs.apply import apply_model
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); torch.set_num_threads(int(os.environ.get("FILS", 4)))
y, _ = librosa.load(src, sr=44100, mono=False); y = np.atleast_2d(y); y = np.repeat(y, 2, 0)[:2]; x = torch.tensor(y); r = x.mean(0); m = get_model("htdemucs"); m.eval()
with torch.no_grad(): o = apply_model(m, ((x - r.mean()) / r.std())[None], overlap=.15)[0] * r.std()
S = {k: o[i].numpy() for i, k in enumerate(m.sources)}; S = dict(batterie=S["drums"], basse=S["bass"], melodie=S["other"] + S["vocals"]); ref = np.sqrt((y ** 2).mean()) + 1e-9
for k, v in S.items(): sf.write(f"{out}/{k}.wav", librosa.resample(v, orig_sr=44100, target_sr=48000).T / ref * .1, 48000)
t, b = librosa.beat.beat_track(y=S["batterie"].mean(0) + .3 * y.mean(0), sr=44100, units="time"); json.dump(dict(bpm=float(np.atleast_1d(t)[0]), temps=[round(float(q), 3) for q in b]), open(f"{out}/grille.json", "w"))
v = np.sqrt((o[m.sources.index("vocals")].numpy() ** 2).mean()) / ref; h = librosa.onset.onset_strength(y=y.mean(0), sr=44100); on = int(((h[1:-1] > h[:-2]) & (h[1:-1] >= h[2:]) & (h[1:-1] > h.mean() * 1.4)).sum()) / (y.shape[1] / 44100)  # onset_detect de librosa plante ici (numba)
C = librosa.feature.chroma_cqt(y=y.mean(0), sr=44100); C = librosa.util.sync(C, librosa.time_to_frames(b, sr=44100)); C = C / (np.linalg.norm(C, axis=0) + 1e-9); rep = max(float(np.mean([C[:, i] @ C[:, i + p] for i in range(C.shape[1] - p)])) for p in (8, 16) if C.shape[1] > p + 4)
print(os.path.basename(src), "bpm", round(float(np.atleast_1d(t)[0])), "attaques/s", round(on, 1), "répétition", round(rep, 2), "voix parasite", round(float(v), 2), "durée", round(y.shape[1] / 44100, 1), flush=True)
