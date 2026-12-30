#!/usr/bin/env python3
"""Histoires en couches : prépare les plans, puis assemble l'image, les sous-titres et le son.

    python3 studio/assembler.py preparer couleurs
    python3 studio/blender/plateau.py sorties/histoires/couleurs/plan.json sorties/histoires/couleurs/vues
    python3 studio/assembler.py monter couleurs
"""

import difflib
import hashlib
import os
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE / "studio"), str(RACINE / "studio" / "blender")]
import bande  # noqa: E402
import decoupage  # noqa: E402
import voix_qwen  # noqa: E402

SR, IPS, W, H = bande.SR, 30, 1080, 1920
VITESSE = {"compteur": 1.0, "gaston": 1.12, "lili": 1.0, "raconteur": 1.12, "raconteur2": 1.12, "conteur": 1.14, "papi": 1.0, "odette": 1.0, "victor": 1.05, "lulu": 1.0, "maman": 1.0, "garcon": 1.05, "fille": 1.05}
CACHE_VUES = RACINE / "sorties/cache_vues"
MONTEURS = 3  # morceaux montés en parallèle
# climat musical à partir de chaque réplique
CLIMATS = {"treize": [(0, "danger"), (1, "vif"), (2, "danger"), (4, "vide"), (5, "danger"), (6, "vif"), (8, "enquete"), (12, "enquete"), (13, "tension"), (15, "vide"),
                      (16, "tendre"), (17, "tension"), (18, "vide"), (19, "danger"), (20, "tension"), (22, "vide"), (23, "tension"), (24, "vide"), (25, "tendre"), (26, "triomphe"), (27, "vide")],  # silence avant la dernière phrase
           "gomme": [(0, "danger"), (1, "vif"), (4, "danger"), (6, "vif"), (8, "enquete"), (13, "tension"), (14, "vide"), (17, "tendre"), (18, "tension"),
                     (22, "vide"), (24, "triomphe"), (25, "tendre"), (26, "enquete"), (28, "tendre"), (31, "vif"), (32, "triomphe"), (34, "fin")]}


# musiques composées (studio/composer.py) : morceau à partir de chaque réplique, "" = silence
MUSIQUES = {"ombre": [(0, "chrono"), (3, "filature"), (7, "chrono"), (9, ""), (10, "filature"), (11, ""), (13, "chrono"), (16, ""), (17, "ciel"), (18, ""), (19, "chrono")],
            "geant": [(0, "menace"), (3, "nuit"), (6, "menace"), (10, "nuit"), (11, "menace"), (15, ""), (16, "nuit"), (17, ""), (18, "menace"), (19, ""), (21, "coeur"), (27, "nuit")]}


def bande_composee(nom, repliques, fin):
    """Enchaîne les morceaux en fondus ; chacun reprend là où il s'était arrêté."""
    n, y, places = int(fin * SR), np.zeros(int(fin * SR) + SR), {}
    bornes = [(repliques[i]["debut"], m) for i, m in MUSIQUES[nom]] + [(fin, "")]
    for (t0, m), (t1, _) in zip(bornes, bornes[1:]):
        if not m:
            continue
        x = lire(RACINE / f"sorties/histoires/{nom}/musique/{m}.wav").astype(np.float64)
        x *= 0.17 / (np.sqrt((x ** 2).mean()) + 1e-9)
        fondu = int(0.35 * SR)
        long = int((t1 - t0) * SR) + fondu
        depart = places.get(m, 0)
        bout = np.take(x, np.arange(depart, depart + long), mode="wrap")
        places[m] = depart + long
        bout[:fondu] *= np.linspace(0 if t0 > 0 else 0.7, 1, fondu)
        bout[-fondu:] *= np.linspace(1, 0, fondu)
        bande.poser(y, bout, t0)
    y = np.tanh(1.1 * y[:n])
    y[-SR:] *= np.linspace(1, 0.2, SR)
    return y


def cle_vue(v):
    """Empreinte de ce qui change l'image : deux plans identiques partagent le même rendu, d'une vidéo à l'autre."""
    utile = {k: v[k] for k in ("set", "ciel", "cam", "acteurs", "objets", "nette", "ouv", "rempl", "eteint") if k in v}
    return hashlib.sha1(json.dumps(utile, sort_keys=True).encode()).hexdigest()[:14]


