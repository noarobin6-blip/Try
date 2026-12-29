"""Sculpture par champs de distance : cheval et enfants en volumes fondus, maillés à chaque pose. Unités : mètres, z vers le haut, x vers l'avant."""
import numpy as np
from skimage.measure import marching_cubes


def cone(P, a, b, ra, rb, ly=1.0):
    """Cône arrondi de a à b ; ly < 1 aplatit en largeur."""
    a, b = np.array(a, float), np.array(b, float); q = P - a; d = b - a; s = np.array([1, 1 / ly, 1]); q = q * [1, 1, 1]
    h = np.clip((q @ d) / (d @ d), 0, 1); r = ra + (rb - ra) * h
    return (np.linalg.norm((q - h[:, None] * d) * s, axis=1) - r) * min(1, ly ** .5)


def boule(P, c, r):
    k = (P - np.array(c, float)) / np.array(r, float); n = np.linalg.norm(k, axis=1); return (n - 1) * min(r)


def union(L, k):
    d = L[0]
    for e in L[1:]:
        h = np.clip(.5 + .5 * (d - e) / k, 0, 1); d = d * (1 - h) + e * h - k * h * (1 - h)
    return d


def creuse(d, e, k):
    h = np.clip(.5 - .5 * (d + e) / k, 0, 1); return d * (1 - h) - e * h + k * h * (1 - h)


def mailler(f, mini, maxi, pas):
    """Maille f par blocs : seuls les voisinages de la surface sont évalués finement."""
    mini, maxi = np.array(mini, float), np.array(maxi, float); g = pas * 4; n = np.ceil((maxi - mini) / g).astype(int) + 1
    ax = [mini[i] + g * np.arange(n[i]) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1); D = f(G.reshape(-1, 3)).reshape(n)
    F = np.repeat(np.repeat(np.repeat(D, 4, 0), 4, 1), 4, 2).astype(np.float32); pr = np.abs(F) < g * 2.4; I = np.argwhere(pr)
    V = mini + I * pas; v = np.concatenate([f(V[i:i + 400000]) for i in range(0, len(V), 400000)]); F[pr] = v
    s, t, _, _ = marching_cubes(F, 0.0); return s * pas + mini, t[:, ::-1]


def appui(p, foulee, leve):
    p %= 1
    if p < .6: return foulee * (.5 - p / .6), 0.0
    u = (p - .6) / .4; e = u * u * (3 - 2 * u); return foulee * (e - .5), leve * np.sin(np.pi * u)


def genou(a, b, l0, l1, sens):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = min(np.linalg.norm(d), (l0 + l1) * .999); u = d / np.linalg.norm(d); x = (l0 ** 2 - l1 ** 2 + L * L) / (2 * L); h = np.sqrt(max(0, l0 ** 2 - x * x)); n = np.array([-u[2], 0, u[0]]) * sens; return a + u * x + n * h


