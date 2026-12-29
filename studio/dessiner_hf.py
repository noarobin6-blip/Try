#!/usr/bin/env python3
"""Dessine avec FLUX.2 klein 4B (Apache 2.0) sur la carte graphique partagée de Hugging Face : quelques secondes par image.
python3 studio/dessiner_hf.py histoires/x_images.json dossier [nom,nom…]   (REFAIRE=1 pour remplacer)"""
import json, os, sys, time
from pathlib import Path
from gradio_client import Client, handle_file
from PIL import Image
P, D = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]); D.mkdir(parents=True, exist_ok=True)
noms = sys.argv[3].split(",") if len(sys.argv) > 3 else list(P["images"]); c = Client("black-forest-labs/FLUX.2-klein-4B", verbose=False)
for n in noms:
    f = D / f"{n}.png"
    if f.exists() and not os.environ.get("REFAIRE"): continue
    d, t = P["images"][n], time.time(); l, h = d.get("taille", [720, 1280]); refs = [{"image": handle_file(str(D / f"{r}.png")), "caption": None} for r in d.get("refs", [])]
    try: r = c.predict(prompt=d["texte"] if d.get("nu") else f"{P['style']} {d['texte']}", input_images=refs, mode_choice="Distilled (4 steps)", seed=int(os.environ.get("GRAINE", d.get("graine", 1))), randomize_seed=False, width=l, height=h, num_inference_steps=4, guidance_scale=1.0, prompt_upsampling=False, api_name="/infer")
    except Exception as e: print(n, "ERREUR", str(e)[:300], flush=True); break
    s = r[0] if isinstance(r, (list, tuple)) else r; s = s.get("path") if isinstance(s, dict) else s; Image.open(s).convert("RGB").save(f); print(n, Image.open(f).size, round(time.time() - t, 1), "s", flush=True)
