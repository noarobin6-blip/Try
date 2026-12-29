"""Montage de « Noyé dans l'espace » : vraies images de la NASA, photos mises en relief, eau reconstituée, schéma, rapport d'enquête.
python3 film_casque.py vues <sortie.jpg> t1 t2…   |   rendu <sortie.mp4> <image début> <image fin>"""
import json, math, os, subprocess, sys
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from eau import Eau
cv2.setNumThreads(int(os.environ.get("FILS", 1)))
S = Path(os.environ.get("SOURCES", "/tmp/claude-0/s/429534458575/scratchpad")); D = Path(__file__).resolve().parents[2] / "sorties/histoires/casque"
W, H, IPS = 1080, 1920, 30; T = json.loads((D / "temps.json").read_text()); V = {e["k"]: e for e in T["ev"] if e["g"] == "v"}; RA = [e for e in T["ev"] if e["g"] == "r"]; A = next(e for e in T["ev"] if e["g"] == "a")["t"]
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); EAU = {k: Eau(W, H, k) for k in (3, 8, 21)}
borne = lambda x: max(0., min(1., x)); doux = lambda x: (lambda x: x * x * (3 - 2 * x))(borne(x)); mel = lambda a, b, x: a + (b - a) * x
def mot(k, m, defaut=0.):  # instant où un mot est prononcé
    for g in V[k]["mots"]:
        if m in g["m"]: return g["t"] + (g["f"] - g["t"]) * g["m"].index(m) / max(1, len(g["m"]))
    return V[k]["t"] + defaut * V[k]["d"]
def pol(p, t): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/{p}.otf", t)
class Film:  # lecture d'un extrait, image par image, dans l'ordre
    def __init__(s, f, ss, vf="", w=0, h=0): s.f, s.ss, s.vf, s.w, s.h, s.p, s.n = str(f), ss, vf, w, h, None, -1
    def a(s, t):
        n = max(0, int(t * IPS))
        if s.p is None or n < s.n or n > s.n + 90:
            if s.p: s.p.kill()
            vf = ",".join(x for x in (s.vf, f"fps={IPS}", f"scale={s.w}:{s.h}:flags=lanczos") if x); s.p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-ss", f"{s.ss + n / IPS:.3f}", "-i", s.f, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); s.n = n - 1
        while s.n < n:
            b = s.p.stdout.read(s.w * s.h * 3)
            if len(b) < s.w * s.h * 3: break
            s.im = np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3); s.n += 1
        return s.im
def derive(t, a=1., g=0): return a * (6 * math.sin(t * 1.1 + g) + 3 * math.sin(t * 2.7 + 2 * g)), a * (5 * math.cos(t * .9 + g) + 3 * math.sin(t * 2.2 + g))
def cadre(im, cx, cy, z, dx=0, dy=0, rot=0., bord=None):  # cadre plein écran : cx,cy dans l'image (0-1), z = largeur visible / largeur couvrante
    h, w = im.shape[:2]; e = max(W / w, H / h) / z; M = cv2.getRotationMatrix2D((cx * w, cy * h), rot, e); M[0, 2] += W / 2 - cx * w + dx; M[1, 2] += H / 2 - cy * h + dy; return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if e > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT if bord is None else cv2.BORDER_CONSTANT, borderValue=bord or 0)
