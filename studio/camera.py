"""Caméra vivante pour les films à l'encre : elle avance dans le relief des dessins (ou des plans animés), avec un premier plan animé
(corbeaux, braises, éclats, fumée, fil), un trait qui tremble, et des passages d'un lieu à l'autre sans coupe visible."""
import math
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
W, H, IPS = 1080, 1920, 24; GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
mel = lambda a, b, x: a + (b - a) * x; borne = lambda x: max(0., min(1., x)); doux = lambda x: (lambda x: x * x * (3 - 2 * x))(borne(x)); vite = lambda x: borne(x) ** 3; frein = lambda x: 1 - (1 - borne(x)) ** 3
_r = np.random.default_rng(5); BR = [cv2.resize(_r.normal(0, 1, (120, 68, 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 1.5 for _ in range(4)]
FUM = [cv2.GaussianBlur(cv2.resize(_r.random((n * 2, n)).astype(np.float32), (W + 400, H + 400), interpolation=cv2.INTER_CUBIC), (0, 0), 12) for n in (4, 7, 12)]
@lru_cache(6)
def source(f, D):
    D = Path(D); z = cv2.imread(str(D / f"{f}_z.png"), 0); v = D / f"{f}.mp4"; L = []
    if v.exists():
        c = cv2.VideoCapture(str(v))
        while True:
            ok, i = c.read()
            if not ok: break
            L.append(i)
    if not L: L = [cv2.imread(str(D / f"{f}.png"))]
    h, w = L[0].shape[:2]; z = np.full((h, w), .5, np.float32) if z is None else cv2.GaussianBlur(cv2.resize(z, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255, (0, 0), 3.5); return L, z
def vue(D, f, t, cam):
    """cam : cx, cy (centre visé 0-1), zoom, avance (relief), rot (degrés), img (image du plan animé, en secondes)"""
    L, z = source(f, str(D)); h, w = z.shape; s = min(len(L) - 1.001, max(0, cam.get("img", 0) * IPS)); a = int(s); u = s - a; im = L[a] if u < .03 or len(L) < 2 else cv2.addWeighted(L[a], 1 - u, L[min(a + 1, len(L) - 1)], u, 0)
    e = max(W / w, H / h) * cam.get("zoom", 1.); c, n = math.cos(math.radians(cam.get("rot", 0))), math.sin(math.radians(cam.get("rot", 0))); dx, dy = (GX - W / 2) / e, (GY - H / 2) / e; ux, uy = c * dx + n * dy, -n * dx + c * dy; cx, cy = cam.get("cx", .5) * w, cam.get("cy", .5) * h; k = cam.get("avance", 0.); px, py = cam.get("px", 0.) * w, cam.get("py", 0.) * h; X, Y = np.float32(cx + ux), np.float32(cy + uy); f3 = np.float32
    if k or px or py:
        for _ in range(4): d = cv2.remap(z, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - .35; q = 1 + k * d; X, Y = f3(cx + ux / q - px * d), f3(cy + uy / q - py * d)
    b = BR[int(t * 10) % 4] * (.30 / max(.6, cam.get("zoom", 1.))); return cv2.remap(im, f3(X + b[..., 0]), f3(Y + b[..., 1]), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def filer(D, f, t, chemin, dt=1 / IPS, n=3):  # flou de bougé : plusieurs instants par image quand la caméra va vite
    a, b = chemin(t), chemin(t + dt); v = abs(b.get("zoom", 1) / a.get("zoom", 1) - 1) * 6 + (abs(b.get("cx", .5) - a.get("cx", .5)) + abs(b.get("cy", .5) - a.get("cy", .5))) * 14 * a.get("zoom", 1); n = 1 if v < .12 else n if v < .8 else n + 3
    return sum(vue(D, f, t, chemin(t + dt * .7 * i / n)) for i in range(n)) / n
def _poly(m, P, g=255): cv2.fillPoly(m, [np.int32(np.round(np.float32(P) * 16))], g, cv2.LINE_AA, 4)
def corbeaux(im, t, n=9, g=1, vit=1., cible=(.5, .45), taille=1.):  # ils viennent du fond et nous frôlent
    r = np.random.default_rng(g)
    for k in range(n):
        p, a, dist, f0, tr = r.random(), r.uniform(0, 2 * math.pi), r.uniform(.25, 1.), r.uniform(5, 8), r.uniform(.8, 1.3); q = (p + t * .75 * vit * tr) % 1.; s = .05 * math.exp(q * 3.6) * taille; x = cible[0] * W + math.cos(a) * dist * s * 720 + 30 * math.sin(t * 3 + k); y = cible[1] * H + math.sin(a) * dist * s * 640 - 40 * q
        S = s * 150
        if S < 5 or x < -S * 2 or x > W + S * 2 or y < -S * 2 or y > H + S * 2: continue
        b = math.sin(t * f0 * 2.2 + k * 1.7); R = 0.35 * math.sin(k * 2.2 + t); c, d = math.cos(R), math.sin(R); T = lambda L: [(x + S * (c * u - d * v), y + S * (d * u + c * v)) for u, v in L]; m = np.zeros((H, W), np.uint8)
        _poly(m, T([(-.30, .02), (-.12, -.09), (.14, -.08), (.30, -.03), (.42, .02), (.28, .06), (.05, .12), (-.2, .09), (-.5, .12), (-.46, .02)]))
        for sg in (-1, 1): e = b * .75 * (1 if sg < 0 else .82); _poly(m, T([(.12, -.02), (.02 + .05 * sg, -.30 * e - .06), (-.05 + .22 * sg, -.78 * e), (-.12 + .52 * sg, -1.02 * e + .05), (-.16 + .38 * sg, -.78 * e + .13), (-.2 + .36 * sg, -.6 * e + .16), (-.2 + .2 * sg, -.42 * e + .14), (-.18, .04)]))
        if s > .75: m = cv2.GaussianBlur(m, (0, 0), min(16, 7 * (s - .7) + 1))
        o = m.astype(np.float32)[..., None] / 255 * borne((1.0 - q) * 9); im = im * (1 - o * .97) + np.float32([10, 11, 9]) * o * .97
    return im
def braises(im, t, n=70, g=2, vit=1.):
    r = np.random.default_rng(g); l = np.zeros((H // 2, W // 2, 3), np.float32)
    for k in range(n):
        x0, y0, v, s, p = r.random() * W, r.random() * H, r.uniform(120, 420) * vit, r.uniform(1, 3.6), r.uniform(0, 6); y = (y0 - v * t) % (H + 80) - 40; x = (x0 + 70 * math.sin(t * 1.7 + p) + 90 * t * vit) % W; f = .55 + .45 * math.sin(t * 9 + p); cv2.line(l, (int(x / 2), int(y / 2)), (int(x / 2 - 3), int(y / 2 + s * 3)), (40 * f, 130 * f, 255 * f), max(1, int(s * .7)), cv2.LINE_AA)
    return im + cv2.resize(l + cv2.GaussianBlur(l, (0, 0), 6) * 1.6, (W, H)) * .9
def fumee(im, t, force=.35, g=0, coul=(46, 50, 40), vx=60, vy=-25):
    a = np.zeros((H, W), np.float32)
    for k, (F, q) in enumerate(zip(FUM, (.5, .32, .18))): x, y = int((g * 97 + vx * t * (1 + k)) % 400), int((g * 61 + vy * t * (1 + k)) % 400); a += F[y:y + H, x:x + W] * q
    a = np.clip((a - .42) * 3.2, 0, 1)[..., None] * force; return im * (1 - a) + np.float32(coul) * a
def eclats(im, t, n=70, g=3, centre=(.35, .4), vit=1.):
    r = np.random.default_rng(g)
    for k in range(n):
        a, v, s, w, p = r.uniform(0, 6.283), r.uniform(300, 2100) * vit, r.uniform(8, 52), r.uniform(-14, 14), r.uniform(0, 6); z = 1 + t * 1.9; x, y = centre[0] * W + math.cos(a) * v * t * z, centre[1] * H + math.sin(a) * v * t * z + 500 * t * t; S = s * z
        if not (-90 < x < W + 90 and -90 < y < H + 90): continue
        f = abs(math.cos(w * t + p)); P = [(x + S * math.cos(q + w * t * .4 + p), y + S * f * math.sin(q + w * t * .4 + p)) for q in (0, 1.9 + .5 * f, 3.9)]; m = np.zeros((H, W), np.uint8) if False else None; c = 150 + 95 * f; Q = np.int32(np.float32(P) * 16); cv2.fillPoly(im, [Q], (c * .98, c, c * .92), cv2.LINE_AA, 4); cv2.polylines(im, [Q], True, (10, 10, 10), 2, cv2.LINE_AA, 4)
    return im
def traits(im, t, force=.8, n=130, centre=(.5, .45)):  # lignes de vitesse griffées
    r = np.random.default_rng(int(t * 12)); m = np.zeros((H, W), np.uint8)
    for _ in range(n): a, d, l = r.uniform(0, 6.283), r.uniform(520, 900), r.uniform(200, 900); c, s = math.cos(a), math.sin(a) * 1.35; x, y = centre[0] * W, centre[1] * H; cv2.line(m, (int(x + c * d), int(y + s * d)), (int(x + c * (d + l)), int(y + s * (d + l))), 255, int(r.integers(1, 6)), cv2.LINE_AA)
    o = m[..., None].astype(np.float32) / 255 * force; return im * (1 - o) + np.float32([12, 13, 11]) * o
def fil(im, t, P, ep=9, vib=0.):  # le fil rouge, au premier plan
    q = np.linspace(0, 1, 90); P = np.float32(P) * (W, H); a, b, c = P; X = np.outer((1 - q) ** 2, a) + np.outer(2 * q * (1 - q), b) + np.outer(q ** 2, c); n = np.float32([-(c - a)[1], (c - a)[0]]); n /= np.hypot(*n) + 1e-6; X += np.outer(np.sin(q * 3.1416) * np.sin(q * 25 + t * 95) * vib, n); I = np.int32(X * 16); e = np.linspace(ep, ep * .45, 90)
    for k in range(89): cv2.line(im, tuple(map(int, I[k])), tuple(map(int, I[k + 1])), (8, 6, 22), int(e[k] + 5), cv2.LINE_AA, 4)
    for k in range(89): cv2.line(im, tuple(map(int, I[k])), tuple(map(int, I[k + 1])), (38, 22, 215), max(1, int(e[k])), cv2.LINE_AA, 4)
    for k in range(0, 89, 3): cv2.line(im, tuple(map(int, I[k])), tuple(map(int, I[k + 1])), (90, 70, 250), max(1, int(e[k] * .3)), cv2.LINE_AA, 4)
    return im
GR = [cv2.resize(cv2.GaussianBlur(_r.normal(0, 1, (960, 540)).astype(np.float32), (0, 0), .8), (W, H))[..., None] * 7 for _ in range(6)]; VI = (1 - .32 * np.clip(np.hypot((GX - W / 2) / 740, (GY - H / 2) / 1200) - .5, 0, 1))[..., None]
def finir(im, k):
    im = im + .3 * (im - cv2.GaussianBlur(im, (0, 0), 2.2)); m = np.clip((im[..., 2] - np.maximum(im[..., 0], im[..., 1]) * 1.75 - 18) / 50, 0, 1)[..., None]; im = im * (1 - m) + m * np.stack([im[..., 0] * .75, im[..., 1] * .55, np.minimum(255, im[..., 2] * 1.35 + 12)], 2); return np.clip(im * VI + GR[k % 6], 0, 255).astype(np.uint8)
