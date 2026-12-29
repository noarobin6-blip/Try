#!/usr/bin/env python3
"""« Demain » : le Passeur et le Petit. python3 film_demain.py essai sortie.jpg | vues sortie.jpg t… | rendu sortie.mp4 a b | duree"""
import os, sys, subprocess
from functools import lru_cache
import cv2, numpy as np
from jeu import *
cv2.setNumThreads(int(os.environ.get("FILS", 1))); D = "/home/user/Try/sorties/histoires/demain/dessins/"
lire = lambda n: cv2.imread(D + n + ".png").astype(np.float32)
def sourcil(im, P, ep=1.5):  # calque d'un sourcil dessiné, gommé du dessin
    m = tache(P, 576, 1024, ep); c = im.copy(); s = np.clip((130 - im.mean(2)) / 40, 0, 1) * m; im[:] = gommer(im, m * (im.mean(2) < 150), 5); return c, s
@lru_cache(4)
def gros_passeur():
    im = lire("d10"); m = np.zeros((1024, 576), np.float32); r = (im[..., 2] > 95) & (im[..., 2] > im[..., 1] * 1.9) & (im[..., 2] > im[..., 0] * 1.6); r[:505] = False; k = cv2.dilate(r.astype(np.uint8), np.ones((9, 9), np.uint8)); im = gommer(im, k.astype(np.float32), 5)
    T = [(84, 205), (100, 188), (250, 128), (338, 95), (366, 100), (378, 170), (412, 330), (432, 470), (426, 500), (395, 545), (340, 582), (290, 598), (252, 590), (212, 572), (196, 545), (160, 430), (118, 300), (90, 235)]; mt = tache(T, 576, 1024, 1.1)
    y = [Oeil(im, 218, 349, 37, 39, 7.2, peau=(.1, 2.3)), Oeil(im, 344, 323, 38, 39, 7.2, peau=(.1, 2.3))]; tete = im.copy(); fond = gommer(im, cv2.dilate(mt, np.ones((13, 13))), 9); cou = im.copy(); mc = tache([(170, 560), (212, 566), (252, 588), (290, 596), (340, 580), (395, 543), (436, 505), (470, 620), (576, 660), (576, 1024), (0, 1024), (0, 720), (140, 640), (190, 620)], 576, 1024, 2.5); return fond, tete, mt, y, cou, mc
def jouer_passeur(t, regard, haut, bas=0., pente=0., pup=1., rot=0., dx=0., dy=0., souffle=1., nuages=True):
    fond, tete, mt, y, cou, mc = gros_passeur(); f = fond
    if nuages: a = 5 * math.sin(t * .5); M = autour(288, 300, 0, 1.03, 1.03, a, 2 * math.sin(t * .4)); g = cv2.warpAffine(fond, M, (576, 1024), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); k = np.clip((620 - np.mgrid[0:1024, 0:576][0]) / 120, 0, 1)[..., None]; f = g * k + fond * (1 - k)
    s = .5 + .5 * math.sin(t * 1.5); f = poser(f, cou, mc, autour(300, 1000, .35 * math.sin(t * .9), 1 + .006 * s * souffle, 1 + .012 * s * souffle)); v = tete
    for o in y: v = o.dessiner(v, regard, haut, bas, pente if o is y[1] else -pente, pup, .55)
    f = poser(f, v, mt, autour(318, 590, rot + .5 * math.sin(t * .8), 1, 1, dx, dy - 3 * s * souffle)); return poser(f, cou, mc * np.clip((np.mgrid[0:1024, 0:576][0] - 575) / 22, 0, 1), autour(300, 1000, .35 * math.sin(t * .9), 1 + .006 * s * souffle, 1 + .012 * s * souffle))
@lru_cache(4)
def gros_petit():
    im = lire("d04"); s = [sourcil(im, [(212, 366), (216, 350), (240, 342), (278, 346), (280, 358), (250, 358)]), sourcil(im, [(302, 346), (304, 358), (332, 358), (366, 366), (364, 352), (338, 342)])]
    y = [Oeil(im, 246, 387, 26, 26, 5.6, peau=(0, 1.9)), Oeil(im, 339, 387, 26, 26, 5.6, peau=(0, 1.9))]; T = [(182, 300), (196, 276), (232, 262), (285, 254), (336, 258), (378, 284), (398, 330), (400, 372), (418, 384), (418, 420), (404, 442), (392, 446), (378, 470), (340, 492), (240, 492), (206, 474), (192, 444), (172, 436), (168, 398), (180, 384), (176, 340)]; mt = tache(T, 576, 1024, 1.1)
    corps = im.copy(); mc = tache([(180, 478), (205, 455), (240, 468), (290, 474), (340, 468), (376, 448), (398, 470), (420, 540), (470, 760), (480, 900), (100, 900), (120, 740), (150, 560)], 576, 1024, 1.4); tete = im.copy(); fond = gommer(im, cv2.dilate(mt, np.ones((11, 11))), 9); return fond, tete, mt, y, s, corps, mc
def jouer_petit(t, regard, haut=0., bas=0., sourcils=(0, 0), pup=1., rot=0., dx=0., dy=0.):  # sourcils : (hauteur, colère)
    fond, tete, mt, y, S, corps, mc = gros_petit(); b = .5 + .5 * math.sin(t * 2.0); B = autour(290, 880, 0, 1 + .004 * b, 1 + .007 * b); v = tete
    for o in y: v = o.dessiner(v, regard, haut, bas, 0, pup, .75)
    for (c, m), x, sg in zip(S, (246, 336), (1, -1)): v = poser(v, c, m, autour(x, 352, sg * sourcils[1], 1, 1, 0, -sourcils[0]))
    f = poser(fond, v, mt, autour(290, 480, rot + .35 * math.sin(t * .9), 1, 1, dx, dy - 2.2 * b)); f = poser(f, corps, mc, B); return bougie(f, t, 512, 680)
if __name__ == "__main__" and sys.argv[1] == "essai":
    P = [dict(regard=(0, 0), haut=.10), dict(regard=(.1, .8), haut=.34, rot=4), dict(regard=(-.8, .3), haut=.18, rot=-5, pente=.0), dict(regard=(0, .2), haut=0, pup=.6, dy=-8), dict(regard=(0, .1), haut=.42, bas=.22, pente=.5), dict(regard=(.6, -.5), haut=.5, rot=8), dict(regard=(0, 0), haut=1.)]
    Q = [dict(regard=(0, -.6), haut=.30), dict(regard=(0, -.5), haut=.45, sourcils=(-2, 0)), dict(regard=(.9, 0), haut=.12, sourcils=(5, 0), rot=3), dict(regard=(0, -.6), haut=0, pup=.7, sourcils=(9, 0)), dict(regard=(0, -.4), haut=.40, bas=.2, sourcils=(-6, 16)), dict(regard=(-.8, .7), haut=.4, rot=-6), dict(regard=(0, 0), haut=1.)]
    c = lambda i: cv2.resize(np.clip(i, 0, 255).astype(np.uint8), (346, 614), interpolation=cv2.INTER_AREA); cv2.imwrite(sys.argv[2], np.vstack([np.hstack([c(jouer_passeur(1 + .3 * i, **p)) for i, p in enumerate(P)]), np.hstack([c(jouer_petit(1 + .3 * i, **p)) for i, p in enumerate(Q)])]))