def cheval(m=None, ext=0.0, baisse=0.0, foulee=.46, tour=0.0, galop=False):
    """Renvoie (f, boîte, repères). ext allonge le dos ; m est la phase du pas."""
    e = ext; R = {}
    pattes = [(0.30, .15, 0.00, 0), (0.30, -.15, .50, 0), (-1.00 - e, .16, .72, 1), (-1.00 - e, -.16, .22, 1)]
    if galop: pattes = [(.30, .15, .52, 0), (.30, -.15, .64, 0), (-1.0, .16, .0, 1), (-1.0, -.16, .13, 1)]
    q = int(round(e / 1.7))
    for i in range(1, q + 1):
        x = .30 - i * (1.30 + e) / (q + 1); pattes += [(x, .16, .31 * i, i % 2), (x, -.16, .31 * i + .5, i % 2)]
    T = np.array([.80, 0, 2.06 - baisse]); N = np.array([.60, 0, 1.70 - baisse * .6]); mz = np.array([1.20, tour * .3, 1.50 - baisse * 1.15]); R.update(toupet=T, nuque=N, museau=mz)
    hoof = []

    def f(P):
        A = np.abs(P * [1, 1, 1]); A[:, 0] = P[:, 0]; A[:, 2] = P[:, 2]
        tr = [boule(P, (.12, 0, 1.14), (.44, .27, .37)), boule(P, (.33, 0, 1.13), (.23, .24, .31)), boule(P, (-.98 - e, 0, 1.20), (.42, .30, .34)), cone(P, (.10, 0, 1.43), (-.26, 0, 1.40), .10, .11, .8)]
        n = max(1, int(np.ceil((.75 + e) / .55)))
        for i in range(n + 1): x = -.12 - i * (.72 + e) / n; tr.append(boule(P, (x, 0, 1.13 - .015 * np.sin(np.pi * i / n)), (.46, .285, .335)))
        tr += [boule(A, (.30, .19, 1.05), (.17, .10, .25)), boule(A, (-1.03 - e, .20, 1.08), (.25, .12, .29))]
        d = union(tr, .09)
        cou = union([cone(P, (.20, 0, 1.28), N + [-.03, 0, .0], .28, .175, .50), cone(P, N + [-.03, 0, 0], T + [-.02, 0, -.03], .175, .118, .56), cone(P, (.30, 0, 1.12), N + [.07, 0, -.10], .20, .115, .56), cone(P, N + [.07, 0, -.10], T + [.07, 0, -.17], .115, .085, .6)], .08); d = union([d, cou], .11)
        u = (mz - T) / np.linalg.norm(mz - T); g_ = np.array([u[2], 0, -u[0]]); l = np.linalg.norm(mz - T); q = lambda a, b, y=0.0: T + u * a * l + g_ * b + [0, y, 0]  # a : le long de la tête ; b : vers la gorge
        tete = union([cone(P, q(-.02, .0), q(.45, .012), .112, .084, .72), cone(P, q(.45, .012), q(.93, .010), .084, .060, .72), boule(A, q(.30, .085, .036), (.118, .046, .128)), cone(A, q(.34, .125, .030), q(.88, .052, .010), .058, .032, .72), boule(P, q(.965, .010), (.052, .050, .056)), boule(A, q(.955, -.012, .026), (.034, .022, .036)), boule(P, q(.925, .060), (.040, .032, .028))], .030)
        o = q(.30, -.018, .072); tete = union([tete, boule(A, o + u * .002 + g_ * -.014 + [0, -.006, 0], (.052, .022, .024)), boule(A, o + u * .004 + g_ * .022 + [0, -.008, 0], (.044, .018, .016)), cone(A, q(.34, .022, .070), q(.62, .030, .046), .014, .008)], .024)
        for k in (-1, 1): a = q(-.05, -.070, k * .054); b = a + np.array([-.012, k * .020, .075]); e_ = b + np.array([.030, k * .006, .095]); tete = union([tete, cone(P, a, b, .034, .034, .8), cone(P, b, e_, .032, .006, .7)], .014); tete = creuse(tete, cone(P, a + [.022, k * .004, .03], b + [.030, k * .004, .04], .012, .013, .7), .010)
        tete = creuse(tete, boule(A, o + [0, .020, 0], (.027, .020, .018)), .010); tete = union([tete, boule(A, q(.955, -.020, .036), (.030, .016, .026))], .014); tete = creuse(tete, boule(A, q(.965, -.018, .054), (.022, .016, .013)), .006); tete = creuse(tete, cone(A, q(1.0, .052, .02), q(.80, .066, .052), .0045, .0035), .006)
        d = union([d, tete], .05)
        for x, y, ph, ar in pattes:
            if m is None: dx, dz = ((-.05 if y < 0 else .20) if ar else (.03 if y < 0 else -.17)), 0  # à l'arrêt, pattes décalées
            elif galop: k_ = 2 * np.pi * (m + ph); dx, dz = .62 * np.cos(k_) + (.10 if not ar else -.06), max(0, .30 * np.sin(k_) + .10)
            else: dx, dz = appui(m + ph, foulee, .17)
            if ar: H = np.array([x, y, 1.02]); pied = np.array([x - .10 + dx, y, .13 + dz]); g = np.array([x + .13 + dx * .25, y * 1.05, .80 + dz * .25]); j = genou(g, pied, .345, .395, 1); L = [cone(P, H, g, .20, .125, .75), cone(P, g, j, .118, .052, .8), boule(P, j + [-.03, 0, .02], (.045, .034, .055)), cone(P, j, pied, .042, .034, .8), boule(P, pied, (.043, .038, .045)), cone(P, pied, pied + [.055, 0, -.085], .034, .036)]
            else: H = np.array([x, y, 1.02]); pied = np.array([x + .01 + dx, y, .13 + dz]); j = genou(H, pied, .50, .42, 1); L = [cone(P, H, j, .125, .054, .8), boule(P, j + [.012, 0, 0], (.052, .046, .062)), cone(P, j, pied, .040, .034, .8), boule(P, pied, (.043, .038, .045)), cone(P, pied, pied + [.055, 0, -.085], .034, .036)]
            d = union([d, union(L, .035)], .06); s = pied + [.075, 0, -.10]; d = union([d, np.maximum(cone(P, s + [-.012, 0, .035], s + [0, 0, -.02], .043, .062), -(P[:, 2] - (s[2] - .025)))], .012)
        return d
    u_ = (mz - T) / np.linalg.norm(mz - T); R["oeil"] = T + (mz - T) * .30 + np.array([u_[2], 0, -u_[0]]) * -.018; return f, ((-1.75 - e, -.42, -.03), (1.42, .42, 2.45)), R