@lru_cache(8)
def photo(n):
    i = cv2.imread(str(S / "ph" / (n + ".jpg"))); m = max(i.shape[:2])
    if m > 3400: i = cv2.resize(i, None, fx=3400 / m, fy=3400 / m, interpolation=cv2.INTER_AREA)
    z = cv2.imread(str(S / "ph" / (n + "_z.png")), 0); z = cv2.GaussianBlur(cv2.resize(z, (i.shape[1], i.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), 9) if z is not None else np.zeros(i.shape[:2], np.uint8); return i, z
def relief(n, a, b, force=34, foyer=.5, rot=(0, 0)):  # a, b = (cx, cy, z) début et fin ; la caméra se déplace vraiment autour du sujet
    i, z = photo(n); h, w = i.shape[:2]
    def f(u, t):
        q = doux(u) * .6 + u * .4; cx, cy, zo = (mel(p, r, q) for p, r in zip(a, b)); dx, dy = derive(t, .5, len(n)); im = cadre(i, cx, cy, zo, dx, dy, mel(*rot, q)); p = cadre(z, cx, cy, zo, dx, dy, mel(*rot, q)).astype(np.float32) / 255 - foyer
        s = (q - .5) * 2; k = 1 + .045 * s * p; X = (GX - W / 2) / k + W / 2 + force * s * p; Y = (GY - H / 2) / k + H / 2 + force * .25 * s * p; return cv2.remap(im, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return f
def archive(f, ss, coupe, z=(1., 1.08), cy=.44, px=.5, vit=1.):  # image d'archive : fenêtre nette, fond étendu et flou
    F = Film(f, ss, coupe, *((1200, 1350) if True else ()))
    def g(u, t):
        im = F.a(t * vit); b = cv2.resize(im, (108, 192), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.GaussianBlur(b, (0, 0), 7), (W, H), interpolation=cv2.INTER_CUBIC); b = (b * .33).astype(np.uint8); zo = mel(*z, u); w, h = int(W / 1200 * 1200 * zo), 0; e = zo * 1.0; dx, dy = derive(t, .5); M = np.float32([[e, 0, W / 2 - px * 1200 * e + dx], [0, e, H * cy - 675 * e + dy]]); v = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC); m = np.zeros((H, W), np.float32); y0, y1 = int(H * cy - 675), int(H * cy + 675); m[max(0, y0):y1] = 1; m = cv2.GaussianBlur(m, (1, 91), 0)[..., None]; return (b * (1 - m) + v * m).astype(np.uint8)
    return g
CAB = "crop=640:720:{x}:0"
def cabine(ss, x=320, **k): return archive(S / "nasa/malf.mov", ss, f"crop=640:720:{x}:0", **k)
def casquecam(ss, x=300, **k): return archive(S / "nasa/malf.mov", ss, f"crop=640:720:{x}:0,hue=s=0.22,eq=contrast=1.08", **k)
def hd(n, ss=0, cx=.5, cy=.5, z=(1., .9), vit=1., rot=(0, 0)):
    f = S / "hd" / (n + ".mp4")
    if not f.exists(): print("manque", n, file=sys.stderr); return noir
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout.strip().split(",")[:2]); F = Film(f, ss, "", w, h)
    def g(u, t): dx, dy = derive(t, .6); return cadre(F.a(t * vit), cx, cy, mel(*z, u), dx, dy, mel(*rot, u))
    return g
def noye(fond, n0, n1, g=3, t0=0., flou=(0., 0.), nuit=(1., 1.), teinte=(1, 1, 1)):
    def f(u, t): im = EAU[g](fond(u, t), t0 + t, mel(n0, n1, u), mel(*flou, u)); k = mel(*nuit, u); return np.clip(im * (np.float32(teinte) * k), 0, 255).astype(np.uint8) if k != 1 or teinte != (1, 1, 1) else im
    return f
def noir(u, t): return np.zeros((H, W, 3), np.uint8) + np.uint8([9, 6, 5])
# ---- schéma : profil dans le casque
def courbe(P, n=24):
    P = np.float32(P); o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n): x = k / n; o.append(.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ** 3))
    return np.float32(o + [P[-1]])
