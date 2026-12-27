"""Musique et bruitages synthétisés ici : aucun droit à gérer."""

import numpy as np

SR = 44100
rng = np.random.default_rng(5)


def f(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def corde(midi, duree, douceur=0.5, declin=0.996):
    """Corde pincée (Karplus-Strong), écrite bloc par bloc pour rester rapide."""
    p = int(SR / f(midi))
    x = rng.uniform(-1, 1, p)
    for _ in range(int(2 + douceur * 6)):
        x = 0.5 * (x + np.roll(x, 1))
    n = int(duree * SR)
    blocs = [x]
    for _ in range(n // p):
        x = declin * 0.5 * (x + np.roll(x, 1))
        blocs.append(x)
    y = np.concatenate(blocs)[:n]
    y = y / (np.abs(y).max() + 1e-9)
    y[-400:] *= np.linspace(1, 0, min(400, n))[-400:]
    return y


def piano(midi, duree, force=1.0):
    t = np.arange(int(duree * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f(midi) * h * (1 + 0.0004 * h * h) * t) * np.exp(-t * (1.3 + 0.9 * h))
            for h, a in ((1, 1), (2, 0.42), (3, 0.18), (4, 0.09), (5, 0.05)))
    y *= np.minimum(1, t / 0.006) * force
    y[-600:] *= np.linspace(1, 0, 600)
    return y


def nappe(notes, duree, brillance=3):
    t = np.arange(int(duree * SR)) / SR
    y = np.zeros(t.size)
    for m in notes:
        for det in (-0.06, 0.05):
            for h in range(1, brillance + 1):
                y += np.sin(2 * np.pi * f(m + det) * h * t + rng.uniform(0, 6)) / (h ** 2)
    env = np.minimum(1, t / (duree * 0.35)) * np.minimum(1, (duree - t) / (duree * 0.35))
    return y / (len(notes) * 2) * np.clip(env, 0, 1)


def reverb(x, duree=2.2, melange=0.28):
    n = int(duree * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 3.2)
    k = np.exp(-np.linspace(0, 6, 60))
    ir = np.convolve(ir, k / k.sum(), "same")
    ir /= np.sqrt((ir ** 2).sum())
    taille = 1 << int(np.ceil(np.log2(x.size + n)))
    mouille = np.fft.irfft(np.fft.rfft(x, taille) * np.fft.rfft(ir, taille), taille)[: x.size]
    return (1 - melange) * x + melange * mouille


def poser(piste, son, t, gain=1.0):
    i = int(t * SR)
    if i < piste.size:
        son = son[: piste.size - i]
        piste[i: i + son.size] += gain * son


def musique(ambiance, duree):
    y = np.zeros(int((duree + 1) * SR))
    if ambiance == "tendre":
        temps = 60 / 74
        grille = [(48, 64, 67, 72), (43, 62, 67, 71), (45, 64, 69, 72), (41, 60, 65, 69)]
        chant = [76, None, 74, 72, None, 67, None, None, 74, None, 72, 71, None, 67, None, None,
                 72, None, 76, 79, None, 76, None, 74, 72, None, 69, None, 67, None, None, None]
        for m in range(int(duree / (4 * temps)) + 1):
            b, *acc = grille[m % 4]
            t0 = m * 4 * temps
            poser(y, piano(b, 3.2, 0.5), t0)
            for k in range(8):
                poser(y, piano(acc[(0, 1, 2, 1, 0, 2, 1, 2)[k]], 1.8, 0.20), t0 + k * temps / 2 + rng.uniform(0, 0.012))
            poser(y, nappe([b + 12, *acc], 4.6 * temps, 2), t0, 0.16)
            if m >= 2:
                for k in range(4):
                    note = chant[(m * 4 + k) % len(chant)]
                    if note:
                        poser(y, piano(note, 2.6, 0.34), t0 + k * temps + rng.uniform(0, 0.015))
    elif ambiance == "malin":
        temps = 60 / 116
        grille = [(45, 57, 60, 64), (45, 57, 60, 64), (50, 57, 62, 65), (40, 56, 59, 64)]
        riff = [69, None, 72, 71, 69, None, 64, None, 65, None, 69, 68, 64, None, None, 64]
        for m in range(int(duree / (4 * temps)) + 1):
            b, *acc = grille[m % 4]
            t0 = m * 4 * temps
            for k in range(4):
                poser(y, corde(b if k % 2 == 0 else b - 5, 0.32, 0.9, 0.975), t0 + k * temps, 0.5)
                for a in acc:
                    poser(y, corde(a, 0.16, 0.6, 0.955), t0 + (k + 0.5) * temps, 0.16)
                bruit = rng.standard_normal(1400) * np.exp(-np.arange(1400) / 260)
                poser(y, np.diff(bruit, prepend=0), t0 + (k + 0.5) * temps, 0.05)
            if m >= 1:
                for k in range(8):
                    note = riff[(m * 8 + k) % 16]
                    if note:
                        poser(y, corde(note + 12 * (m % 8 > 5), 0.24, 0.25, 0.975), t0 + k * temps / 2, 0.32)
    else:  # frisson
        temps = 60 / 60
        t = np.arange(y.size) / SR
        y += 0.20 * np.sin(2 * np.pi * f(33) * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t))
        y += 0.09 * np.sin(2 * np.pi * f(40.06) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + 1))
        air = [81, None, None, 84, None, 83, None, None, 76, None, None, None, 80, None, None, None,
               81, None, None, 88, None, 87, None, None, 84, None, None, None, None, None, None, None]
        for k in range(int(duree / temps)):
            tic = np.sin(2 * np.pi * (2300 if k % 2 else 1900) * np.arange(700) / SR) * np.exp(-np.arange(700) / 90)
            poser(y, tic, k * temps, 0.045)
            note = air[k % 32]
            if note and k > 1:
                s = np.arange(int(2.4 * SR)) / SR
                boite = (np.sin(2 * np.pi * f(note) * s) + 0.3 * np.sin(2 * np.pi * f(note) * 4.02 * s) * np.exp(-s * 6)) * np.exp(-s * 2.2)
                poser(y, boite, k * temps, 0.13)
            if k % 8 == 0:
                poser(y, nappe([45, 52, 56 if k % 16 else 57], 9, 2), k * temps, 0.22)
    y = reverb(y, 2.6, {"tendre": 0.3, "malin": 0.14}.get(ambiance, 0.42))[: int(duree * SR)]
    y /= np.abs(y).max() + 1e-9
    n = int(1.2 * SR)
    y[-n:] *= np.linspace(1, 0.15, n)
    return y


