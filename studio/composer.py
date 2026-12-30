#!/usr/bin/env python3
"""Compose des musiques instrumentales originales avec ACE-Step 1.5 (licence MIT), sur processeur.

    ACE=<modèle> python studio/composer.py morceaux.json dossier

`morceaux.json` : {"nom": {"style": "...", "duree": 60, "bpm": 72, "ton": "A minor", "graine": 1}}. Un morceau déjà composé n'est pas refait.
"""

import json
import os
import sys
import time
from pathlib import Path

import soundfile as sf
import torch
from diffusers import AceStepPipeline

dossier = Path(sys.argv[2])
dossier.mkdir(parents=True, exist_ok=True)
reste = {n: d for n, d in json.loads(Path(sys.argv[1]).read_text()).items() if not (dossier / f"{n}.wav").exists()}
if reste:
    groupe = AceStepPipeline.from_pretrained(os.environ["ACE"], dtype=torch.bfloat16)
    groupe.set_progress_bar_config(disable=True)
    for n, d in reste.items():
        t = time.time()
        son = groupe(prompt=d["style"] + ", instrumental, no vocals, high quality studio recording", lyrics=d.get("structure", "[Instrumental]"), audio_duration=float(d["duree"]),
                     bpm=d.get("bpm"), keyscale=d.get("ton"), num_inference_steps=8, guidance_scale=1.0,
                     generator=torch.Generator().manual_seed(d.get("graine", 1))).audios[0]
        sf.write(dossier / f"{n}.wav", son.float().cpu().numpy().T, 48000)
        print(f"MUSIQUE {n} {time.time() - t:.0f} s", flush=True)