PROFIL = courbe([(-70, 330), (-78, 250), (-128, 190), (-168, 90), (-176, -30), (-140, -140), (-50, -205), (60, -200), (138, -140), (160, -60), (156, -28), (178, 22), (206, 62), (190, 82), (168, 90), (180, 116), (168, 134), (176, 158), (160, 184), (150, 222), (100, 240), (52, 226), (40, 262), (50, 330)])
def schema(niv, tuba=lambda u: 0., rot=0.):
    r = np.random.default_rng(2); g = [(r.uniform(-1, 1), r.uniform(0, 6), r.uniform(.6, 1.4)) for _ in range(9)]
    def f(u, t):
        q = 2; im = np.zeros((H, W, 3), np.uint8); im[:] = (17, 10, 7); cv2.circle(im, (540, 830), 760, (30, 19, 12), -1, cv2.LINE_AA); im = cv2.GaussianBlur(cv2.resize(im, (270, 480)), (0, 0), 40); im = cv2.resize(im, (W, H)); e = 1.42 + .06 * u; ox, oy = 520, 800; P = lambda p: np.int32((np.float32(p) * e + (ox, oy)) * 16); L = (238, 226, 214)
        n = niv(u); cas = np.zeros((H, W), np.uint8); cv2.ellipse(cas, (int(ox + 10 * e), int(oy + 10 * e)), (int(300 * e), int(318 * e)), 0, 0, 360, 255, -1, cv2.LINE_AA); tete = np.zeros((H, W), np.uint8); cv2.fillPoly(tete, [P(PROFIL)], 255, cv2.LINE_AA, 4)
        d = cv2.distanceTransform(255 - tete, cv2.DIST_L2, 5) / e; ang = np.arctan2((GY - oy) / e - 30, (GX - ox) / e); av = np.abs(np.angle(np.exp(1j * (ang - math.radians(172))))) ; front = n * 3.5; ep = (18 + 74 * np.clip(n * 1.25, 0, 1)) * np.clip((front - av) / .5, 0, 1) ** .55 * (1 + .13 * np.sin(ang * 5 + t * 2) + .08 * np.sin(ang * 9 - t * 3)); m = np.clip((ep - d) / 2.2 + .5, 0, 1) * (cas / 255.) * (1 - tete / 255.) * ((GY - oy) / e < 262); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)
        b = np.clip(1 - np.abs(ep - d - 7) / 7, 0, 1) * m; c = np.float32([214, 150, 58]) * (.62 + .22 * np.clip(1 - d / 60, 0, 1))[..., None]; im = im * (1 - .88 * m[..., None]) + c * .88 * m[..., None] + np.float32([255, 236, 196]) * (b * .75)[..., None]; im = np.clip(im, 0, 255).astype(np.uint8)
        im = np.where((tete > 0)[..., None], cv2.addWeighted(im, .35, np.full_like(im, (40, 27, 19)), .65, 0), im); im = np.ascontiguousarray(im)
        cv2.polylines(im, [P(PROFIL)], False, L, 5, cv2.LINE_AA, 4); cv2.ellipse(im, (int(ox + 10 * e), int(oy + 10 * e)), (int(300 * e), int(318 * e)), 0, 118, 422, (214, 190, 160), 4, cv2.LINE_AA); cv2.ellipse(im, (int(ox + 10 * e), int(oy + 10 * e)), (int(284 * e), int(302 * e)), 0, 292, 378, (120, 96, 74), 2, cv2.LINE_AA)
        for y in (318, 344): cv2.line(im, tuple(np.int32(np.float32((-205, y)) * e + (ox, oy))), tuple(np.int32(np.float32((225, y)) * e + (ox, oy))), (214, 190, 160), 4, cv2.LINE_AA)
        cv2.polylines(im, [P(courbe([(108, -34), (128, -44), (148, -34)]))], False, L, 5, cv2.LINE_AA, 4); cv2.polylines(im, [P(courbe([(-14, 0), (-34, -34), (-6, -52), (20, -30), (6, 8), (-10, 30)]))], False, L, 4, cv2.LINE_AA, 4)
        k = tuba(u)
        if k > 0: Q = courbe([(188, 126), (232, 140), (246, 200), (222, 280), (196, 352), (150, 420), (60, 470)]); Q = Q[:max(2, int(len(Q) * k))]; cv2.polylines(im, [P(Q)], False, (40, 150, 255), 30, cv2.LINE_AA, 4); cv2.polylines(im, [P(Q)], False, (120, 200, 255), 9, cv2.LINE_AA, 4)
        return im
    return f
# ---- rapport d'enquête : page réelle, passage surligné
def rapport(page, trad, a, b, passages):
    i = cv2.imread(str(next((S / "nasa").glob(f"rp{page}-*.png")))); h, w = i.shape[:2]
    def f(u, t):
        im = i.copy(); q = doux(u)
        for k, (x0, y0, x1, y1) in enumerate(passages):
            v = borne((t - .35 - .32 * k) / .3)
            if v > 0: x = int(mel(x0, x1, v) * w); r = im[int(y0 * h):int(y1 * h), int(x0 * w):x]; r[:] = np.minimum(r, np.uint8([70, 226, 255]))
        cx, cy, z = (mel(m, n, q) for m, n in zip(a, b)); dx, dy = derive(t, .6); im = cadre(im, cx, cy, z, dx, dy, -2.2 + .8 * u, (20, 15, 12)); g = 1 - .35 * np.clip(np.abs(GY - H * .42) / (H * .5), 0, 1) ** 2 - .55 * np.clip((GY - 1130) / 260, 0, 1); return (im * g[..., None] * np.float32([.86, .93, .97])).astype(np.uint8)
    return f
