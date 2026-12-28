#!/usr/bin/env python3
"""Anime des dessins avec Wan 2.2 14B (libre, Apache 2.0) sur les cartes graphiques gratuites de Kaggle.

    python3 studio/kaggle_film.py lancer <nom> images.json dossier [dessin,dessin…]
    python3 studio/kaggle_film.py etat <nom>
    python3 studio/kaggle_film.py recuperer <nom> dossier

Même fichier d'images que studio/animer.py : "geste", et "fin" pour la pose d'arrivée. Quota : 30 h par semaine.
Deux modèles se relaient (gros mouvement puis détails) : un par carte.
"""

import base64
import io
import json
import sys
import urllib.request
from pathlib import Path

from kagglesdk import KaggleClient
from kagglesdk.kernels.types.kernels_api_service import (
    ApiGetKernelSessionStatusRequest, ApiListKernelSessionOutputRequest, ApiSaveKernelRequest)

COMPTE = "noarobin67"
NOYAU = r'''
import base64, gc, io, json, subprocess, sys, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers>=0.36", "transformers", "peft", "gguf", "accelerate", "ftfy", "imageio-ffmpeg"], check=True)
import torch
from PIL import Image
from diffusers import AutoencoderKLWan, FlowMatchEulerDiscreteScheduler, GGUFQuantizationConfig, WanImageToVideoPipeline, WanTransformer3DModel
from diffusers.utils import export_to_video
from huggingface_hub import hf_hub_download
from transformers import AutoTokenizer, UMT5EncoderModel
T0 = time.time()
def dire(*a): print("FILM", round(time.time() - T0), "s", *a, flush=True)
TACHES = json.loads(base64.b64decode("""@TACHES@"""))
BASE, POIDS, VITE = "Wan-AI/Wan2.2-I2V-A14B-Diffusers", "QuantStack/Wan2.2-I2V-A14B-GGUF", "lightx2v/Wan2.2-Lightning"
STYLE = "Anime action film, hand-drawn cel animation, bold ink outlines, flat colors, dynamic fluid motion, dramatic orange street light, consistent character. "
cartes = torch.cuda.device_count(); c0, c1 = "cuda:0", f"cuda:{cartes - 1}"
dire("cartes", cartes, torch.cuda.get_device_name(0))
mots = AutoTokenizer.from_pretrained(BASE, subfolder="tokenizer")
lecteur = UMT5EncoderModel.from_pretrained(BASE, subfolder="text_encoder", torch_dtype=torch.float16, device_map="auto")
sens = {}
with torch.no_grad():
    for t in TACHES:
        e = mots([STYLE + t["geste"]], padding="max_length", max_length=512, truncation=True, return_tensors="pt")
        s = lecteur(e.input_ids.to(c0), e.attention_mask.to(c0)).last_hidden_state.float().cpu()
        s[0, int(e.attention_mask.sum()):] = 0
        sens[t["nom"]] = s
del lecteur; gc.collect(); torch.cuda.empty_cache()
dire("textes lus")
def modele(sorte, sous, carte):
    f = hf_hub_download(POIDS, f"{sorte}Noise/Wan2.2-I2V-A14B-{sorte}Noise-Q4_K_M.gguf")
    m = WanTransformer3DModel.from_single_file(f, quantization_config=GGUFQuantizationConfig(compute_dtype=torch.float16), config=BASE, subfolder=sous, torch_dtype=torch.float16)
    return m.to(carte)
gros, fin = modele("High", "transformer", c0), modele("Low", "transformer_2", c1)
dire("modeles charges")
vae = AutoencoderKLWan.from_pretrained(BASE, subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(BASE, transformer=gros, transformer_2=fin, vae=vae, text_encoder=None, tokenizer=None, torch_dtype=torch.float16)
pipe.scheduler = FlowMatchEulerDiscreteScheduler.from_config(pipe.scheduler.config, shift=5.0, use_dynamic_shifting=False)
D = "Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1/"
pipe.load_lora_weights(VITE, weight_name=D + "high_noise_model.safetensors", adapter_name="vite")
pipe.load_lora_weights(VITE, weight_name=D + "low_noise_model.safetensors", adapter_name="vite2", load_into_transformer_2=True)
pipe.vae.to(c0); pipe.vae.enable_tiling(); pipe.set_progress_bar_config(disable=True)
def vers(carte):  # chaque modele reste sur sa carte, les donnees voyagent
    def f(m, a, k):
        g = lambda x: x.to(carte) if torch.is_tensor(x) else x
        return tuple(map(g, a)), {n: g(x) for n, x in k.items()}
    return f
def retour(m, a, k, s):
    return tuple(x.to(c0) if torch.is_tensor(x) else x for x in s) if isinstance(s, tuple) else s
if c1 != c0:
    pipe.transformer_2.register_forward_pre_hook(vers(c1), with_kwargs=True)
    pipe.transformer_2.register_forward_hook(retour, with_kwargs=True)
dire("pret", [round(torch.cuda.memory_allocated(i) / 1e9, 1) for i in range(cartes)])
ouvrir = lambda s: Image.open(io.BytesIO(base64.b64decode(s))).convert("RGB")
for t in TACHES:
    t1 = time.time()
    try:
        im = ouvrir(t["debut"])
        r = pipe(image=im, last_image=ouvrir(t["fin"]) if t.get("fin") else None, prompt_embeds=sens[t["nom"]].to(c0, torch.float16), width=im.width, height=im.height,
                 num_frames=t["images"], num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator().manual_seed(t["graine"])).frames[0]
        export_to_video(r, f"/kaggle/working/{t['nom']}.mp4", fps=16, quality=9)
        dire(t["nom"], "calcule en", round(time.time() - t1), "s")
    except Exception as e:
        dire("Error", t["nom"], repr(e)[:600]); torch.cuda.empty_cache()
'''


