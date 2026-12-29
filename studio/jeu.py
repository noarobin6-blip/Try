"""Jeu d'acteur sur dessins à l'encre : décor, corps, tête, yeux, paupières et sourcils en calques, animés par clés.
Un personnage est décrit une fois (masques, yeux) ; chaque plan ne donne que des intentions : regard, paupières, sourcils, tête, souffle."""
import math
import cv2, numpy as np
from camera import W, H, IPS, GX, GY, BR, GR, VI, mel, borne, doux, vite, frein, finir, fumee, braises, corbeaux, traits, eclats
def anim(t, *K):
    """clés (instant, valeur[, manière]) : 'd' doux, 's' sec avec dépassement, 'v' accélère, 'f' freine, 'c' coupe"""
    if t <= K[0][0]: return K[0][1]
    for a, b in zip(K, K[1:]):
        if t < b[0]:
            u, m = (t - a[0]) / (b[0] - a[0]), b[2] if len(b) > 2 else "d"
            q = doux(u) if m == "d" else vite(u) if m == "v" else frein(u) if m == "f" else 0 if m == "c" else (1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2)
            f = lambda x, y: x + (y - x) * q; return tuple(f(x, y) for x, y in zip(a[1], b[1])) if isinstance(a[1], tuple) else f(a[1], b[1])
    return K[-1][1]
def clignements(t, L, d=.17):  # instants de clignement -> fermeture 0-1
    v = 0.
    for c in L:
        u = (t - c) / d
        if 0 <= u <= 1: v = max(v, math.sin(math.pi * u) ** .6)
    return v
def tache(P, w, h, flou=1.2):  # masque doux depuis un contour
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(np.float32(P) * 16)], 255, cv2.LINE_AA, 4); return cv2.GaussianBlur(m, (0, 0), flou).astype(np.float32) / 255
def poser(fond, im, m, M):  # calque transformé (matrice 2x3 en pixels dessin) sur le fond
    h, w = fond.shape[:2]; a = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_LINEAR)[..., None]; return fond * (1 - b) + a * b
def autour(cx, cy, rot=0., ex=1., ey=1., dx=0., dy=0.):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); A = np.float32([[c * ex, -s * ey], [s * ex, c * ey]]); t = np.float32([cx + dx, cy + dy]) - A @ np.float32([cx, cy]); return np.float32([[A[0, 0], A[0, 1], t[0]], [A[1, 0], A[1, 1], t[1]]])
class Oeil:
    def __init__(s, im, cx, cy, rx, ry, pup, blanc=None, peau=(0, -1.25), trait=3.2):
        """efface la pupille dessinée ; garde le globe ; prépare la peau des paupières (prélevée à l'écart `peau`, en rayons)"""
        s.cx, s.cy, s.rx, s.ry, s.pup, s.tr = cx, cy, rx, ry, pup, trait; h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); s.d = np.hypot((x - cx) / rx, (y - cy) / ry); s.x, s.y = x, y
        a = (s.d > .55) & (s.d < .80); b = np.float32(blanc) if blanc else np.median(im[a & (im.mean(2) > 120)].reshape(-1, 3), axis=0) if (a & (im.mean(2) > 120)).any() else np.float32([225, 228, 226]); r = np.random.default_rng(int(cx)); k = np.clip((.80 - s.d) / .10, 0, 1)[..., None]; im[:] = im * (1 - k) + (b + r.normal(0, 3, (h, w, 1)) - 10 * np.clip(s.d, 0, 1)[..., None]) * k
        dx, dy = peau[0] * rx, peau[1] * ry; s.peau = cv2.remap(im.astype(np.float32), np.float32(x + dx), np.float32(y + dy), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); s.peau = cv2.GaussianBlur(s.peau, (0, 0), 1.2) * np.float32([.80, .80, .82]); s.br = cv2.resize(r.normal(0, 1, (h // 6 + 1, w // 6 + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    def dessiner(s, im, regard=(0, 0), haut=0., bas=0., pente=0., taille=1., lueur=0.):
        """haut/bas : fermeture 0-1 ; pente : inclinaison de la paupière (colère > 0 vers le nez)"""
        px, py, r = s.cx + regard[0] * s.rx * .52, s.cy + regard[1] * s.ry * .52, s.pup * taille; m = np.clip((r - np.hypot(s.x - px, s.y - py) + s.br * .5) + .5, 0, 1); m *= np.clip((.93 - s.d) * 9, 0, 1); im = im * (1 - m[..., None] * .97) + np.float32([12, 11, 11]) * m[..., None] * .97
        if lueur: l = np.exp(-((s.x - px + r * .5) ** 2 + (s.y - py + r * .5) ** 2) / (r * .32) ** 2)[..., None] * lueur; im = im * (1 - l) + np.float32([140, 200, 255]) * l
        dedans = np.clip((1.0 - s.d) * min(s.rx, s.ry) / 1.3 + .5, 0, 1); u = np.clip((s.x - s.cx) / s.rx, -1, 1); arc = np.sqrt(1 - u * u)
        for f, sg in ((haut, -1), (bas, 1)):
            if f <= .01: continue
            bord = s.cy + sg * s.ry * (arc * (1 - 2 * f) + .10 * f) + pente * u * s.ry * .5 * min(1, f * 3) + s.br * .7; k = np.clip((bord - s.y) * -sg + .5, 0, 1) * dedans; k = k[..., None]; om = np.clip(1 - np.abs(s.y - bord) / (s.ry * .55), 0, 1)[..., None] * .22; im = im * (1 - k) + s.peau * (1 - om) * k
            l = np.clip(s.tr * .62 - np.abs(s.y - bord) + .5, 0, 1) * np.clip((1.03 - s.d) * 12, 0, 1); im = im * (1 - l[..., None]) + np.float32([12, 11, 11]) * l[..., None]
            h2 = np.clip(1 - np.abs(((s.y - bord) * -sg * -1) - s.ry * .22 * (1 + .3 * s.br)) / 1.1, 0, 1) * k[..., 0] * .5; im = im * (1 - h2[..., None]) + np.float32([20, 19, 19]) * h2[..., None]
        return im
def gommer(im, m, r=6): k = (m > .08).astype(np.uint8) * 255; return cv2.inpaint(np.clip(im, 0, 255).astype(np.uint8), cv2.dilate(k, np.ones((5, 5), np.uint8)), r, cv2.INPAINT_TELEA).astype(np.float32)
def bougie(im, t, cx, cy, force=.13, rayon=420, g=0):  # la flamme respire et éclaire tout autour
    h, w = im.shape[:2]; f = .55 * math.sin(t * 9.1 + g) + .3 * math.sin(t * 17.3 + 2 * g) + .15 * math.sin(t * 31); y, x = np.mgrid[0:h, 0:w].astype(np.float32); l = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / rayon ** 2)[..., None] * force * (1 + f); return im * (1 + l * np.float32([.55, .95, 1.35]))
def cadrer(im, t, cx=.5, cy=.5, zoom=1., rot=0., tremble=0., n=0):  # dessin (576x1024) -> écran, trait vivant
    h, w = im.shape[:2]; e = max(W / w, H / h) * zoom; c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); r = np.random.default_rng(int(t * IPS) + 7); jx, jy = r.normal(0, tremble, 2) if tremble else (0, 0); dx, dy = (GX - W / 2 + jx) / e, (GY - H / 2 + jy) / e; b = BR[int(t * 8) % 4] * (.26 / max(.6, zoom)); return cv2.remap(np.float32(im), np.float32(cx * w + c * dx + s * dy + b[..., 0]), np.float32(cy * h - s * dx + c * dy + b[..., 1]), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
