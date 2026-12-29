#!/usr/bin/env python3
"""Monte un film muet « Suis le rouge » : plans animés → 1080×1920, 24 i/s, rouge ravivé, grain, secousses, puis son.
python3 studio/monter_fil.py plan.json sortie.mp4 dossier_musique
plan.json : {"dossier":"…","plans":[{"n":"a2","de":0,"a":2.5,"v":1.0,"zoom":[1,1.05],"secousse":0}…],"sons":[[nom,plan,décalage,dB]…],"musique":[…],"silences":[[plan,décalage,durée]]}"""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np
P = json.load(open(sys.argv[1])); D = Path(P["dossier"]); W, H, I = 1080, 1920, 24; r = np.random.default_rng(2); tmp = Path(sys.argv[2]).with_suffix(".tmp.mp4"); cv2.setNumThreads(2)
G = [cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (960, 540)).astype(np.float32), (0, 0), .8), (W, H))[..., None] * 7 for _ in range(6)]; y, x = np.mgrid[0:H, 0:W].astype(np.float32); V = (1 - .30 * np.clip(np.hypot((x - W / 2) / 740, (y - H / 2) / 1200) - .5, 0, 1))[..., None]
o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(I), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE); t = {}; k = 0
for q in P["plans"]:
    n = max(1, round((q["a"] - q["de"]) / q.get("v", 1) * I)); t.setdefault(q["n"], k / I); f = None
    if q["n"] != "noir":
        c = cv2.VideoCapture(str(D / (q["n"] + ".mp4"))); f = []
        while True:
            ok, im = c.read()
            if not ok: break
            f.append(im)
    for j in range(n):
        if f is None: im = np.zeros((H, W, 3), np.float32)
        else:
            s = min(len(f) - 1.001, q["de"] * I + j * q.get("v", 1)); a = int(s); u = s - a; b = f[a] if u < .02 else cv2.addWeighted(f[a], 1 - u, f[min(a + 1, len(f) - 1)], u, 0)
            z = q.get("zoom", [1, 1.04]); z = z[0] + (z[1] - z[0]) * j / max(1, n - 1); e = H / b.shape[0] * z * 1.004; w = q.get("secousse", 0); M = np.float32([[e, 0, W / 2 - b.shape[1] / 2 * e + w * r.normal()], [0, e, H / 2 - b.shape[0] / 2 * e + w * r.normal()]]); im = cv2.warpAffine(b, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
            im = im + .35 * (im - cv2.GaussianBlur(im, (0, 0), 2.2)); m = np.clip((im[..., 2] - np.maximum(im[..., 0], im[..., 1]) * 1.75 - 18) / 50, 0, 1)[..., None]; im = im * (1 - m) + m * np.stack([im[..., 0] * .75, im[..., 1] * .55, np.minimum(255, im[..., 2] * 1.35 + 12)], 2); im = im * V + G[k % 6]
        o.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes()); k += 1
o.stdin.close(); o.wait(); fin = k / I
S = {"fin": fin, "sons": [[n, t[p] + d, g] for n, p, d, g in P["sons"]], "musique": [[f, s, (t[a] if a else 0) + da, (t[b] + db if b else fin), g] for f, s, a, da, b, db, g in P["musique"]], "silences": [[t[p] + d, t[p] + d + l] for p, d, l in P.get("silences", [])]}
js, wav = Path(sys.argv[2]).with_suffix(".son.json"), Path(sys.argv[2]).with_suffix(".wav"); js.write_text(json.dumps(S)); subprocess.run([sys.executable, str(Path(__file__).with_name("son_fil.py")), str(js), str(wav), sys.argv[3]], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", sys.argv[2]], check=True); tmp.unlink(); js.unlink(); print("film", round(fin, 2), "s", {a: round(b, 2) for a, b in t.items()})