def enfant(p=0.0, bras=(.40, .0, .42), tete=0.0, tresse=False, casquette=False, h=1.0):
    """Assis à califourchon, origine à l'assise."""
    def f(P):
        A = P.copy(); A[:, 1] = np.abs(P[:, 1]); c, s = np.cos(p), np.sin(p); Q = A.copy(); Q[:, 0] = c * A[:, 0] - s * A[:, 2]; Q[:, 2] = s * A[:, 0] + c * A[:, 2]; Q /= h; A = A / h
        d = union([boule(Q, (0, 0, .10), (.13, .15, .13)), cone(Q, (0, 0, .12), (.01, 0, .40), .125, .105, 1.12), boule(Q, (.0, .09, .43), (.075, .075, .06))], .05)
        d = union([d, cone(Q, (0, .135, .42), (.13, .16, .27), .044, .036), cone(Q, (.13, .16, .27), (.31, .05, .26), .036, .026), boule(Q, (.33, .035, .26), (.032, .026, .030))], .025)
        d = union([d, cone(A, (.02, .13, .04), (.20, .30, -.12), .082, .058), cone(A, (.20, .30, -.12), (.13, .31, -.44), .052, .034), cone(A, (.12, .31, -.47), (.25, .32, -.50), .034, .030)], .03)
        ct, st = np.cos(tete), np.sin(tete); K = Q - [.02, 0, .50]; X = K.copy(); X[:, 0] = ct * K[:, 0] + st * K[:, 1]; X[:, 1] = np.abs(-st * K[:, 0] + ct * K[:, 1])
        t = union([cone(X, (0, 0, -.06), (.01, 0, .04), .040, .040), boule(X, (.0, 0, .150), (.098, .080, .112)), boule(X, (.035, 0, .092), (.066, .054, .066)), cone(X, (.088, 0, .150), (.108, 0, .118), .012, .016), boule(X, (.082, 0, .078), (.018, .022, .010)), boule(X, (.072, 0, .050), (.024, .026, .020)), boule(X, (-.005, .080, .135), (.020, .012, .030))], .022); t = creuse(t, boule(X, (.092, .032, .148), (.020, .018, .012)), .012)
        ch = union([boule(X, (-.022, 0, .168), (.108, .094, .116)), boule(X, (-.055, 0, .095), (.075, .080, .10))], .03); ch = np.maximum(ch, -boule(X, (.10, 0, .095), (.105, .070, .100))); t = union([t, ch], .010)
        if casquette: t = union([t, boule(X, (-.01, 0, .225), (.128, .120, .058)), boule(X, (.095, 0, .200), (.075, .078, .014))], .015)
        if tresse: t = union([t, cone(X, (-.05, .085, .09), (-.07, .115, -.10), .028, .014)], .015)
        return union([d, t], .02) * h
    return f, ((-.24 * h, -.44 * h, -.60 * h), (.46 * h, .44 * h, .86 * h))
