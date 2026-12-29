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
        # le lecteur (11 Go) est chargé morceau par morceau puis effacé : il ne reste jamais entier sur le disque
        import urllib.request
        from safetensors.torch import load_file
        from transformers import UMT5Config
        U = "https://huggingface.co/yetter-ai/Wan2.2-TI2V-5B-Turbo-Diffusers/resolve/main/text_encoder/"; (M / "te").mkdir(exist_ok=True)
        def prendre(f, essais=4):
            for k in range(essais):
                try: urllib.request.urlretrieve(U + f, M / "te" / f); return M / "te" / f
                except Exception as e: print("reprise", f, repr(e)[:80], flush=True); time.sleep(5)
            raise SystemExit("téléchargement impossible : " + f)
        prendre("config.json"); t = AutoTokenizer.from_pretrained(M / "tokenizer")
        with torch.device("meta"): m = UMT5EncoderModel(UMT5Config.from_pretrained(M / "te"))
        for k in (1, 2, 3):
            f = prendre(f"model-0000{k}-of-00003.safetensors"); d = {n: v.to(torch.bfloat16).clone() for n, v in load_file(f).items()}; f.unlink()
            if "shared.weight" in d: d["encoder.embed_tokens.weight"] = d["shared.weight"]
            m.load_state_dict(d, strict=False, assign=True); del d; print("morceau", k, flush=True)
        m.eval(); assert not [n for n, q in m.named_parameters() if q.is_meta]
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
    sys.path.insert(0, os.environ.get("TAEHV", "/home/user/madebyollin/taehv")); from taehv import TAEHV  # développement rapide (MIT)
    vif = TAEHV(str(Path(os.environ.get("TAEHV", "/home/user/madebyollin/taehv")) / "taew2_2_super.pth")).eval()
    for n in noms:
        f, b = D / f"{n}.mp4", D / f".{n}.latent.pt"
        if f.exists() or not (D / f"{n}.png").exists(): continue
        t = time.time(); im = Image.open(D / f"{n}.png").convert("RGB").resize((L, H), Image.LANCZOS)
        with torch.inference_mode():
            if b.exists(): z = torch.load(b)
            else:
                z = pipe(image=im, prompt_embeds=torch.load(cache(n)), width=L, height=H, num_frames=P[n].get("images_wan", 49), num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator().manual_seed(int(os.environ.get("GRAINE", P[n].get("graine", 1)))), output_type="latent").frames; torch.save(z, b)
            t1 = time.time(); print("CALCUL", n, round(t1 - t), "s", tuple(z.shape), flush=True)
            v = vif.decode_video(z.float().permute(0, 2, 1, 3, 4), parallel=False, show_progress_bar=False)[0].permute(0, 2, 3, 1).clamp(0, 1).numpy()
        export_to_video(list(v), str(f), fps=24, quality=9); b.unlink(); print("FILM", n, v.shape, "développement", round(time.time() - t1), "s, total", round(time.time() - t), "s", flush=True)