def ecrit(im, txt, x, y, p, t, c=(255, 255, 255), al=1., anc="mm", ombre=.75, esp=0):
    i = Image.new("L", (W, H), 0); ImageDraw.Draw(i).text((x, y), txt, font=pol(p, t), fill=255, anchor=anc); m = np.asarray(i, np.float32) / 255
    y0, y1 = max(0, y - 2 * t), min(H, y + 2 * t); m = m[y0:y1]; o = cv2.GaussianBlur(m, (0, 0), 13) * 1.5 + cv2.GaussianBlur(m, (0, 0), 3) * .6; o = np.clip(o, 0, 1) * ombre * al; r = im[y0:y1].astype(np.float32); r = r * (1 - o[..., None]); m = (m * al)[..., None]; im[y0:y1] = np.clip(r * (1 - m) + np.float32(c[::-1]) * m, 0, 255).astype(np.uint8)
exec((Path(__file__).with_name("plans_casque.py")).read_text())
PLANS = plans(); print(len(PLANS), "plans", file=sys.stderr)
R = np.random.default_rng(1); GR = [cv2.resize(cv2.GaussianBlur(R.normal(0, 1, (960, 540)).astype(np.float32), (0, 0), .7), (W, H))[..., None] * 9 for _ in range(6)]; VI = (1 - .42 * np.clip(np.hypot((GX - 540) / 760, (GY - 900) / 1180) - .42, 0, 1) ** 1.4)[..., None]
def image(n):
    s = n / IPS; k = max(i for i, p in enumerate(PLANS) if p[0] <= s + 1e-6); d, f, label = PLANS[k][:3]; fin = PLANS[k + 1][0] if k + 1 < len(PLANS) else T["fin"]; opt = PLANS[k][3] if len(PLANS[k]) > 3 else {}
    im = f((s - d) / (fin - d), s - d); x = im.astype(np.float32); x = x * VI
    if opt.get("etal", 1): g = x.mean(2, keepdims=True); x = g + (x - g) * .90; x = 255 * (x / 255) ** .97; x = x * np.float32([1.03, 1., .985])
    e = max(0, 1 - (s - d) / .10) * opt.get("eclair", 0); x = x + 200 * e; x += GR[n % 6] * (.35 + .65 * np.clip(x.mean(2, keepdims=True) / 90, 0, 1)); im = np.clip(x, 0, 255).astype(np.uint8)
    if opt.get("dessus"): opt["dessus"](im, (s - d) / (fin - d), s - d)
    if label: ecrit(im, label, 540, 212, "Inter-SemiBold", 29, (232, 236, 242), .95 * borne((s - d) / .15), ombre=.9)
    if opt.get("st", 1):
        for e in T["ev"]:
            if e["g"] == "r" and e["t"] - .02 <= s < e["t"] + e["d"] + .12: lg = coupe(e["st"], 24); [ecrit(im, l, 540, 1400 + 78 * j, "InterDisplay-SemiBoldItalic", 64, (150, 226, 255)) for j, l in enumerate(lg)]; ecrit(im, "RADIO D'ORIGINE", 540, 1326, "Inter-Bold", 25, (150, 226, 255), .85)
            if e["g"] == "v" and e["t"] <= s < e["t"] + e["d"] + .12:
                for g in e["mots"]:
                    if g["t"] <= s < g["f"]: a = borne((s - g["t"]) / .07 + .35); tx = g["m"]; tt = 84; larg = pol("InterDisplay-ExtraBold", tt).getlength(tx); tt = int(tt * min(1, 940 / larg)); ecrit(im, tx, 540, 1420 + int(8 * (1 - a)), "InterDisplay-ExtraBold", tt, al=a)
    return im
def coupe(t, n):
    o = [""]
    for m in t.split(): o = o[:-1] + [(o[-1] + " " + m).strip()] if len(o[-1]) + len(m) < n else o + [m]
    return ["« " + o[0]] + o[1:-1] + [o[-1] + " »"] if len(o) > 1 else ["« " + o[0] + " »"]
if sys.argv[1] == "vues":
    ts = [float(x) for x in sys.argv[3:]]; v = [cv2.resize(image(int(t * IPS)), (324, 576), interpolation=cv2.INTER_AREA) for t in ts]
    for t, i in zip(ts, v): cv2.putText(i, f"{t:.1f}", (6, 22), 0, .6, (0, 255, 255), 2, cv2.LINE_AA)
    c = 8; v += [np.zeros_like(v[0])] * (-len(v) % c); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(v[i:i + c]) for i in range(0, len(v), c)]), [cv2.IMWRITE_JPEG_QUALITY, 86])
elif sys.argv[1] == "rendu":
    a, b = int(sys.argv[3]), int(sys.argv[4]); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(IPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(image(n).tobytes())
    p.stdin.close(); p.wait()
elif sys.argv[1] == "liste": [print(round(p[0], 2), p[2]) for p in PLANS]