SONS = {  # n° de réplique : bruitages (nom, position 0-1 dans la réplique, gain)
    "ombre": {0: [("boum", 0, .9)], 1: [("souffle", .1, 1), ("boum", .55, .8)], 2: [("boum", .5, .4), ("souffle", .7, .9)], 3: [("metal", .88, 1), ("boum", .9, 1)], 4: [("souffle", .2, .6), ("jeu", .78, .9)],
              5: [("coeur", .3, .9)], 6: [("souffle", .1, .9)], 7: [("souffle", .5, .9)], 8: [("souffle", .1, .8), ("boum", .7, 1)], 10: [("metal", .5, .6)], 11: [("toc", .8, .9), ("toc", 1.0, .7)],
              13: [("grondement", .2, 1), ("boum", .3, .8), ("metal", .7, .6)], 14: [("coeur", 0, 1), ("montee", .3, .9)],  # au-delà de 1 : pendant l'action muette
              17: [("coeur", .7, .8)], 18: [("boum", 0, 1), ("grondement", 0, .7)], 19: [("eclat", 0, .4), ("souffle", .4, 1), ("boum", .9, .9)]},
    "geant": {0: [("grondement", 0, .9), ("boum", 0, 1), ("boum", .62, .9)], 1: [("souffle", 0, .6)], 2: [("boum", .1, .7), ("boum", .5, 1), ("grondement", .45, .8)], 3: [("souffle", 0, .7)],
              4: [("toc", 0, .6), ("souffle", .15, 1)], 5: [("montee", .2, .8), ("boum", .9, .9)], 6: [("cloche", 0, .9)], 7: [("souffle", 0, .7), ("souffle", .5, .6)], 8: [("jeu", .7, 1)], 10: [("eclat", .62, .9)],
              11: [("cloche", 0, 1), ("boum", .6, 1), ("grondement", .5, 1)], 12: [("boum", k, .7) for k in (.45, .55, .65, .75, .85, .95)], 13: [("boum", .02, .9), ("coeur", .45, .9)], 14: [("coeur", .1, 1)],
              15: [("boum", 0, 1), ("grondement", 0, .7)], 16: [("eclat", 0, .7), ("boum", .5, .5), ("boum", .8, .35)], 17: [("souffle", .5, 1), ("eternuement", .95, 1)], 18: [("boum", .05, .9), ("boum", .2, 1), ("montee", .4, .9)],
              19: [("boum", 0, 1), ("grondement", 0, 1)], 20: [("coeur", 0, 1), ("coeur", .5, 1)], 24: [("eclat", .5, .5)], 25: [("souffle", .4, .8)], 26: [("eclat", .4, .7)], 27: [("souffle", 0, .7), ("boum", .97, .8)]},
    "treize": {0: [("grondement", 0, .9), ("boum", 0, 1), ("boum", .62, .8)], 1: [("souffle", 0, .7), ("montee", .5, .8)], 2: [("cloche", .1, 1), ("boum", .52, 1), ("grondement", .5, 1)],
               3: [("boum", .02, .7), ("boum", .72, .6), ("boum", .82, .7), ("boum", .92, .9)], 4: [("grondement", 0, 1), ("boum", 0, 1)], 5: [("gommage", .15, .5), ("coeur", .7, .8)],
               6: [("souffle", 0, .7)], 7: [("toc", .1, .6), ("montee", .45, .8), ("boum", .8, .8)], 8: [("souffle", 0, .8), ("jeu", .75, 1)], 10: [("verre", .45, .8)], 11: [("souffle", 0, .8), ("boum", .5, .8)],
               12: [("souffle", 0, .7), ("souffle", .35, .7), ("souffle", .65, .7)], 13: [("coeur", .3, .8)], 14: [("montee", .3, 1)], 15: [("boum", 0, 1), ("coeur", .3, 1)], 16: [("eclat", .12, .5), ("souffle", .75, .8)],
               17: [("toc", .12, .6), ("souffle", .2, 1), ("coeur", .55, .6)], 19: [("cloche", 0, 1), ("boum", .75, 1)], 20: [("boum", k, .7) for k in (.45, .55, .65, .75, .85, .95)], 21: [("boum", .02, .9), ("coeur", .45, .9)],
               22: [("coeur", 0, 1)], 23: [("grondement", 0, .8), ("montee", .5, .8)], 24: [("boum", 0, 1), ("grondement", 0, .8)], 25: [("eclat", .2, .7)], 26: [("eclat", 0, .8)], 27: [("souffle", 0, .7), ("montee", .45, 1), ("boum", .97, 1)]},
    "gomme": {0: [("grondement", 0, 1), ("boum", 0, 1), ("boum", .42, .9), ("coeur", .75, .8)], 1: [("eclat", .55, .8)], 2: [("eclat", .5, .9)], 3: [("montee", .05, .7), ("jeu", .55, 1)],
              4: [("grondement", 0, .9), ("boum", .02, .9), ("gommage", .4, 1), ("gommage", .72, 1)], 5: [("souffle", .02, .8)], 6: [("souffle", 0, .8), ("eclat", .7, .6)],
              8: [("montee", .1, .9), ("boum", .84, 1)], 10: [("boum", .3, .8), ("jeu", .55, 1)], 11: [("souffle", 0, .8)], 12: [("souffle", .25, .8), ("boum", .72, .8)],
              13: [("souffle", 0, .8), ("coeur", .3, .8)], 14: [("toc", 0, .9)], 16: [("boum", 0, 1), ("coeur", .3, .9)], 17: [("eclat", .3, .5)], 18: [("grondement", .1, 1), ("boum", .5, 1)],
              19: [("toc", .62, 1)], 21: [("grondement", 0, 1), ("boum", .33, .8), ("boum", .6, .9), ("boum", .88, 1)], 24: [("eclat", .05, 1), ("boum", .5, 1)], 25: [("eclat", .55, .8)],
              26: [("souffle", 0, .7)], 28: [("eclat", 0, .4)], 30: [("eclat", .55, .7)], 31: [("souffle", .3, .7), ("souffle", .55, .7), ("souffle", .8, .8)],
              32: [("montee", 0, .9), ("eclat", .55, 1)], 33: [("boum", 0, .9), ("grondement", .3, .9)], 34: [("coeur", .3, .6)]},
    "couleurs": {0: [("boum", 0, .7)], 1: [("montee", .2, .8)], 2: [("eclat", .05, .8)], 7: [("boum", .45, .8)], 9: [("coeur", .1, .7)],
                 10: [("souffle", 0, .8)], 11: [("toc", .02, .9)], 13: [("coeur", 0, .9)], 14: [("boum", .42, .8)], 22: [("eclat", .3, .8)], 16: [("toc", .5, 1)], 20: [("eclat", .1, 1)],
                 21: [("toc", .55, .8)], 26: [("montee", 0, .9), ("eclat", .55, 1)], 27: [("boum", 0, .8), ("eclat", .02, 1), ("souffle", .1, 1)]},
    "pardon": {0: [("boum", 0, .6), ("cling", .82, .8)], 1: [("cling", .42, 1)], 4: [("cling", .86, 1)], 5: [("cling", .84, 1)], 8: [("cling", .8, .8)],
               9: [("boum", .05, .8)], 11: [("coeur", .5, .5)], 12: [("eclat", .75, .8)], 15: [("boum", .75, .9)], 16: [("souffle", 0, .7), ("souffle", .3, .7), ("souffle", .6, .8)],
               17: [("boum", 0, 1)], 21: [("cling", 0, 1)], 22: [("cling", .2, 1), ("cling", .5, 1), ("cling", .85, 1)], 24: [("souffle", .85, .8)],
               26: [("cling", 0, 1)], 27: [("eclat", .3, .8)]},
    "chaise": {0: [("boum", 0, .8)], 2: [("coeur", .35, .8)], 4: [("verre", .45, 1), ("boum", .8, .6)], 7: [("montee", .55, .9), ("boum", .93, .9)],
               8: [("montee", .4, .9)], 9: [("boum", 0, 1)], 14: [("coeur", .5, .8)], 15: [("montee", .1, 1)], 16: [("boum", 0, .9)], 19: [("boum", .02, .8)],
               22: [("metal", .42, 1), ("metal", .62, 1), ("metal", .85, 1)], 23: [("coeur", .3, .9)], 25: [("coupure", .35, 1)], 26: [("eclat", .55, 1)],
               28: [("coeur", .3, .7)], 29: [("boum", .1, 1)]},
}


