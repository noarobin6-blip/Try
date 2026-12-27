"""Lance un script de rendu sur une carte graphique Kaggle (quota gratuit hebdomadaire).

La clé n'est pas dans le code : l'environnement de la session l'ajoute aux requêtes.
    python3 studio/blender/kaggle.py pousser | etat | sortie <dossier>
"""

import pathlib
import sys
import urllib.request

from kagglesdk import KaggleClient
from kagglesdk.kernels.types.kernels_api_service import (
    ApiGetKernelSessionStatusRequest, ApiListKernelSessionOutputRequest, ApiSaveKernelRequest)

ICI = pathlib.Path(__file__).parent
COMPTE, NOM = "noarobin67", "essai-blender"
BLENDER = "https://download.blender.org/release/Blender4.5/blender-4.5.0-linux-x64.tar.xz"

NOYAU = '''import subprocess, time, pathlib
def run(c): return subprocess.run(c, shell=True, capture_output=True, text=True)
t = time.time()
r = run("nvidia-smi --query-gpu=name --format=csv,noheader"); print("GPU:", r.stdout, r.stderr[-300:], flush=True)
r = run("curl -sSfL %(url)s -o /tmp/b.tar.xz && mkdir -p /tmp/blender && tar -xf /tmp/b.tar.xz -C /tmp/blender --strip-components=1")
print("blender installé", r.returncode, r.stderr[-500:], round(time.time() - t), "s", flush=True)
run("apt-get install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6")
pathlib.Path("/tmp/scene.py").write_text(%(scene)r)
r = run("/tmp/blender/blender -b --factory-startup -P /tmp/scene.py -- /kaggle/working/essai.jpg 1080 1920 48 12")
print("\\n".join(l for l in r.stdout.splitlines() if l.startswith(("IMAGE", "rendu")) or "Error" in l))
print("code", r.returncode, r.stderr[-800:])
'''


def client():
    return KaggleClient(api_token="proxy-injected").kernels.kernels_api_client


def pousser():
    q = ApiSaveKernelRequest()
    q.slug, q.new_title = f"{COMPTE}/{NOM}", NOM
    q.text = NOYAU % {"url": BLENDER, "scene": (ICI / "essai.py").read_text()}
    q.language, q.kernel_type = "python", "script"
    q.is_private = q.enable_gpu = q.enable_internet = True
    q.machine_shape = "NvidiaTeslaT4"
    q.session_timeout_seconds = 900
    r = client().save_kernel(q)
    print("version", r.version_number, r.url, r.error)


def etat():
    q = ApiGetKernelSessionStatusRequest()
    q.user_name, q.kernel_slug = COMPTE, NOM
    r = client().get_kernel_session_status(q)
    print(r.status, r.failure_message or "")


def sortie(dossier):
    q = ApiListKernelSessionOutputRequest()
    q.user_name, q.kernel_slug = COMPTE, NOM
    r = client().list_kernel_session_output(q)
    print(r.log[-3000:])
    pathlib.Path(dossier).mkdir(parents=True, exist_ok=True)
    for f in r.files:
        if f.file_name in ("essai.jpg", "essai_011.jpg"):
            urllib.request.urlretrieve(f.url, pathlib.Path(dossier) / f.file_name)
            print("reçu", f.file_name)


NOYAU_HISTOIRE = '''import base64, io, os, subprocess, tarfile, time
def run(c): return subprocess.run(c, shell=True, capture_output=True, text=True)
t = time.time()
r = run("curl -sSfL %(url)s -o /tmp/b.tar.xz && mkdir -p /tmp/blender && tar -xf /tmp/b.tar.xz -C /tmp/blender --strip-components=1")
print("blender", r.returncode, r.stderr[-300:], round(time.time() - t), "s", flush=True)
run("apt-get install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 fonts-dejavu-core")
os.makedirs("/tmp/h", exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode("%(paquet)s"))).extractall("/tmp/h")
cartes = max(1, run("nvidia-smi -L").stdout.count("GPU "))
taches = []
for c in range(cartes):
    vues = ",".join(str(k) for k in range(c, %(nombre)d, cartes))
    taches.append(subprocess.Popen(f"CUDA_VISIBLE_DEVICES={c} GPU=OPTIX /tmp/blender/blender -b --factory-startup -P /tmp/h/plateau.py -- /tmp/h/plan.json /tmp/vues {vues} > /tmp/log{c} 2>&1", shell=True))
for q in taches: q.wait()
for c in range(cartes):
    print("\\n".join(l for l in open(f"/tmp/log{c}").read().splitlines() if l.startswith(("VUE", "GPU")) or "Error" in l or "line" in l)[-3500:])
print(run("tar -cf /kaggle/working/vues.tar -C /tmp vues && ls -la /kaggle/working").stdout, round(time.time() - t), "s")
'''


def histoire(nom):
    """Rend tous les plans d'une histoire ; récupérer ensuite avec `recuperer`."""
    import base64, io, json, tarfile
    plan = ICI.parent.parent / "sorties/histoires" / nom / "plan.json"
    tampon = io.BytesIO()
    with tarfile.open(fileobj=tampon, mode="w:gz") as t:
        for f in (ICI / "plateau.py", ICI / "ville.py", plan):
            t.add(f, f.name)
    q = ApiSaveKernelRequest()
    q.slug, q.new_title = f"{COMPTE}/histoire-{nom}", f"histoire-{nom}"
    q.text = NOYAU_HISTOIRE % {"url": BLENDER, "paquet": base64.b64encode(tampon.getvalue()).decode(), "nombre": len(json.loads(plan.read_text())["vues"])}
    q.language, q.kernel_type = "python", "script"
    q.is_private = q.enable_gpu = q.enable_internet = True
    q.machine_shape = "NvidiaTeslaT4"
    q.session_timeout_seconds = 5 * 3600
    r = client().save_kernel(q)
    print("version", r.version_number, r.url, r.error)


def recuperer(nom, dossier):
    global NOM
    NOM = f"histoire-{nom}"
    etat()
    q = ApiListKernelSessionOutputRequest()
    q.user_name, q.kernel_slug = COMPTE, NOM
    r = client().list_kernel_session_output(q)
    print(r.log[-3000:])
    for f in r.files:
        if f.file_name.endswith("vues.tar"):
            urllib.request.urlretrieve(f.url, pathlib.Path(dossier))
            print("reçu", dossier)


if __name__ == "__main__":
    {"pousser": pousser, "etat": etat, "sortie": lambda: sortie(sys.argv[2]),
     "histoire": lambda: histoire(sys.argv[2]), "recuperer": lambda: recuperer(sys.argv[2], sys.argv[3])}[sys.argv[1]]()
