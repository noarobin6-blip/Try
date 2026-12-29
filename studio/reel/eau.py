"""Eau en apesanteur vue de l'intérieur d'un casque : une nappe qui rampe depuis les bords, réfracte l'image et brille."""
import numpy as np, cv2
def _bruit(h, w, f, seed):
    r = np.random.default_rng(seed); g = r.random((int(h / f) + 4, int(w / f) + 4)).astype(np.float32); return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
class Eau:
    def __init__(s, W, H, seed=3):
        s.W, s.H, s.w, s.h = W, H, W // 3, H // 3; y, x = np.mgrid[0:s.h, 0:s.w].astype(np.float32); s.x, s.y = x, y
        s.n = [_bruit(s.h * 2, s.w * 2, f, seed + k) for k, f in enumerate((120, 62, 30))]
        cx, cy = s.w * .52, s.h * .47; s.d = np.float32(1) * np.sqrt(((x - cx) / (s.w * .60)) ** 2 + ((y - cy) / (s.h * .56)) ** 2) + .16 * ((y - cy) / s.h)
        r = np.random.default_rng(seed + 9); s.g = [(r.uniform(.15, .85), r.uniform(.12, .85), r.uniform(6, 17), r.uniform(-7, 7), r.uniform(-9, 3), r.uniform(0, 6)) for _ in range(15)]
        s.X, s.Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    def champ(s, t, niveau):
        f = np.zeros((s.h, s.w), np.float32)
        for k, (n, v, a) in enumerate(zip(s.n, (9, 15, 22), (.50, .26, .10))):
            dx, dy = (s.w * .5 + s.w * .4 * np.sin(t * v / 260 + k)), (s.h * .5 + s.h * .4 * np.cos(t * v / 300 + 2 * k)); M = np.float32([[1, 0, -dx], [0, 1, -dy]]); f += a * (cv2.warpAffine(n, M, (s.w, s.h), borderMode=cv2.BORDER_REFLECT) - .5)
        e = s.d + f - (1.32 - 1.12 * niveau); m = np.clip(e / .16, 0, 1); ep = np.sqrt(np.clip(1 - (1 - m) ** 2, 0, 1))
        for (gx, gy, r, vx, vy, p) in s.g:
            a = np.clip(niveau * 2.2 - .1, 0, 1); r = r * a
            if r < 1.5: continue
            X = (gx * s.w + vx * t + 2 * np.sin(t * 2 + p)) % s.w; Y = (gy * s.h + vy * t) % s.h; q = 1 + .10 * np.sin(t * 5 + p); D = ((s.x - X) / (r * q)) ** 2 + ((s.y - Y) * q / r) ** 2; ep = np.maximum(ep, np.sqrt(np.clip(1 - D, 0, 1)) * .9)
        return cv2.GaussianBlur(ep.astype(np.float32), (0, 0), 1.6)
    def __call__(s, img, t, niveau, flou=0.):
        if niveau <= 0: return img
        ep = cv2.resize(s.champ(t, niveau), (s.W, s.H), interpolation=cv2.INTER_CUBIC); ep = cv2.GaussianBlur(ep, (0, 0), 3)
        gx, gy = cv2.Sobel(ep, cv2.CV_32F, 1, 0, ksize=5) / 48, cv2.Sobel(ep, cv2.CV_32F, 0, 1, ksize=5) / 48; o = 1500
        base = cv2.GaussianBlur(img, (0, 0), 2 + 9 * flou) if flou else cv2.GaussianBlur(img, (0, 0), 2.2)
        m = np.clip(ep * 6, 0, 1)[..., None]
        ond = 10 * ep; X = s.X - gx * o + ond * np.sin(s.Y / 90 + t * 1.6); Y = s.Y - gy * o + ond * np.cos(s.X / 80 + t * 1.3)
        r = cv2.remap(base, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        n = np.sqrt((gx * 60) ** 2 + (gy * 60) ** 2 + 1); l = np.clip((-gx * 60 * .45 - gy * 60 * .75 + .55) / n / 1.02, 0, 1); sp = l ** 26; bord = np.clip(np.hypot(gx, gy) * 26, 0, 1)
        r = r * (1 - .42 * bord[..., None]) * np.float32([1.03, 1.0, .93]) + 235 * (sp * np.clip(np.hypot(gx, gy) * 60, 0, 1))[..., None]
        return np.clip(img * (1 - m) + r * m, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    import sys, time; i = cv2.imread(sys.argv[1]); h, w = i.shape[:2]; c = int(h * 9 / 16); i = cv2.resize(i[:, (w - c) // 2:(w + c) // 2], (1080, 1920), interpolation=cv2.INTER_CUBIC); E = Eau(1080, 1920); a = time.time()
    cv2.imwrite(sys.argv[2], cv2.resize(np.hstack([E(i, 1 + 2 * k, k / 4 + .05, .5 * (k > 2)) for k in range(5)]), None, fx=.36, fy=.36, interpolation=cv2.INTER_AREA)); print(time.time() - a)