def lire(chemin, filtres=""):
    with tempfile.NamedTemporaryFile(suffix=".f32") as t:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(chemin), *(["-af", filtres] if filtres else []),
                        "-ar", str(SR), "-ac", "1", "-f", "f32le", t.name], check=True)
        return np.fromfile(t.name, np.float32)


def decoupe(texte):
    """Mots affichés : la ponctuation isolée (« ? », « ! ») reste collée au mot qui la précède."""
    return re.sub(r"\s+([?!:;»])", "\u00a0\\1", texte).split(" ")


NOMBRES = "zero un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize".split()


def nu(mot):
    if mot.strip(" .,!?:").isdigit() and int(mot.strip(" .,!?:")) < len(NOMBRES):  # la reconnaissance écrit « 13 » pour « treize »
        return NOMBRES[int(mot.strip(" .,!?:"))]
    m = unicodedata.normalize("NFD", mot.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in m if unicodedata.category(c) != "Mn"))


SERRE = ""  # film nerveux : filtre qui raccourcit les respirations à l'intérieur des phrases


def replique(modele, s):
    """Son nettoyé, et instant de chaque mot (reconnu par Whisper, recalé sur le texte)."""
    source = voix_qwen.cle(s["voix"], s["texte"])
    coupe = "silenceremove=start_periods=1:start_threshold=-46dB"
    if "jeu" in s:  # voix jouée : on garde les respirations et le relief (volume corrigé à moitié seulement), timbre réchauffé
        x = lire(source, f"{coupe.replace('46', '50')},areverse,{coupe.replace('46', '50')},areverse,atempo={VITESSE.get(s['voix'], 1.0)},highpass=f=55,equalizer=f=190:t=q:w=1:g=2.5,"
                         "equalizer=f=2900:t=q:w=1.2:g=1.5,acompressor=threshold=0.18:ratio=2:attack=12:release=180:makeup=1")
        fort = np.sqrt((x[abs(x) > .02] ** 2).mean()) if (abs(x) > .02).any() else .1
        x = x * (.13 / fort) ** .65; x = np.tanh(x * 1.1) / 1.1
    else:
        x = lire(source, f"{coupe},areverse,{coupe},areverse,{SERRE}atempo={VITESSE.get(s['voix'], 1.0)},highpass=f=70,"
                         "acompressor=threshold=0.12:ratio=2.6:attack=8:release=120:makeup=1.6,loudnorm=I=-16:TP=-2")
    mots = decoupe(s["texte"])
    duree = x.size / SR
    y = np.interp(np.arange(0, x.size, SR / 16000), np.arange(x.size), x).astype(np.float32)
    segments, _ = modele.transcribe(y, language="fr", word_timestamps=True, beam_size=3)
    entendus = [(nu(w.word), w.start, w.end) for g in segments for w in g.words if nu(w.word)]
    poids = np.cumsum([0] + [len(m) + 2.5 for m in mots])
    debuts = poids[:-1] / poids[-1] * duree
    # alignement lettre à lettre : insensible aux apostrophes et aux petites fautes d'écoute
    attendu = [(c, i) for i, m in enumerate(mots) for c in nu(m)]
    entendu = [(c, d + (f - d) * k / len(m)) for m, d, f in entendus for k, c in enumerate(m)]
    accord = difflib.SequenceMatcher(None, [c for c, _ in attendu], [c for c, _ in entendu], autojunk=False)
    premiers = {}
    for bloc in accord.get_matching_blocks():
        for k in range(bloc.size if bloc.size > 1 else 0):
            premiers.setdefault(attendu[bloc.a + k][1], entendu[bloc.b + k][1])
    if premiers:
        ix, tx = zip(*([(-0.01, 0.0)] + sorted(premiers.items()) + [(len(mots), duree)]))
        debuts = np.maximum.accumulate(np.interp(np.arange(len(mots)), ix, tx))
    return x, [float(d) for d in debuts], accord.ratio(), " ".join(e[0] for e in entendus)


