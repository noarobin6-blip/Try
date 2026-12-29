"""Envoie la forge sur les cartes graphiques gratuites de Kaggle. python3 studio/forge/nuage.py mesurer | etat <nom> | sortie <nom> <dossier>"""
import base64, io, pathlib, sys, tarfile, urllib.request
ICI = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parent / "blender"))
import kaggle as K

TETE = '''import base64, io, os, subprocess, tarfile, time
t0 = time.time()
def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True); print("$", c[:90], r.returncode, r.stderr[-400:] if r.returncode else "", round(time.time() - t0), "s", flush=True); return r.stdout
print(run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader"), os.cpu_count(), "coeurs")
os.makedirs("/tmp/f", exist_ok=True); tarfile.open(fileobj=io.BytesIO(base64.b64decode("%(paquet)s"))).extractall("/tmp/f")
run("pip install -q uv"); run("uv venv -p 3.13 /tmp/v"); run("uv pip install -p /tmp/v/bin/python -q bpy==5.3.1 scikit-image"); run("apt-get install -y -q libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1 libegl1")
'''
MESURE = '''for n in ("entree", "lune", "portrait"):
    r = subprocess.run(f"cd /tmp/f && GPU=OPTIX CUDA_VISIBLE_DEVICES=0 /tmp/v/bin/python scene.py {n} /kaggle/working/{n}.png 1080 64", shell=True, capture_output=True, text=True)
    print("\\n".join(l for l in (r.stdout + r.stderr).splitlines() if l.startswith(("IMAGE", "GPU", "scène")) or "Error" in l or "rror:" in l)[-1500:], flush=True)
print("total", round(time.time() - t0), "s")
'''


def pousser(nom, corps, heures=1, fichiers=("chair.py", "scene.py")):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w:gz") as t: [t.add(ICI / f, f) for f in fichiers]
    q = K.ApiSaveKernelRequest(); q.slug, q.new_title = f"{K.COMPTE}/{nom}", nom; q.text = TETE % {"paquet": base64.b64encode(b.getvalue()).decode()} + corps
    q.language, q.kernel_type = "python", "script"; q.is_private = q.enable_gpu = q.enable_internet = True; q.machine_shape = "NvidiaTeslaT4"; q.session_timeout_seconds = int(heures * 3600)
    r = K.client().save_kernel(q); print("version", r.version_number, r.url, r.error)


def sortie(nom, dossier):
    q = K.ApiListKernelSessionOutputRequest(); q.user_name, q.kernel_slug = K.COMPTE, nom; r = K.client().list_kernel_session_output(q); print(r.log[-3500:]); d = pathlib.Path(dossier); d.mkdir(parents=True, exist_ok=True)
    for f in r.files: urllib.request.urlretrieve(f.url, d / pathlib.Path(f.file_name).name); print("reçu", f.file_name)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "mesurer": pousser("forge-mesure", MESURE)
    if a[0] == "etat": K.NOM = a[1]; K.etat()
    if a[0] == "sortie": sortie(a[1], a[2])
