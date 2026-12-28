#!/usr/bin/env python3
"""Anime des dessins avec LTX-Video 2B distillé, sur processeur (dessin de départ -> 2 s de film).

    python studio/animer.py textes images.json dossier     # lit les phrases de mouvement une fois pour toutes
    python studio/animer.py films  images.json dossier [nom,nom…]

Le mouvement vient du champ "geste" de chaque image ; "fin" (nom d'un autre dessin) fixe la pose d'arrivée, "etapes" ([[dessin, n° d'image]…]) des poses de passage, "images" la durée (8k+1). Modèle attendu dans $LTX.
"""

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import torch

MODELE = Path(os.environ["LTX"])
ordre, plan, dossier = sys.argv[1], json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3])
noms = sys.argv[4].split(",") if len(sys.argv) > 4 else [n for n, d in plan["images"].items() if d.get("geste")]
FIXE = "2D animated cartoon film, bold ink outlines, gouache painting, smooth animation, the drawing style never changes. "


def cache(n):
    return dossier / f".geste-{hashlib.sha1(plan['images'][n]['geste'].encode()).hexdigest()[:16]}.pt"


if ordre == "textes":
    from transformers import AutoTokenizer, T5EncoderModel
    lire = [n for n in noms if not cache(n).exists()]
    if lire:
        mots = AutoTokenizer.from_pretrained(MODELE / "tokenizer")
        t5 = T5EncoderModel.from_pretrained(MODELE / "text_encoder", dtype=torch.bfloat16, low_cpu_mem_usage=True)
        with torch.no_grad():
            for n in lire:
                e = mots(FIXE + plan["images"][n]["geste"], padding="max_length", max_length=128, truncation=True, return_tensors="pt")
                torch.save((t5(e.input_ids, attention_mask=e.attention_mask)[0], e.attention_mask), cache(n))
    print("gestes lus", len(lire))
else:
    import numpy as np
    from diffusers import AutoencoderKLLTXVideo, FlowMatchEulerDiscreteScheduler, LTXConditionPipeline, LTXVideoTransformer3DModel
    from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
    from diffusers.utils import export_to_video
    from PIL import Image
    CONFIGS = os.environ["LTX_CONFIGS"]  # dossiers vae/ et transformer/ du dépôt Lightricks/LTX-Video-0.9.5
    poids = str(MODELE / "ltxv-2b-0.9.8-distilled.safetensors")
    film = LTXConditionPipeline(
        scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(MODELE / "scheduler", use_dynamic_shifting=False, shift=1.0), text_encoder=None, tokenizer=None,
        vae=AutoencoderKLLTXVideo.from_single_file(poids, config=CONFIGS, subfolder="vae", torch_dtype=torch.bfloat16),
        transformer=LTXVideoTransformer3DModel.from_single_file(poids, config=CONFIGS, subfolder="transformer", torch_dtype=torch.bfloat16))
    film.vae.enable_tiling()
    film.set_progress_bar_config(disable=True)
    L, H = int(os.environ.get("LARG", 576)), int(os.environ.get("HAUT", 1024))
    for n in noms:
        sortie = dossier / f"{n}.mp4"
        if sortie.exists() or not (dossier / f"{n}.png").exists():
            continue
        t = time.time()
        im = Image.open(dossier / f"{n}.png").convert("RGB").resize((L, H), Image.LANCZOS)
        e, m = torch.load(cache(n))
        nb = plan["images"][n].get("images", int(os.environ.get("IMAGES", 49)))
        reperes = [LTXVideoCondition(image=im, frame_index=0)]
        poses = plan["images"][n].get("etapes", []) + ([[plan["images"][n]["fin"], nb - 1]] if plan["images"][n].get("fin") else [])
        for pose, quand in poses:  # le mouvement passe par ces dessins
            pose = Image.open(dossier / f"{pose}.png").convert("RGB").resize((L, H), Image.LANCZOS)
            reperes.append(LTXVideoCondition(image=pose, frame_index=quand))
        images = film(conditions=reperes, prompt_embeds=e, prompt_attention_mask=m, width=L, height=H,
                      num_frames=nb, timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03][:8], guidance_scale=1.0,
                      decode_timestep=0.05, decode_noise_scale=0.025, image_cond_noise_scale=0.0,
                      generator=torch.Generator().manual_seed(plan["images"][n].get("graine", 1))).frames[0]
        export_to_video(images, str(sortie), fps=24)
        print(f"FILM {n} {time.time() - t:.0f} s", flush=True)
