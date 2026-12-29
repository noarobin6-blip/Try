#!/usr/bin/env python3
"""Anime des dessins avec Wan 2.2 5B Turbo (libre, Apache 2.0), entièrement ici, sur processeur : sans compte, sans quota.

    WAN=dossier python studio/animer_wan.py textes images.json dessins      # une fois ; le lecteur de texte peut ensuite être supprimé
    WAN=dossier python studio/animer_wan.py films  images.json dessins [nom,nom…]

Mouvement : champ "geste" ; durée : "images_wan" (4k+1, 24 images/s, 49 par défaut). LARG/HAUT : taille (multiples de 32).
Le résultat brut est gardé (.latent.pt) : si la machine redémarre, seul le développement de l'image est refait.
"""
import hashlib, json, os, sys, time
from pathlib import Path
import torch
M = Path(os.environ["WAN"]); ordre, P, D = sys.argv[1], json.loads(Path(sys.argv[2]).read_text())["images"], Path(sys.argv[3])
noms = sys.argv[4].split(",") if len(sys.argv) > 4 else [n for n, d in P.items() if d.get("geste")]
torch.set_num_threads(int(os.environ.get("FILS", 4)))
cache = lambda n: D / f".wan-{hashlib.sha1(P[n]['geste'].encode()).hexdigest()[:16]}.pt"
if ordre == "textes":
    from transformers import AutoTokenizer, UMT5EncoderModel
    lire = [n for n in noms if not cache(n).exists()]
    if lire:
        t = AutoTokenizer.from_pretrained(M / "tokenizer"); m = UMT5EncoderModel.from_pretrained(M / "text_encoder", dtype=torch.bfloat16, low_cpu_mem_usage=True).eval()
        with torch.no_grad():
            for n in lire:
                e = t([P[n]["geste"]], padding="max_length", max_length=512, truncation=True, return_tensors="pt"); L = int(e.attention_mask.sum()); s = m(e.input_ids[:, :L], e.attention_mask[:, :L]).last_hidden_state
                torch.save(torch.cat([s, s.new_zeros(1, 512 - L, s.shape[2])], 1), cache(n)); print("lu", n, flush=True)
    print("textes prêts")
else:
    import numpy as np
    from diffusers import AutoencoderKLWan, UniPCMultistepScheduler, WanImageToVideoPipeline, WanTransformer3DModel
    from diffusers.utils import export_to_video
    from PIL import Image
    L, H = int(os.environ.get("LARG", 704)), int(os.environ.get("HAUT", 1280)); t0 = time.time()
    vae = AutoencoderKLWan.from_pretrained(M / "vae", torch_dtype=torch.bfloat16); tr = WanTransformer3DModel.from_pretrained(M / "transformer", torch_dtype=torch.bfloat16)
    pipe = WanImageToVideoPipeline(tokenizer=None, text_encoder=None, vae=vae, transformer=tr, scheduler=UniPCMultistepScheduler.from_pretrained(M / "scheduler", flow_shift=5.0), expand_timesteps=True); print("modèle prêt", round(time.time() - t0), "s", flush=True)
    for n in noms:
        f, b = D / f"{n}.mp4", D / f".{n}.latent.pt"
        if f.exists() or not (D / f"{n}.png").exists(): continue
        t = time.time(); im = Image.open(D / f"{n}.png").convert("RGB").resize((L, H), Image.LANCZOS)
        with torch.inference_mode():
            if b.exists(): z = torch.load(b)
            else:
                z = pipe(image=im, prompt_embeds=torch.load(cache(n)), width=L, height=H, num_frames=P[n].get("images_wan", 49), num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator().manual_seed(int(os.environ.get("GRAINE", P[n].get("graine", 1)))), output_type="latent").frames; torch.save(z, b)
            t1 = time.time(); print("CALCUL", n, round(t1 - t), "s", tuple(z.shape), flush=True); c = vae.config; m = torch.tensor(c.latents_mean).view(1, -1, 1, 1, 1); s = torch.tensor(c.latents_std).view(1, -1, 1, 1, 1)
            v = vae.decode((z.float() * s + m).to(torch.bfloat16), return_dict=False)[0]; v = ((v[0].float().permute(1, 2, 3, 0) / 2 + .5).clamp(0, 1)).numpy()
        export_to_video(list(v), str(f), fps=24, quality=9); b.unlink(); print("FILM", n, v.shape, "développement", round(time.time() - t1), "s, total", round(time.time() - t), "s", flush=True)
