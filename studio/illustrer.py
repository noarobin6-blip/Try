#!/usr/bin/env python3
"""Dessine les images d'une histoire avec FLUX.2 klein (libre, Apache 2.0), sur processeur.

    python studio/illustrer.py images.json dossier [n°,n°…]

`images.json` : {"style": "...", "images": {"nom": {"texte": "...", "refs": ["autre_nom"], "graine": 1, "taille": [576, 1024]}}}
Un nom cité dans `refs` sert de modèle : c'est ce qui garde les mêmes personnages d'une image à l'autre.
Les images déjà dessinées ne sont pas refaites. Modèle attendu dans $KLEIN.
"""

import gc
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import torch
from diffusers import Flux2KleinPipeline
from PIL import Image

MODELE = os.environ["KLEIN"]
plan, sortie = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
sortie.mkdir(parents=True, exist_ok=True)
choix = sys.argv[3].split(",") if len(sys.argv) > 3 else list(plan["images"])
reste = [n for n in choix if not (sortie / f"{n}.png").exists()]


def texte(n):
    d = plan["images"][n]
    return d["texte"] if d.get("nu") else f"{plan['style']} {d['texte']}"


def cache(n):
    return sortie / f".{hashlib.sha1(texte(n).encode()).hexdigest()[:16]}.pt"


# 1. les textes, puis on libère la mémoire
a_lire = [n for n in reste if not cache(n).exists()]
if a_lire:
    lecteur = Flux2KleinPipeline.from_pretrained(MODELE, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        for n in a_lire:
            torch.save(lecteur.encode_prompt(prompt=texte(n), device="cpu")[0], cache(n))
    del lecteur
    gc.collect()
    print("textes lus", len(a_lire), flush=True)

# 2. les dessins
if reste:
    peintre = Flux2KleinPipeline.from_pretrained(MODELE, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    peintre.set_progress_bar_config(disable=True)
    for n in reste:
        d, t = plan["images"][n], time.time()
        refs = [Image.open(sortie / f"{r}.png").convert("RGB") for r in d.get("refs", [])]
        refs = [im.resize((im.width // 32 * 16, im.height // 32 * 16)) for im in refs]
        l, h = d.get("taille", [576, 1024])
        im = peintre(image=refs or None, prompt_embeds=torch.load(cache(n)), width=l, height=h, num_inference_steps=4, guidance_scale=1.0,
                     generator=torch.Generator().manual_seed(d.get("graine", 1))).images[0]
        im.save(sortie / f"{n}.png")
        print(f"IMAGE {n} {time.time() - t:.0f} s", flush=True)