def controler(nom, seuil=0.84):
    """Efface les répliques que la reconnaissance vocale ne retrouve pas : elles seront redites."""
    from faster_whisper import WhisperModel
    modele = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    refaire = 0
    for i, s in enumerate(json.loads((RACINE / f"histoires/{nom}.json").read_text())["scenes"]):
        x, _, accord, entendu = replique(modele, s)
        attendu = sum(len(m) + 1 for m in decoupe(s["texte"])) / 14.5
        if accord < seuil or x.size / SR > 2.4 * attendu + 1.6:
            print(f"à redire {nom} {i} accord {accord:.2f} {x.size / SR:.1f} s : {s['texte']!r} -> {entendu!r}", flush=True)
            voix_qwen.cle(s["voix"], s["texte"]).unlink()
            refaire += 1
    raise SystemExit(refaire and 3)


def manquants(nom):
    """Liste les plans jamais rendus ; les mouvements sont calculés sur 2,2 s puis étirés à la durée parlée."""
    CACHE_VUES.mkdir(parents=True, exist_ok=True)
    vues = {cle_vue(v): v for plans in decoupage.HISTOIRES[nom]() for v in plans}
    reste = [{**v, "cle": c, "duree": 2.2} for c, v in vues.items() if not (CACHE_VUES / f"{c}.json").exists()]
    (RACINE / f"sorties/rendu-{nom}.json").write_text(json.dumps({"vues": reste}))
    print(len(reste))


def preparer(nom):
    from faster_whisper import WhisperModel
    modele = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    h = json.loads((RACINE / f"histoires/{nom}.json").read_text())
    dossier = RACINE / "sorties/histoires" / nom
    dossier.mkdir(parents=True, exist_ok=True)
    vues, repliques, t, sons = [], [], 0.0, []
    for i, (s, plans) in enumerate(zip(h["scenes"], decoupage.HISTOIRES[nom](), strict=True)):
        x, debuts, accord, entendu = replique(modele, s)
        if accord < 0.84:
            print(f"  à vérifier, réplique {i} ({accord:.2f}) : {s['texte']!r} entendu {entendu!r}", flush=True)
        pause = sum(p.get("pause", 0) for p in plans)
        duree = x.size / SR + (0.1 if h["ambiance"] == "rythme" else 0.2) + pause + h.get("respiration", 0)
        total = sum(p["part"] for p in plans)
        u = t
        for p in plans:
            d = duree * p["part"] / total
            vues.append({**p, "debut": u, "duree": d, "replique": i, **({} if "img" in p else {"cle": cle_vue(p)})})
            u += d
        repliques.append({"debut": t, "duree": duree, "voix": x.size / SR, "mots": decoupe(s["texte"]), "instants": debuts})
        sons.append(x)
        t += duree
    fin = t + 0.35
    vues[-1]["duree"] += 0.35
    voix, effets = np.zeros(int(fin * SR) + SR), np.zeros(int(fin * SR) + SR)
    for i, (x, q) in enumerate(zip(sons, repliques)):
        bande.poser(voix, x, q["debut"] + 0.04)
        for nom_s, place, gain in SONS[nom].get(i, []):
            bande.poser(effets, bande.bruit(nom_s), q["debut"] + place * q["voix"], gain * 0.55)
    dessins = RACINE / f"histoires/{nom}_images.json"
    if dessins.exists():  # un mouvement qui va jusqu'à une pose dessinée doit l'atteindre, même dans un plan court
        poses = json.loads(dessins.read_text())["images"]
        for v in vues:
            if poses.get(v.get("img"), {}).get("fin"):
                v["fx"] = {**v.get("fx", {}), "tout": 1}
    for v in vues:  # bruitages accrochés à un plan
        for nom_s, gain in v.get("fx", {}).get("son", []):
            bande.poser(effets, bande.bruit(nom_s), v["debut"], gain * 0.55)
    n = int(fin * SR)
    voix, effets = voix[:n], bande.reverb(effets[:n], 1.6, 0.16)
    if nom in MUSIQUES:
        musique = 1.5 * bande_composee(nom, repliques, fin)
    elif nom in CLIMATS:
        musique = 1.25 * bande.musique_rythmee([(repliques[i]["debut"], c) for i, c in CLIMATS[nom]], fin)[:n]
    else:
        musique = bande.musique(h["ambiance"], fin)[:n]
    fenetre = np.ones(4410) / 4410
    presence = np.clip(np.sqrt(np.convolve(voix ** 2, fenetre, "same")) * 9, 0, 1)
    presence = np.convolve(presence, np.ones(8820) / 8820, "same")
    mixage = voix + effets + musique * (0.30 - 0.17 * presence)
    (mixage / max(1.0, np.abs(mixage).max())).astype(np.float32).tofile(dossier / "son.f32")
    (dossier / "plan.json").write_text(json.dumps({"titre": h["titre"], "accroche": h["accroche"], "accroche_y": h.get("accroche_y", 190), "neige": h.get("neige", True), "chrono": h.get("chrono", []), "chrono_fin": h.get("chrono_fin"), "pluie": h.get("pluie", []), "duree": fin, "vues": vues, "repliques": repliques}))
    print(f"{nom} : {fin:.1f} s, {len(vues)} plans, {fin / len(vues):.1f} s par plan", flush=True)