def grosse_caisse():
    t = np.arange(int(0.34 * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(48 + 150 * np.exp(-t * 34)) / SR) * np.exp(-t * 9)


def claquement():
    n = int(0.2 * SR)
    x = rng.standard_normal(n)
    x = x - np.convolve(x, np.ones(14) / 14, "same")
    return 0.5 * x * (np.exp(-np.arange(n) / 1500) + 0.6 * (np.arange(n) % 420 < 200) * (np.arange(n) < 1260))


def charley(ouvert=False):
    n = int((0.16 if ouvert else 0.045) * SR)
    return 0.22 * np.diff(rng.standard_normal(n), prepend=0) * np.exp(-np.arange(n) / (n * 0.3))


def basse(midi, duree):
    t = np.arange(int(duree * SR)) / SR
    y = np.tanh(1.9 * np.sin(2 * np.pi * np.cumsum(f(midi) * (1 + 0.7 * np.exp(-t * 32))) / SR)) * np.exp(-t * 1.7)
    y[-500:] *= np.linspace(1, 0, min(500, y.size))
    return y


def musique_rythmee(sections, duree, bpm=138):
    """Une bande qui suit l'histoire : `sections` = [(début en s, climat)]. Batterie seulement quand ça avance."""
    y, temps = np.zeros(int((duree + 2) * SR)), 60 / bpm
    kick, clap, ch, cho = grosse_caisse(), claquement(), charley(), charley(True)
    accords = {"vif": [(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62)],
               "sombre": [(45, 57, 60, 64), (45, 57, 60, 65), (44, 56, 59, 64), (45, 57, 60, 64)]}
    bornes = [*sections, (duree, "")]
    for (debut, climat), (fin, _) in zip(bornes, bornes[1:]):
        if climat == "vide":
            poser(y, nappe([33, 45], max(1, fin - debut), 2), debut, 0.25)
            continue
        harmonie = accords["sombre" if climat in ("danger", "enquete", "tension") else "vif"]
        nb = int((fin - debut) / temps) + 1
        for b in range(nb):
            t0 = debut + b * temps
            if t0 > fin - 0.05:
                break
            grave, *acc = harmonie[(b // 4) % 4]
            if climat in ("tendre", "fin"):
                if b % 4 == 0:
                    poser(y, piano(grave, 2.8, 0.55), t0)
                    poser(y, nappe([grave + 12, *acc], 4.5 * temps, 2), t0, 0.2)
                for k in range(2):
                    poser(y, piano(acc[(b * 2 + k) % 3] + 12 * (b % 4 == 3), 1.5, 0.3), t0 + k * temps / 2)
                if climat == "fin":
                    poser(y, kick, t0, 0.45 if b % 2 == 0 else 0)
                    poser(y, ch, t0 + temps / 2, 0.5)
                continue
            montee = b / max(1, nb)
            # rythme : grosse caisse syncopée, claquement sur 3, charleys en croches ou en rafales
            motif = [1, 0, 0.6, 0, 0, 0.9, 0, 0] if climat != "triomphe" else [1, 0, 1, 0, 1, 0, 1, 0]
            for k in (0, 1):
                force = motif[(b % 4) * 2 + k]
                if force and not (climat == "tension" and montee > 0.85):
                    poser(y, kick, t0 + k * temps / 2, 0.85 * force)
            if b % 4 == 2 or (climat == "triomphe" and b % 2):
                poser(y, clap, t0, 0.55)
            rafale = 4 if climat in ("vif", "triomphe") and b % 8 == 7 or climat == "tension" and montee > 0.5 else 2
            for k in range(rafale):
                poser(y, cho if k == 1 and b % 4 == 1 else ch, t0 + k * temps / rafale, 0.8)
            if b % 4 == 0 or b % 8 == 6:
                poser(y, basse(grave - 12, temps * 2.6), t0, 0.5)
            # riff pincé
            dessin = {"danger": (0, None, 0, 1), "enquete": (0, None, 2, None), "tension": (0, 1, 2, 1)}.get(climat, (0, 1, 2, 1))
            for k in range(4):
                d = dessin[(k + b) % 4]
                if d is not None:
                    haut = 12 * (climat == "triomphe") + 12 * (climat == "tension" and montee > 0.6)
                    poser(y, corde(acc[d] + 12 + haut, 0.26, 0.25, 0.982), t0 + k * temps / 4, 0.3)
            if climat == "triomphe" and b % 2 == 0:
                poser(y, piano((76, 79, 84, 81, 79, 76, 74, 72)[(b // 2) % 8], 1.4, 0.42), t0)
            if climat == "danger" and b % 4 == 0:
                poser(y, nappe([33, 34, 45], 4 * temps, 5), t0, 0.35)
            if climat == "triomphe" and b % 4 == 0:
                poser(y, nappe([grave, *acc], 4.4 * temps, 4), t0, 0.32)
        if climat == "tension":  # montée de bruit jusqu'au choc
            n = int((fin - debut) * SR)
            souffle = np.convolve(rng.standard_normal(n), np.ones(5) / 5, "same") * np.linspace(0, 1, n) ** 2.5
            poser(y, souffle, debut, 0.3)
    y = np.tanh(1.25 * reverb(y, 1.4, 0.10)[: int(duree * SR)])
    y /= np.abs(y).max() + 1e-9
    n = int(1.0 * SR)
    y[-n:] *= np.linspace(1, 0.1, n)
    return y


def bruit(nom):
    t = np.arange(int(2 * SR)) / SR
    if nom == "cling":
        y = sum(a * np.sin(2 * np.pi * h * t) * np.exp(-t * d) for h, a, d in ((2637, 1, 7), (3951, 0.7, 9), (5274, 0.4, 13), (6900, 0.25, 18)))
        y2 = np.zeros_like(y); y2[int(0.075 * SR):] = y[: -int(0.075 * SR)] * 0.8
        return 0.23 * (y + np.interp(t, t, y2))
    if nom == "toc":
        y = np.zeros(t.size)
        for d in (0, 0.2, 0.4):
            u = np.clip(t - d, 0, None)
            y += (t >= d) * (np.sin(2 * np.pi * 190 * u) * np.exp(-u * 45) + 0.5 * np.sin(2 * np.pi * 420 * u) * np.exp(-u * 80))
        return 0.6 * y
    if nom == "boum":
        return 0.75 * np.sin(2 * np.pi * np.cumsum(75 * np.exp(-t * 4) + 32) / SR) * np.exp(-t * 3.2)
    if nom == "souffle":
        n = int(0.38 * SR)
        x = np.convolve(rng.standard_normal(n), np.ones(12) / 12, "same")
        return 0.55 * x * np.sin(np.pi * np.arange(n) / n) ** 2
    if nom == "coeur":
        y = np.zeros(t.size)
        for d in (0, 0.2, 0.9, 1.1):
            u = np.clip(t - d, 0, None)
            y += (t >= d) * np.sin(2 * np.pi * 52 * u) * np.exp(-u * 16)
        return 0.75 * y
    if nom == "metal":
        return 0.28 * sum(a * np.sin(2 * np.pi * h * t) * np.exp(-t * d) for h, a, d in ((1730, 1, 9), (2890, 0.8, 11), (4410, 0.5, 15), (6120, 0.3, 20)))
    if nom == "coupure":
        g = 2 * np.pi * np.cumsum(220 * np.exp(-t * 3.5) + 28) / SR
        return 0.5 * (np.sin(g) + 0.4 * np.sign(np.sin(g))) * np.exp(-t * 2.4)
    if nom == "montee":
        return 0.13 * np.sin(2 * np.pi * (190 * t + 130 * t ** 2)) * (t / 2) ** 2
    if nom == "verre":
        y = sum(np.sin(2 * np.pi * h * t + h) * np.exp(-t * rng.uniform(10, 26)) for h in rng.uniform(2500, 9000, 16))
        return 0.09 * y
    if nom == "jeu":
        return 0.12 * sum(np.sign(np.sin(2 * np.pi * h * t)) * ((t >= k * 0.09) & (t < k * 0.09 + 0.08)) for k, h in enumerate((660, 520, 390, 260)))
    if nom == "gommage":
        x = np.convolve(rng.standard_normal(t.size), np.ones(7) / 7, "same")
        return 0.8 * x * np.clip(np.sin(2 * np.pi * 5.5 * t), 0, 1) ** 0.6 * (t < 1.1)
    if nom == "grondement":
        x = np.convolve(rng.standard_normal(t.size), np.ones(260) / 260, "same")
        return 5.5 * x * np.sin(np.pi * np.clip(t / 2, 0, 1)) + 0.4 * np.sin(2 * np.pi * 38 * t) * np.sin(np.pi * t / 2)
    if nom == "eternuement":  # deux inspirations, puis l'explosion
        x = np.convolve(rng.standard_normal(t.size), np.ones(4) / 4, "same")
        appel = x * (np.exp(-((t - 0.12) / 0.06) ** 2) + 1.2 * np.exp(-((t - 0.34) / 0.07) ** 2)) * 0.35
        u = np.clip(t - 0.55, 0, None)
        return appel + (t >= 0.55) * (1.4 * x * np.exp(-u * 11) + 0.5 * np.sin(2 * np.pi * (620 - 700 * u) * u) * np.exp(-u * 13))
    if nom == "cloche":
        return 0.3 * sum(a * np.sin(2 * np.pi * 196 * h * t) * np.exp(-t * d) for h, a, d in ((0.5, 0.7, 0.8), (1, 1, 1.2), (1.19, 0.7, 1.6), (1.5, 0.5, 2), (2, 0.6, 2.4), (2.67, 0.35, 3.5), (4, 0.2, 6)))
    if nom == "eclat":
        return 0.16 * sum(np.sin(2 * np.pi * f(m) * np.clip(t - k * 0.07, 0, None)) * (t >= k * 0.07) * np.exp(-np.clip(t - k * 0.07, 0, None) * 3.5)
                          for k, m in enumerate((72, 76, 79, 84, 88)))
    raise KeyError(nom)
