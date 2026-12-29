#!/usr/bin/env python3
"""« Le fil » : prise continue. python3 film_fil.py vues sortie.jpg t… | rendu sortie.mp4 image_debut image_fin | duree"""
import os, subprocess, sys
import cv2, numpy as np
from camera import *
cv2.setNumThreads(int(os.environ.get("FILS", 1))); D = "/home/user/Try/sorties/histoires/fil/dessins"
def cle(u, *K):  # clés (instant 0-1, valeur, façon d'y arriver)
    for (a, x, _), (b, y, f) in zip(K, K[1:]):
        if u <= b: return x + (y - x) * f((u - a) / (b - a))
    return K[-1][1]
L = lambda x: x
def treuil(t, d):
    u = t / d; ch = lambda s: (lambda q: dict(cx=cle(q, (0, .40, L), (.62, .56, doux), (1, .97, vite)), cy=cle(q, (0, .30, L), (.62, .46, doux), (1, .635, vite)), zoom=cle(q, (0, 2.0, L), (.62, 1.45, doux), (1, 5.5, vite)), avance=cle(q, (0, -.5, L), (.62, .5, doux), (1, .7, L)), rot=cle(q, (0, -9, L), (.62, 3, doux), (1, 10, vite)), img=min(.40, s * .34)))(s / d)
    im = filer(D, "a01", t, ch); im = fumee(im, t, .30, 1, vx=160); im = braises(im, t, 60, 2, 1.2); return traits(im, t, .5 * vite((u - .7) / .3), 110) if u > .7 else im
def vol(t, d):
    ch = lambda s: (lambda q: dict(cx=cle(q, (0, .51, L), (.25, .50, frein), (.7, .56, doux), (1, .672, doux)), cy=cle(q, (0, .93, L), (.25, .62, frein), (.7, .55, doux), (1, .548, doux)), zoom=cle(q, (0, 4.2, L), (.25, 1.35, frein), (.7, 1.9, doux), (1, 15, vite)), avance=cle(q, (0, .2, L), (1, 1.15, L)), py=cle(q, (0, .10, L), (1, -.06, L)), rot=cle(q, (0, 12, L), (.3, -7, doux), (.75, 6, doux), (1, 0, doux))))(s / d)
    u = t / d; im = filer(D, "a02", t, ch); im = fumee(im, t, .45, 3, (62, 66, 54), 420, 60); im = corbeaux(im, t, 15, 4, 1.25, (.52, .42), 1.15)
    im = traits(im, t, .45 * vite((u - .72) / .28) + .4 * (1 - frein(u / .2)), 120, (.5, .5)); k = vite((u - .86) / .14); return im * (1 - k) + np.float32([60, 150, 225]) * k
def chambre(t, d):
    ch = lambda s: (lambda q: dict(cx=cle(q, (0, .17, L), (.18, .19, frein), (.48, .53, doux), (.70, .735, doux), (1, .45, doux)), cy=cle(q, (0, .645, L), (.18, .65, frein), (.48, .625, doux), (.70, .36, doux), (1, .50, doux)), zoom=cle(q, (0, 7, L), (.18, 2.7, frein), (.48, 3.1, doux), (.70, 2.5, doux), (1, 1.04, frein)), avance=cle(q, (0, .1, L), (1, .55, L)), rot=cle(q, (0, -14, L), (.18, -5, frein), (.6, 4, doux), (1, 0, doux)), img=s * .9))(s / d)
    u = t / d; im = filer(D, "a3", t, ch); k = 1 - frein(u / .12); im = im * (1 - k) + np.float32([40, 110, 180]) * k; return fumee(im, t, .22, 5, (40, 38, 24), 50)
def ruee(t, d):  # de la chambre à l'œil : la caméra se jette sur le visage
    u = t / d; ch = lambda s: (lambda q: dict(cx=mel(.45, .20, doux(q * 1.2)), cy=mel(.50, .645, doux(q * 1.2)), zoom=1.04 * 11 ** vite(q), rot=mel(0, 18, vite(q)), img=2.45))(s / d); return traits(filer(D, "a3", t, ch), t, .8 * u, 150)
def oeil(t, d):
    ch = lambda s: (lambda q: dict(cx=mel(.53, .55, q), cy=mel(.49, .50, q), zoom=cle(q, (0, 4.6, L), (.22, 1.25, frein), (.7, 1.5, doux), (1, 1.75, L)), rot=cle(q, (0, -16, L), (.22, 2, frein), (1, -4, L)), px=.02 * math.sin(s * 38) * borne((q - .55) * 6), avance=.4, img=s))(s / d)
    return filer(D, "s02", t, ch)
PLANS = [(treuil, 1.75), (vol, 2.9), (chambre, 3.0), (ruee, .42), (oeil, 1.0)]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_fil_suite.py")).read()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_fil_suite.py")) else None
DEB = np.cumsum([0] + [round(d * IPS) for _, d in PLANS])
def image(k):
    i = min(len(PLANS) - 1, int(np.searchsorted(DEB, k, "right") - 1)); f, d = PLANS[i]; return finir(f((k - DEB[i]) / IPS, d), k)
if __name__ == "__main__":
    if sys.argv[1] == "duree": print(int(DEB[-1]), {f.__name__: round(DEB[i] / IPS, 2) for i, (f, _) in enumerate(PLANS)})
    elif sys.argv[1] == "vues":
        v = [cv2.resize(image(int(float(t) * IPS)), (270, 480), interpolation=cv2.INTER_AREA) for t in sys.argv[3:]]; v += [np.zeros_like(v[0])] * (-len(v) % 9); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(v[a:a + 9]) for a in range(0, len(v), 9)]))
    else:
        a, b = int(sys.argv[3]), int(sys.argv[4]); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(IPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        for k in range(a, min(b, int(DEB[-1]))): p.stdin.write(image(k).tobytes())
        p.stdin.close(); p.wait()
