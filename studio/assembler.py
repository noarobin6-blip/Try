#!/usr/bin/env python3
"""Histoires en couches : prépare les plans, puis assemble l'image, les sous-titres et le son.

    python3 studio/assembler.py preparer couleurs
    python3 studio/blender/plateau.py sorties/histoires/couleurs/plan.json sorties/histoires/couleurs/vues
    python3 studio/assembler.py monter couleurs
"""

import difflib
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
VITESSE = {"conteur": 1.14, "papi": 1.0, "odette": 1.0, "victor": 1.05, "lulu": 1.0, "maman": 1.0, "garcon": 1.05, "fille": 1.05}
SONS = {  # n° de réplique : bruitages (nom, position 0-1 dans la réplique, gain)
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


def nu(mot):
    m = unicodedata.normalize("NFD", mot.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in m if unicodedata.category(c) != "Mn"))


def replique(modele, s):
    """Son nettoyé, et instant de chaque mot (reconnu par Whisper, recalé sur le texte)."""
    source = voix_qwen.cle(s["voix"], s["texte"])
    coupe = "silenceremove=start_periods=1:start_threshold=-46dB"
    x = lire(source, f"{coupe},areverse,{coupe},areverse,atempo={VITESSE.get(s['voix'], 1.0)},highpass=f=70,"
                     "acompressor=threshold=0.12:ratio=2.6:attack=8:release=120:makeup=1.6,loudnorm=I=-16:TP=-2")
    mots = s["texte"].split()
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
        attendu = sum(len(m) + 1 for m in s["texte"].split()) / 14.5
        if accord < seuil or x.size / SR > 2.4 * attendu + 1.6:
            print(f"à redire {nom} {i} accord {accord:.2f} {x.size / SR:.1f} s : {s['texte']!r} -> {entendu!r}", flush=True)
            voix_qwen.cle(s["voix"], s["texte"]).unlink()
            refaire += 1
    raise SystemExit(refaire and 3)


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
        duree = x.size / SR + 0.2 + pause
        total = sum(p["part"] for p in plans)
        u = t
        for p in plans:
            d = duree * p["part"] / total
            vues.append({**p, "debut": u, "duree": d, "replique": i})
            u += d
        repliques.append({"debut": t, "duree": duree, "voix": x.size / SR, "mots": s["texte"].split(), "instants": debuts})
        sons.append(x)
        t += duree
    fin = t + 0.35
    vues[-1]["duree"] += 0.35
    voix, effets = np.zeros(int(fin * SR) + SR), np.zeros(int(fin * SR) + SR)
    for i, (x, q) in enumerate(zip(sons, repliques)):
        bande.poser(voix, x, q["debut"] + 0.04)
        for nom_s, place, gain in SONS[nom].get(i, []):
            bande.poser(effets, bande.bruit(nom_s), q["debut"] + place * q["voix"], gain * 0.55)
    n = int(fin * SR)
    voix, effets = voix[:n], bande.reverb(effets[:n], 1.6, 0.16)
    musique = bande.musique(h["ambiance"], fin)[:n]
    fenetre = np.ones(4410) / 4410
    presence = np.clip(np.sqrt(np.convolve(voix ** 2, fenetre, "same")) * 9, 0, 1)
    presence = np.convolve(presence, np.ones(8820) / 8820, "same")
    mixage = voix + effets + musique * (0.30 - 0.17 * presence)
    (mixage / max(1.0, np.abs(mixage).max())).astype(np.float32).tofile(dossier / "son.f32")
    (dossier / "plan.json").write_text(json.dumps({"titre": h["titre"], "accroche": h["accroche"], "duree": fin, "vues": vues, "repliques": repliques}))
    print(f"{nom} : {fin:.1f} s, {len(vues)} plans, {fin / len(vues):.1f} s par plan", flush=True)


# ---------------------------------------------------------------- image
def monter(nom):
    import cv2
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
        im = cv2.imread(str(dossier / f"vues/v{i:03d}.png")).astype(np.float32) / 255
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
        clair = np.clip(im - 0.72, 0, 1)
        halo = cv2.GaussianBlur(cv2.resize(clair, (W // 4, H // 4)), (0, 0), 16) + 0.6 * cv2.GaussianBlur(cv2.resize(clair, (W // 4, H // 4)), (0, 0), 5)
        return np.clip(im + 0.6 * cv2.resize(halo, (W, H)), 0, 1)

    @lru_cache(maxsize=40)
    def perso(i, k):
        im = cv2.imread(str(dossier / f"vues/v{i:03d}_{k:02d}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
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
        z = cv2.imread(str(dossier / f"vues/v{i:03d}_z.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
        z = cv2.GaussianBlur(cv2.dilate(z, np.ones((5, 5))), (0, 0), 1.6)
        return np.clip(cv2.resize(z, (W, H)) * infos[i]["distance"] - 1, -1, 1.2)

    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    infos = [json.loads((dossier / f"vues/v{i:03d}.json").read_text()) for i in range(len(plan["vues"]))]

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
                               "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(dossier / "son.f32"), "-af", "loudnorm=I=-14:TP=-1.2", "-ar", "48000",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                               "-movflags", "+faststart", "-shortest", str(dossier / f"{nom}.mp4")], stdin=subprocess.PIPE)
    vignettes, v, q = [], 0, 0
    for n in range(int(plan["duree"] * IPS)):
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
        ox, oy = 3 * np.sin(t * 1.1), 4 * np.sin(t * 0.83 + 1)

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
        fx = vue.get("fx", {})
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
            k = k % info["n"] if info["boucle"] else min(k, info["n"] - 1)
            p = bouger(perso(v, k), zp, ox, oy)
            for mx_, my_ in fx.get("mains", []):  # les mains grisent en premier
                d = np.hypot(gx - mx_ * W, gy - my_ * H) / W
                g = (np.clip((0.125 - d) / 0.03, 0, 1) * np.clip(u * 2.2, 0, 1))[..., None]
                p[..., :3] = p[..., :3] * (1 - g) + p[..., :3].mean(axis=2, keepdims=True) * np.float32([0.98, 0.94, 0.92]) * 0.8 * g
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
        if t < 2.4:
            coller(im, accroche(min(6, int(t * 30))), 190)
        ffmpeg.stdin.write((np.clip(im, 0, 1) * 255).astype(np.uint8).tobytes())
        if len(vignettes) == v and u >= 0.5:
            vignettes.append(cv2.resize((np.clip(im, 0, 1) * 255).astype(np.uint8), (216, 384), interpolation=cv2.INTER_AREA))
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg a échoué")
    col = 10
    vignettes += [np.zeros((384, 216, 3), np.uint8)] * (-len(vignettes) % col)
    cv2.imwrite(str(dossier / "planche.jpg"), np.vstack([np.hstack(vignettes[k: k + col]) for k in range(0, len(vignettes), col)]))
    print(dossier / f"{nom}.mp4", f"{plan['duree']:.1f} s")


if __name__ == "__main__":
    {"controler": controler, "preparer": preparer, "monter": monter}[sys.argv[1]](sys.argv[2])