# ---------------------------------------------------------------- image
def monter_morceau(nom, morceau):
    import cv2
    cv2.setNumThreads(2)
    from PIL import Image, ImageDraw, ImageFont
    dossier = RACINE / "sorties/histoires" / nom
    plan = json.loads((dossier / "plan.json").read_text())
    noir = subprocess.run(["fc-match", "-f", "%{file}", "Inter:weight=210"], capture_output=True, text=True, check=True).stdout
    vignette = np.hypot((np.mgrid[0:H, 0:W][1] / W - .5) * 1.0, (np.mgrid[0:H, 0:W][0] / H - .5) * 1.05)
    vignette = (1 - 0.42 * np.clip(vignette - 0.36, 0, 1) ** 1.3 * 2)[..., None].astype(np.float32)
    grains = np.random.default_rng(3)
    poussiere = grains.uniform(0, 1, (46, 5))

    @lru_cache(maxsize=4)
    def fond(i):
        im = cv2.imread(str(CACHE_VUES / f"{cles[i]}.png")).astype(np.float32) / 255
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
        clair = np.clip(im - 0.72, 0, 1)
        halo = cv2.GaussianBlur(cv2.resize(clair, (W // 4, H // 4)), (0, 0), 16) + 0.6 * cv2.GaussianBlur(cv2.resize(clair, (W // 4, H // 4)), (0, 0), 5)
        return np.clip(im + 0.6 * cv2.resize(halo, (W, H)), 0, 1)

    @lru_cache(maxsize=40)
    def perso(i, k):
        im = cv2.imread(str(CACHE_VUES / f"{cles[i]}_{k:02d}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        im[..., :3] *= im[..., 3:]
        x0, y0, x1, y1 = infos[i]["cadre"]
        gx, gy = round(x0 * W), round((1 - y1) * H)
        l, h = min(W - gx, round(x1 * W) - gx), min(H - gy, round((1 - y0) * H) - gy)
        plein = np.zeros((H, W, 4), np.float32)
        plein[gy: gy + h, gx: gx + l] = np.clip(cv2.resize(im, (l, h), interpolation=cv2.INTER_CUBIC), 0, 1)
        return plein

    @lru_cache(maxsize=4)
    def relief(i):
        """Écart de proximité au sujet : 0 = même distance que lui, négatif = plus loin."""
        z = cv2.imread(str(CACHE_VUES / f"{cles[i]}_z.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
        z = cv2.GaussianBlur(cv2.dilate(z, np.ones((5, 5))), (0, 0), 1.6)
        return np.clip(cv2.resize(z, (W, H)) * infos[i]["distance"] - 1, -1, 1.2)

    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    infos = [json.loads((CACHE_VUES / f"{v['cle']}.json").read_text()) for v in plan["vues"]]
    cles = [v["cle"] for v in plan["vues"]]

    @lru_cache(maxsize=400)
    def etiquette(mots, actif, taille=96):
        police = ImageFont.truetype(noir, taille)
        texte = " ".join(mots)
        while police.getlength(texte) > 930:
            taille -= 4
            police = ImageFont.truetype(noir, taille)
        im = Image.new("RGBA", (W, 220))
        d = ImageDraw.Draw(im)
        x = (W - police.getlength(texte)) / 2
        for q, m in enumerate(mots):
            d.text((x, 116), m, font=police, anchor="ls" if False else "lm", fill="#ffd93d" if q == actif else "white", stroke_width=11, stroke_fill="#0d0812")
            x += police.getlength(m + " ")
        a = np.asarray(im).astype(np.float32) / 255
        return a[..., [2, 1, 0]] * a[..., 3:], a[..., 3:]

    @lru_cache(maxsize=60)
    def accroche(cran):
        im = Image.new("RGBA", (W, 420))
        d = ImageDraw.Draw(im)
        for q, ligne in enumerate(plan["accroche"]):
            taille = 128
            while ImageFont.truetype(noir, taille).getlength(ligne) > 940:
                taille -= 3
            police = ImageFont.truetype(noir, max(8, int(taille * (1 + 0.16 * (1 - cran / 6)))))
            d.text((W / 2, 110 + q * 150), ligne, font=police, anchor="mm", fill="#ffd93d" if q else "white", stroke_width=14, stroke_fill="#c21552" if not q else "#0d0812")
        a = np.asarray(im).astype(np.float32) / 255
        return a[..., [2, 1, 0]] * a[..., 3:], a[..., 3:]

    TEINTES = np.float32([[60, 80, 255], [40, 170, 255], [60, 225, 255], [110, 220, 90], [255, 160, 60], [235, 90, 200]]) / 255

    def eclats(im, nature, centre, tv, duree, graine):
        """Fragments de couleur lumineux : ils quittent le personnage, lui reviennent, ou pleuvent."""
        h = np.random.default_rng(graine)
        nb = 110 if nature == "fete" else 80
        naissance, vie = h.uniform(-0.3, max(0.4, duree - 0.4), nb), h.uniform(0.9, 1.7, nb)
        angle, vitesse, taille = h.uniform(0, 2 * np.pi, nb), h.uniform(0.4, 1, nb), h.uniform(5, 15, nb)
        calque = np.zeros((H // 2, W // 2, 3), np.float32)
        for q in range(nb):
            e = (tv - naissance[q]) / vie[q]
            if not 0 <= e <= 1:
                continue
            if nature == "fete":
                x = (0.5 + 0.62 * np.cos(angle[q])) * W + 26 * np.sin(tv * 3 + q)
                y = (-0.05 + 1.1 * e * vitesse[q]) * H
                force = min(1, 4 * (1 - e))
            else:
                a = e if nature == "petales" else 1 - e
                mains = isinstance(centre[0], list)
                cx, cy = centre[q % 2] if mains else centre
                ouvre = 0.035 if mains else 0.10
                x = cx * W + np.cos(angle[q]) * (ouvre + 0.34 * a * vitesse[q]) * W + 40 * a * np.sin(e * 6 + q)
                y = cy * H + np.sin(angle[q]) * ouvre * 0.5 * H - a ** 1.2 * 0.52 * vitesse[q] * H
                force = np.sin(np.pi * min(1, e * 1.02)) ** 0.7
            r_ = taille[q] / 2
            tour = e * 9 + q
            coins = np.float32([[-1, -0.55], [1, -0.55], [1, 0.55], [-1, 0.55]]) * r_ * np.float32([1, abs(np.cos(tour * 0.8)) * 0.8 + 0.2])
            c_, s_ = np.cos(tour), np.sin(tour)
            pts = coins @ np.float32([[c_, s_], [-s_, c_]]) + np.float32([x / 2, y / 2])
            cv2.fillConvexPoly(calque, (pts * 16).astype(np.int32), tuple(float(b) for b in TEINTES[q % 6] * force), cv2.LINE_8, 4)
        halo = cv2.GaussianBlur(calque, (0, 0), 7) * 1.5 + cv2.GaussianBlur(calque, (0, 0), 22) * 1.3
        net = cv2.resize(calque, (W, H))
        masque = np.clip(net.max(axis=2, keepdims=True) * 1.6, 0, 1)
        im[:] = im * (1 - masque) + net * masque + cv2.resize(halo, (W, H))

    def coller(im, calque, y):
        c, a = calque
        im[y: y + c.shape[0]] = im[y: y + c.shape[0]] * (1 - a) + c

    def paquets(mots):
        sortie, courant = [], []
        for m in mots:
            courant.append(m)
            if len(courant) == 3 or len(" ".join(courant)) > 13 or m[-1] in ".!?:,":
                sortie.append(courant)
                courant = []
        return sortie + ([courant] if courant else [])

    ffmpeg = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(IPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", str(dossier / f"morceau{morceau}.mp4")], stdin=subprocess.PIPE)

    @lru_cache(maxsize=8)
    def pancarte(lignes, cran):
        im = Image.new("RGBA", (W, 560))
        d = ImageDraw.Draw(im)
        for q, ligne in enumerate(lignes):
            police = ImageFont.truetype(noir, int((230 if q == 0 else 170) * (1 + 0.5 * (1 - cran / 5))))
            d.text((W / 2, 150 + q * 210), ligne, font=police, anchor="mm", fill="#ff4d4d" if q == 0 else "#ffd93d", stroke_width=18, stroke_fill="#0d0812")
        a = np.asarray(im).astype(np.float32) / 255
        return a[..., [2, 1, 0]] * a[..., 3:], a[..., 3:]

    v, q, total = 0, 0, int(plan["duree"] * IPS)
    for n in range(total * morceau // MONTEURS, total * (morceau + 1) // MONTEURS):
        t = n / IPS
        while v + 1 < len(plan["vues"]) and t >= plan["vues"][v + 1]["debut"]:
            v += 1
        while q + 1 < len(plan["repliques"]) and t >= plan["repliques"][q + 1]["debut"]:
            q += 1
        vue, info = plan["vues"][v], infos[v]
        tv = t - vue["debut"]
        u = min(1, tv / vue["duree"])
        sens = {"avant": u, "arriere": 1 - u, "fixe": 0.3}[vue["mv"]]
        elan = 0.028 * max(0, 1 - tv / 0.16) ** 2  # petit à-coup à chaque coupe
        zp = 1.035 + 0.075 * sens + elan
        fx = vue.get("fx", {})
        choc = fx.get("secousse", 0) * (np.exp(-tv * 2.6) + 0.12)
        ox = 3 * np.sin(t * 1.1) + choc * np.sin(t * 47)
        oy = 4 * np.sin(t * 0.83 + 1) + choc * np.sin(t * 59 + 1)

        def bouger(im, z, dx, dy):
            m = np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H * 0.52 * (1 - z) + dy]])
            return cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if im.shape[2] == 3 else cv2.BORDER_CONSTANT)

        # travelling réel : chaque point du décor glisse selon sa distance
        cote = (1 if v % 2 else -1) * (0 if vue["mv"] == "fixe" else 1)
        glisse, pousse = cote * 58 * (u - 0.5), 0.072 * (sens - 0.35)
        rel = relief(v)
        ech = 1 / (zp * (1 + pousse * rel * 0.9))
        mx = (gx - W / 2 - ox) * ech + W / 2 - glisse * rel
        my = (gy - H * 0.52 - oy) * ech + H * 0.52
        im = cv2.remap(fond(v), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        if "gris" in fx or "onde" in fx:  # la ville perd ou retrouve ses couleurs
            terne = im.mean(axis=2, keepdims=True) * np.float32([1.03, 0.98, 0.95]) * 0.86
            if "onde" in fx:
                cx, cy, t0, t1 = fx["onde"]
                d = np.hypot(gx - cx * W, (gy - cy * H)) / H
                rayon = 1.5 * np.clip((u - t0) / (t1 - t0), 0, 1) ** 1.4
                bord = (d - rayon)[..., None]
                part_grise = np.clip(bord / 0.05 + 0.5, 0, 1)
                anneau = np.exp(-(bord / 0.035) ** 2) * (0 < rayon < 1.45)
            else:
                g = fx["gris"]
                part_grise = g if not isinstance(g, list) else g[0] + (g[1] - g[0]) * min(1, u * 1.3)
                anneau = 0
            im = im * (1 - part_grise) + terne * part_grise + anneau * np.float32([0.35, 0.7, 1.0]) * 0.8
        if info["n"]:
            k = int(tv * info["cadence"])
            k = k % info["n"] if info["boucle"] else min(int(u * info["n"]), info["n"] - 1)
            p = bouger(perso(v, k), zp, ox, oy)
            for mx_, my_ in fx.get("mains", []):  # les mains grisent en premier
                d = np.hypot(gx - mx_ * W, gy - my_ * H) / W
                g = (np.clip((0.125 - d) / 0.03, 0, 1) * np.clip(u * 2.2, 0, 1))[..., None]
                p[..., :3] = p[..., :3] * (1 - g) + p[..., :3].mean(axis=2, keepdims=True) * np.float32([0.98, 0.94, 0.92]) * 0.8 * g
            if "efface" in fx:  # la gomme frotte de haut en bas : le personnage disparaît en miettes
                h0, h1 = fx["efface"]
                front = (h0 + (h1 - h0) * np.clip((u - 0.12) / 0.75, 0, 1)) * H + 46 * np.sin(gx / 62 + t * 24) + 22 * np.sin(gx / 19)
                p = p * np.clip((gy - front) / 14, 0, 1)[..., None]
                bord = np.exp(-((gy - front) / 34) ** 2)[..., None] * (cv2.GaussianBlur(p[..., 3], (0, 0), 30)[..., None] > 0.03)
                im = im + bord * np.float32([0.8, 0.55, 1.0]) * 0.9
            if "aura" in fx:
                petit = cv2.resize(p[..., 3], (W // 8, H // 8))
                flamme = sum(cv2.warpAffine(petit, np.float32([[1 + 0.05 * e_, 0, -0.05 * e_ * W / 16 + 2.4 * np.sin(t * 9 + e_ * 1.7)], [0, 1 + 0.05 * e_, -6.5 * e_]]), (W // 8, H // 8)) for e_ in range(1, 7)) / 4
                flamme = cv2.resize(cv2.GaussianBlur(np.clip(flamme, 0, 1.2), (0, 0), 4), (W, H))[..., None] * (0.85 + 0.15 * np.sin(t * 31))
                im = im + flamme * np.float32(fx["aura"][::-1]) * 0.85
            im = im * (1 - p[..., 3:]) + p[..., :3]
        for nature in ("petales", "retour", "fete"):
            if nature in fx:
                eclats(im, nature, fx[nature], tv, vue["duree"], v)
        if "rayons" in fx:
            petit = np.clip(cv2.resize(im, (W // 6, H // 6), interpolation=cv2.INTER_AREA) - 0.62, 0, 1)
            somme = petit.copy()
            for ecart in range(1, 9):
                z = 1 + 0.055 * ecart
                m = np.float32([[z, 0, W / 12 * (1 - z)], [0, z, H * 0.05 * (1 - z)]])
                somme += cv2.warpAffine(petit, m, (W // 6, H // 6)) * (1 - ecart / 9)
            im = im + 0.065 * cv2.resize(cv2.GaussianBlur(somme, (0, 0), 2), (W, H))
        for x0, y0, r0, v0, ph in poussiere:
            y = (y0 - t * (0.008 + 0.02 * v0)) % 1
            x = (x0 + 0.02 * np.sin(t * 0.7 + ph * 9)) % 1
            c = (int(x * W), int(y * H))
            force = 0.10 + 0.13 * np.sin(t * 1.3 + ph * 20) ** 2
            r = int(2 + 5 * r0)
            zone = im[max(0, c[1] - r * 3): c[1] + r * 3, max(0, c[0] - r * 3): c[0] + r * 3]
            if zone.size:
                yy, xx = np.ogrid[: zone.shape[0], : zone.shape[1]]
                zone += (force * np.exp(-((yy - zone.shape[0] / 2) ** 2 + (xx - zone.shape[1] / 2) ** 2) / (r * r * 1.1)))[..., None] * np.float32([0.7, 0.88, 1])
        if v and v % 3 == 0 and tv < 0.12:  # raccord filé
            im = cv2.blur(im, (1 + 2 * int(110 * (1 - tv / 0.12)), 1))
        gris = im.mean(axis=2, keepdims=True)
        im = np.clip(gris + (im - gris) * 1.12, 0, 1) ** 0.86
        im = im * vignette
        im = np.clip(im + 0.055 * np.sin((im - 0.5) * np.pi * 1.0) * 1.0, 0, 1)

        rep = plan["repliques"][q]
        tr = t - rep["debut"] - 0.04
        if tr < rep["voix"] + 0.25:
            actif = max(0, int(np.searchsorted(rep["instants"], tr + 0.03, side="right")) - 1)
            base = 0
            for bloc in paquets(rep["mots"]):
                if actif < base + len(bloc):
                    coller(im, etiquette(tuple(bloc), actif - base), 1290)
                    break
                base += len(bloc)
        if "texte" in fx and u > 0.25:
            coller(im, pancarte(tuple(fx["texte"]), min(5, int((u - 0.25) * vue["duree"] * 30))), 150)
        if t < 2.4:
            coller(im, accroche(min(6, int(t * 30))), plan.get("accroche_y", 190))
        ffmpeg.stdin.write((np.clip(im, 0, 1) * 255).astype(np.uint8).tobytes())
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg a échoué")


def monter(nom):
    dossier = RACINE / "sorties/histoires" / nom
    script = str(RACINE / "studio/conte.py") if "img" in json.loads((dossier / "plan.json").read_text())["vues"][0] else __file__
    taches = [subprocess.Popen([sys.executable, script, "morceau", nom, str(k)]) for k in range(MONTEURS)]
    if any([q.wait() for q in taches]):
        raise SystemExit("un morceau a échoué")
    (dossier / "morceaux.txt").write_text("".join(f"file morceau{k}.mp4\n" for k in range(MONTEURS)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(dossier / "morceaux.txt"), "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(dossier / "son.f32"),
                    "-af", "loudnorm=I=-14:TP=-1.2", "-ar", "48000", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(dossier / f"{nom}.mp4")], check=True)
    planche(nom)
    print(dossier / f"{nom}.mp4", flush=True)


def planche(nom, col=12):
    """Une image au milieu de chaque plan, pour contrôler d'un coup d'œil."""
    import cv2
    dossier = RACINE / "sorties/histoires" / nom
    film, images = cv2.VideoCapture(str(dossier / f"{nom}.mp4")), []
    for v in json.loads((dossier / "plan.json").read_text())["vues"]:
        film.set(cv2.CAP_PROP_POS_FRAMES, int((v["debut"] + v["duree"] * 0.55) * IPS))
        ok, im = film.read()
        images.append(cv2.resize(im, (180, 320), interpolation=cv2.INTER_AREA) if ok else np.zeros((320, 180, 3), np.uint8))
    images += [np.zeros((320, 180, 3), np.uint8)] * (-len(images) % col)
    cv2.imwrite(str(dossier / "planche.jpg"), np.vstack([np.hstack(images[k: k + col]) for k in range(0, len(images), col)]))


if __name__ == "__main__":
    if sys.argv[1] == "morceau":
        monter_morceau(sys.argv[2], int(sys.argv[3]))
    else:
        {"manquants": manquants, "controler": controler, "preparer": preparer, "monter": monter, "planche": planche}[sys.argv[1]](sys.argv[2])