def client():
    return KaggleClient(api_token="proxy-injected").kernels.kernels_api_client


def jpeg(chemin):
    from PIL import Image
    tampon = io.BytesIO()
    Image.open(chemin).convert("RGB").resize((480, 848), Image.LANCZOS).save(tampon, "JPEG", quality=93)
    return base64.b64encode(tampon.getvalue()).decode()


def lancer(nom, images, dossier, choix=None):
    plan, dossier = json.loads(Path(images).read_text())["images"], Path(dossier)
    taches = []
    for n in choix.split(",") if choix else [n for n, d in plan.items() if d.get("geste")]:
        d = plan[n]
        taches.append({"nom": n, "geste": d["geste"], "graine": d.get("graine", 1), "images": d.get("images_gpu", 33), "debut": jpeg(dossier / f"{n}.png"),
                       **({"fin": jpeg(dossier / f"{d['fin']}.png")} if d.get("fin") else {})})
    q = ApiSaveKernelRequest()
    q.slug, q.new_title = f"{COMPTE}/{nom}", nom
    q.text = NOYAU.replace("@TACHES@", base64.b64encode(json.dumps(taches).encode()).decode())
    q.language, q.kernel_type = "python", "script"
    q.is_private = q.enable_gpu = q.enable_internet = True
    q.machine_shape = "NvidiaTeslaT4"
    q.session_timeout_seconds = 5 * 3600
    r = client().save_kernel(q)
    print("version", r.version_number, r.url, r.error, len(q.text) // 1000, "ko")


def etat(nom):
    q = ApiGetKernelSessionStatusRequest()
    q.user_name, q.kernel_slug = COMPTE, nom
    r = client().get_kernel_session_status(q)
    print(r.status, r.failure_message or "")


def recuperer(nom, dossier):
    q = ApiListKernelSessionOutputRequest()
    q.user_name, q.kernel_slug = COMPTE, nom
    r = client().list_kernel_session_output(q)
    try:
        lignes = "".join(x.get("data", "") for x in json.loads(r.log)).splitlines()
    except ValueError:
        lignes = r.log.splitlines()
    print("\n".join(x for x in lignes if x.startswith("FILM") or "Error" in x)[-4000:])
    Path(dossier).mkdir(parents=True, exist_ok=True)
    for f in r.files:
        if f.file_name.endswith(".mp4"):
            urllib.request.urlretrieve(f.url, Path(dossier) / f.file_name)
            print("reçu", f.file_name)


if __name__ == "__main__":
    {"lancer": lancer, "etat": etat, "recuperer": recuperer}[sys.argv[1]](*sys.argv[2:])
