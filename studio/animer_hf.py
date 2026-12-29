#!/usr/bin/env python3
"""Anime un dessin avec LTX-2.5 sur la carte graphique partagée de Hugging Face (quota : 5 min/jour, 40 avec PRO).
python3 studio/animer_hf.py image.png sortie.mp4 "consigne" [secondes] [largeur] [hauteur] [graine]
Le jeton n'est jamais lu ici : l'environnement l'ajoute aux requêtes vers lightricks-ltx-2-5.hf.space."""
import shutil, sys, time
from gradio_client import Client, handle_file
img, sortie, consigne = sys.argv[1:4]; s, l, h, g = (sys.argv[4:] + [None] * 4)[:4]; t = time.time()
c = Client("https://lightricks-ltx-2-5.hf.space", verbose=False)
r = c.predict(prompt=consigne, image_path=handle_file(img), height=int(h or 1024), width=int(l or 576), duration_s=float(s or 4), seed=int(g or 7), decoder="conv", auto_len=False, randomize_seed=False, do_enhance=False, api_name="/run")
v = r[0]; v = v.get("video", v) if isinstance(v, dict) else v; shutil.copy(v if isinstance(v, str) else v["path"], sortie); print(sortie, round(time.time() - t), "s", r[2:])
