"""Découpage plan par plan des histoires. Chaque réplique reçoit une ou plusieurs vues (« part » = poids de durée)."""


def P(q, x, y, cap=0, anim="calme", hum="neutre", **k):
    return {"q": q, "p": [x, y], "cap": cap, "anim": anim, "hum": hum, **k}


def V(decor, ciel, cam, *acteurs, objets=(), part=1.0, mv="avant", **k):
    return {"set": decor, "ciel": ciel, "cam": cam, "acteurs": list(acteurs), "objets": list(objets), "part": part, "mv": mv, **k}


def O(n, x, y, z=0.0, **k):
    return {"n": n, "p": [x, y, z], **k}


BANC = (-2.5, 2.6)


def odette(anim="assis", hum="triste", gris=1, **k):
    return P("odette", *BANC, 78, anim, hum, gris=gris, **k)


def table2(*plus):
    return [O("table", 0, 1.0), O("chaise", -1.3, 1.0, r=[0, 0, 90]), O("chaise", 1.3, 1.0, r=[0, 0, -90]), *plus]


CHOCO = table2(O("tasse", -0.42, 0.85, 0.97), O("tasse", 0.42, 0.85, 0.97))
DUO = [0.0, -4.9, 1.95, 0, 1.0, 1.3, 36]
G, D = -1.05, 1.05  # places de part et d'autre de la table


def couleurs():
    papi = lambda anim="assis", hum="content", **k: P("papi", G, 1.0, 62, anim, hum, **k)
    noe = lambda anim="assis", hum="content", **k: P("noe", D, 1.0, -62, anim, hum, **k)
    return [
        [V("rue", "matin", [0.3, -4.0, 1.75, -1.0, 2.8, 1.3, 30], P("h3", 0.0, 2.0, 5, "mains", "surpris", gris=[0, 1]), odette(), part=1.5, fx={"petales": [0.68, 0.5], "gris": [0, 0.55]}),
         V("rue", "matin", "gros:h3", P("h3", 0.45, 2.3, 8, "calme", "triste", gris=[0.4, 1]), part=0.8, fx={"petales": [0.5, 0.6]}),
         V("cuisine", "matin", "plongee:noe", P("noe", 0, 0.8, 0, "mains", "surpris", gris=[0.1, 0.6]), part=1.3, fx={"petales": [[0.29, 0.69], [0.72, 0.69]], "mains": [[0.29, 0.69], [0.72, 0.69]]})],
        [V("rue", "matin", "plongee:h1", P("h1", 0.2, 2.0, 0, "mains", "surpris", gris=0.45), fx={"petales": [[0.165, 0.815], [0.835, 0.815]], "mains": [[0.165, 0.815], [0.835, 0.815]]}),
         V("rue", "matin", "tresgros:h1", P("h1", 0.2, 2.0, 0, "calme", "triste", gris=[0.4, 0.8])),
         V("rue", "soir", [0, -3.4, 1.0, 0, 2.0, 1.5, 34], P("h1", 0, 2.0, 0, "baisse", "triste", gris=1), mv="arriere", fx={"gris": [0.2, 1]})],
        [V("rue", "jour", [0.5, -3.4, 1.2, 0, 3.0, 1.6, 33], P("facteur", 0, 5.0, 0, "marche", "content", vers=[0.1, 1.8]),
           P("h5", -1.35, 3.0, 60, "leve", "content"), P("h7", 1.4, 3.3, -60, "leve", "content"), fx={"fete": [0.5, 0.45], "rayons": 1})],
        [V("rue", "jour", [0.9, -0.9, 1.35, -2.3, 2.6, 1.15, 37], odette(), P("h9", -0.4, 0.9, 150, "marche", vers=[-1.0, 3.4]), part=1.1, fx={"gris": [0, 0.5]}),
         V("rue", "jour", [-0.2, 1.1, 1.35, -2.5, 2.6, 1.3, 42], odette(hum="triste"))],
        [V("rue", "matin", "moyen:noe", P("noe", 0, 2.0, 5, "leve", "content"), part=0.9),
         V("rue", "matin", "gros:noe", P("noe", 0, 2.0, -18, "parle", "content"), part=1.0),
         V("cuisine", "soir", "gros:papi", P("papi", 0, 0.8, 12, "calme", "content"), part=1.0)],
        [V("cuisine", "soir", DUO, papi(), noe(), objets=CHOCO)],
        [V("cuisine", "soir", "gros:noe", noe("assis parle"), objets=CHOCO, part=1.2),
         V("cuisine", "soir", "gros:papi", papi("assis"), objets=CHOCO, part=1.0),
         V("cuisine", "soir", [0.2, -3.6, 1.6, 0, 1.0, 1.4, 34], papi("assis parle"), noe("assis"), objets=CHOCO, part=1.1)],
        [V("rue", "jour", "plongee:noe", P("noe", 0, 2.0, 0, "mains", "surpris", gris=[0, 0.4]), fx={"petales": [[0.27, 0.68], [0.72, 0.68]], "mains": [[0.27, 0.68], [0.72, 0.68]]})],
        [V("rue", "jour", [0.0, -2.6, 1.35, 0, 2.2, 1.1, 34], P("noe", -0.62, 2.2, 45, "montre", "peur", gris=0.4), P("copain", 0.62, 2.2, -45, "calme", "content"), part=1.2),
         V("rue", "jour", [0.0, -3.3, 1.6, 0, 2.2, 1.35, 34], P("noe", -0.62, 2.2, 45, "parle", "peur", gris=0.4), P("maitresse", 0.66, 2.3, -45, "calme", "neutre"))],
        [V("rue", "soir", "moyen:noe", P("noe", 0, 2.0, 0, "mains", "triste", gris=0.65)),
         V("rue", "soir", "tresgros:noe", P("noe", 0, 2.0, 0, "calme", "triste", gris=[0.6, 0.85]), fx={"petales": [0.5, 0.6], "gris": [0.1, 0.6]})],
        [V("rue", "soir", [0.2, -3.0, 0.75, 0, 3.0, 1.2, 32], P("noe", 0, 7.0, 0, "court", "peur", gris=0.85, vers=[0, 1.2]))],
        [V("porte", "soir", [0.7, -4.6, 1.5, 0, 0.6, 1.45, 36], P("noe", 0, -0.5, 180, "frappe", gris=0.85), part=0.7),
         V("porte", "soir", "gros:papi", P("papi", 0, 0.35, 0, "calme", "neutre"), part=1.3)],
        [V("porte", "soir", "tresgros:papi", P("papi", 0, 0.35, 0, "parle", "neutre", gris=0))],
        [V("porte", "soir", "tresgros:noe", P("noe", 0, -0.5, 0, "tremble", "triste", gris=0.95), pause=0.9)],
        [V("cuisine", "nuit", [0, -4.4, 1.7, 0, 1.0, 1.4, 36], P("maman", -0.62, 1.0, 40, "parle", "triste"), P("noe", 0.62, 0.8, -40, "baisse", "triste", gris=0.95), part=0.8),
         V("memoire", "reve", [0, -8.5, 1.3, 0, 6, 4.1, 27], P("papi", 0, 9, 0, "calme", "ferme", e=6.0, z=-5.4), P("noe", 0, -0.8, 180, "calme", gris=0.95), objets=[O("eau", 0, 0)], part=1.3, ouv=6, fx={"rayons": 1}),
         V("memoire", "reve", "moyen:papi", P("papi", 0, 3.0, 0, "calme", "neutre"), objets=[O("eau", 0, 0)], part=1.1, mv="arriere", fx={"petales": [0.5, 0.35]})],
        [V("rue", "nuit", [0, -3.2, 1.5, 0, 3.0, 1.4, 34], P("noe", 0, 2.0, 180, "marche", gris=1, vers=[0, 4.4]), mv="arriere", fx={"gris": 0.75})],
        [V("porte", "matin", [0.8, -3.7, 1.25, 0, 0.4, 1.35, 38], P("noe", 0, -0.35, 180, "frappe", gris=0.95))],
        [V("porte", "matin", "moyen:noe", P("noe", 0, -0.3, 0, "leve", "content", gris=0.95), part=0.8),
         V("porte", "matin", "gros:noe", P("noe", 0, -0.3, 6, "parle", "content", gris=0.95))],
        [V("porte", "matin", "tresgros:papi", P("papi", 0, 0.35, 0, "calme", "content"))],
        [V("porte", "matin", "gros:papi", P("papi", 0, 0.35, -8, "parle", "content"))],
        [V("porte", "matin", "plongee:noe", P("noe", 0, -0.3, 0, "mains", "content", gris=[0.95, 0]), fx={"retour": [0.5, 0.66], "onde": [0.5, 0.66, 0.25, 1.1], "rayons": 1})],
        [V("porte", "nuit", [0.9, -4.6, 1.8, 0, 0.6, 1.4, 34], P("papi", 0.0, 0.35, 0, "calme", "neutre"), P("noe", -0.7, -1.0, -120, "marche", gris=0.2, vers=[-1.7, -1.5])),
         V("porte", "matin", [-0.9, -4.0, 1.3, 0, 0.6, 1.4, 36], P("noe", 0, -0.35, 180, "frappe", gris=0.7))],
        [V("porte", "jour", "gros:noe", P("noe", 0, -0.3, 10, "parle", "content", gris=0.4), part=0.8),
         V("rue", "nuit", [0, -3.6, 1.0, 0, 6, 3.3, 25], P("noe", -0.42, 1.4, 180, "calme"), P("papi", 0.42, 1.4, 180, "calme"), objets=[O("lanternes", 0, 0)], part=2.1, ouv=5, fx={"rayons": 1}),
         V("rue", "nuit", [0, 5.9, 1.5, 0, 1.4, 1.5, 36], P("noe", -0.5, 1.4, 170, "calme", "content", tete=[-14, 0, 0]), P("papi", 0.5, 1.4, 190, "calme", "content", tete=[-14, 0, 0]), objets=[O("lanternes", 0, 0)], part=1.1)],
        [V("rue", "matin", [1.1, -1.6, 1.4, -1.9, 2.7, 1.2, 35], P("noe", 0.6, 4.8, -40, "marche", "neutre", vers=[-1.25, 2.6]), odette())],
        [V("rue", "matin", [-1.55, -1.9, 1.35, -1.85, 2.5, 1.12, 40], P("noe", -1.3, 2.45, -80, "parle", "content"), odette())],
        [V("rue", "matin", [-0.35, 1.2, 1.3, -2.45, 2.6, 1.28, 46], odette("assis parle", "content", 1))],
        [V("rue", "matin", [0.6, 0.6, 1.35, -2.4, 2.6, 1.15, 40], odette("assis", "content", [1, 0]), pause=0.6, fx={"retour": [0.5, 0.55], "onde": [0.5, 0.5, 0.3, 1.2], "rayons": 1})],
        [V("rue", "matin", [-0.35, -5.4, 3.3, -0.5, 6.5, 1.7, 27], P("noe", -1.35, 2.3, -60, "leve", "content"), odette("assis", "content", 0), P("h1", 0.9, 4.2, -20, "leve", "content", gris=[1, 0]), P("h11", 0.0, 6.4, 10, "leve", "content", gris=[1, 0]),
           P("h6", 1.6, 2.4, -40, "leve", "content", gris=[1, 0]), P("h13", -1.2, 7.6, 20, "leve", "content", gris=[1, 0]), pause=0.9, fx={"onde": [0.28, 0.6, 0.02, 0.75], "fete": [0.4, 0.55], "rayons": 1})],
        [V("rue", "matin", [-1.55, -2.0, 1.35, -1.85, 2.5, 1.12, 39], P("noe", -1.3, 2.45, -45, "leve", "content"), odette("assis", "content", 0), part=1.0),
         V("rue", "soir", "gros:noe", P("noe", 0.3, 2.0, 0, "parle", "neutre"), P("h11", -0.75, 5.2, 0, "baisse", "triste", gris=1), part=1.7)],
    ]


def piece_vole(x0, y0, z0, x1, y1, z1, arc=1.0):
    return O("piece", x0, y0, z0, vers=[x1, y1, z1], arc=arc, tours=3)


def pardon():
    vic = lambda x, y, cap=0, anim="calme", hum="mechant", **k: P("victor", x, y, cap, anim, hum, **k)
    foule = lambda ys: [P(f"h{k}", x, y, cap) for k, (x, y, cap) in enumerate(ys)]
    cercle = foule([(-1.0, 2.2, 90), (1.0, 2.2, -90), (-0.75, 3.1, 140), (0.75, 3.1, -140), (0, 3.5, 180), (-1.7, 2.7, 100), (1.7, 2.7, -100),
                    (-1.5, 1.4, 70), (1.5, 1.4, -70), (-1.0, 4.3, 160), (1.0, 4.3, -160), (-2.0, 3.7, 130), (2.0, 3.7, -130), (0.1, 4.6, 180)])
    comptoir = [O("comptoir", 0.2, 1.25)]
    return [
        [V("rue", "jour", [0, -3.0, 1.6, 0, 2.2, 1.35, 33], P("h4", -0.7, 2.2, 50, "parle", "triste"), P("h2", 0.7, 2.2, -50, "calme", "content"),
           objets=[piece_vole(-0.45, 1.9, 1.0, 0.45, 1.9, 1.0, 0.9)], part=1.3),
         V("rue", "jour", "gros:h4", P("h4", -0.7, 2.2, 20, "baisse", "triste"), part=0.6),
         V("rue", "jour", [0.2, -2.6, 1.1, 0, 2.0, 0.95, 36], P("zoe", -0.6, 2.0, 60, "trebuche", "surpris", vers=[0.15, 1.8]), P("h7", 0.75, 2.2, -60, "calme", "surpris"),
           objets=[piece_vole(-0.1, 1.6, 0.8, 0.7, 1.8, 1.0, 0.7)], part=1.2)],
        [V("rue", "jour", [0.2, -1.7, 1.25, 0, 2.0, 1.25, 40], P("h6", -0.6, 2.0, 60, "parle", "surpris"), P("h8", 0.6, 2.0, -60, "calme", "content"),
           objets=[piece_vole(-0.3, 1.7, 0.9, 0.32, 1.7, 0.95, 0.75)]),
         V("rue", "jour", "tresgros:h8", P("h8", 0.6, 2.0, -20, "calme", "content"), part=0.7)],
        [V("rue", "soir", [0, -3.2, 1.2, 0, 2.2, 1.2, 33], P("h4", -0.75, 2.2, 10, "baisse", "triste"), P("h6", 0.0, 2.5, 0, "baisse", "triste"), P("h10", 0.8, 2.2, -10, "baisse", "triste"))],
        [V("rue", "jour", "contre:victor", vic(0, 2.2, 0), part=1.2),
         V("rue", "jour", [1.6, -2.6, 1.6, 0, 2.2, 1.35, 35], vic(0.35, 2.0, -20), objets=[O("tas", -0.75, 2.3)], part=1.0)],
        [V("rue", "jour", [0.1, -3.1, 1.6, 0, 2.6, 1.35, 33], vic(0.45, 2.0, 90), P("h1", -1.9, 2.1, 90, "marche", vers=[-0.35, 2.05]), part=1.0),
         V("rue", "jour", [0.1, -2.9, 1.6, 0.05, 2.0, 1.3, 38], vic(0.75, 2.1, 30, hum="content"), P("h1", -0.72, 1.9, 75, "trebuche", "surpris"),
           objets=[piece_vole(-0.3, 1.6, 1.0, 0.5, 1.6, 1.2, 0.7)], part=0.9)],
        [V("rue", "jour", [0.4, -2.3, 0.7, -0.1, 2.0, 0.9, 36], vic(0.85, 2.2, -40, hum="content"), P("h9", -0.6, 2.0, 70, "trebuche", "surpris"),
           objets=[O("canne", 0.35, 1.9, 0.12, r=[0, -78, 0]), piece_vole(-0.35, 1.6, 0.9, 0.75, 1.7, 1.2, 0.8)])],
        [V("rue", "soir", "gros:victor", vic(0, 2.0, 12, "calme", "mechant"), part=1.1),
         V("rue", "soir", "tresgros:victor", vic(0, 2.0, -8, "calme", "content"), part=0.9)],
        [V("rue", "matin", "moyen:zoe", P("zoe", 0, 2.0, 0, "leve", "content"), part=0.8),
         V("rue", "matin", [0.2, -2.4, 1.0, 0, 2.0, 0.9, 38], P("zoe", -0.5, 2.0, 60, "trebuche", "surpris", vers=[0.3, 1.9]), part=1.0)],
        [V("porte", "jour", [0.8, -3.6, 1.2, 0, 0.6, 1.2, 38], P("zoe", 0, -0.1, 180, "baisse"), objets=[piece_vole(0.3, -0.3, 0.9, 0.0, 0.9, 1.0, 0.7)]),
         V("porte", "jour", "gros:zoe", P("zoe", 0, -0.2, 0, "calme", "surpris"))],
        [V("boulangerie", "nuit", [0.9, -4.2, 1.7, 0.1, 1.2, 1.45, 35], vic(-0.75, -0.3, 150), P("boulangere", 0.55, 2.0, 0, "calme", "peur"), objets=comptoir, part=1.0),
         V("boulangerie", "nuit", "contre:victor", vic(-0.3, 0.2, 0, "calme", "mechant"), part=1.0),
         V("boulangerie", "nuit", "gros:zoe", P("zoe", 0.9, 0.3, -10, "tremble", "peur"), part=0.8)],
        [V("boulangerie", "nuit", "gros:victor", vic(-0.3, 0.2, 14, "parle", "mechant"))],
        [V("boulangerie", "nuit", "gros:boulangere", P("boulangere", 0.55, 2.0, 0, "baisse", "triste"), objets=comptoir, mv="arriere")],
        [V("cuisine", "nuit", "gros:zoe", P("zoe", 0, 0.8, -15, "calme", "triste"), part=1.0),
         V("cuisine", "nuit", "tresgros:zoe", P("zoe", 0, 0.8, 0, "calme", "surpris"), part=0.8)],
        [V("cuisine", "nuit", "tresgros:zoe", P("zoe", 0, 0.8, 8, "parle", "content"))],
        [V("rue", "jour", [0, -4.4, 2.6, 0, 3.0, 1.2, 31], vic(0, 2.6, 0), P("h3", -1.9, 3.6, 40), P("h7", 1.9, 4.2, -40), part=1.3),
         V("rue", "jour", "contre:victor", vic(0, 2.6, 0, hum="content"), part=0.9)],
        [V("rue", "jour", [1.5, -1.6, 1.35, 0, 2.2, 1.15, 36], vic(0, 2.6, 0, hum="mechant"), P("zoe", 0, 1.5, 180, "calme"), part=1.0),
         V("rue", "jour", "contre:zoe", P("zoe", 0, 1.5, 0, "calme", "mechant"), part=0.9)],
        [V("rue", "jour", [3.3, 0.6, 1.7, 0, 2.6, 1.3, 31], vic(0, 2.6, 0, hum="surpris"), P("zoe", 0, 1.5, 180), P("boulangere", 0, 3.7, 0, "calme", "mechant"), part=0.7),
         V("rue", "jour", [0.3, -2.9, 1.6, 0, 2.6, 1.3, 33], vic(0, 2.6, 0, hum="surpris"), P("facteur", -0.95, 2.6, 90, "calme", "mechant"), P("boucher", 0.95, 2.6, -90, "calme", "mechant"), part=0.9),
         V("rue", "jour", [0, -3.0, 4.5, 0, 2.9, 0.6, 32], vic(0, 2.6, 0, hum="surpris"), P("zoe", 0, 1.6, 180), *cercle, part=1.2)],
        [V("rue", "soir", [0, -1.6, 6.6, 0, 2.8, 0.2, 31], vic(0, 2.6, 0, hum="surpris"), P("zoe", 0, 1.6, 180), *cercle, mv="arriere")],
        [V("rue", "soir", [0.2, -1.3, 1.6, 0, 2.6, 1.6, 38], vic(0, 2.6, 0, "pousse", "mechant"), part=0.7),
         V("rue", "soir", "gros:victor", vic(0, 2.6, 0, "crie", "mechant"), part=0.8),
         V("rue", "nuit", [1.5, -2.6, 3.1, 0, 2.7, 1.0, 33], vic(0, 2.6, 0, "baisse", "triste"), P("zoe", 0, 1.6, 180), *cercle, part=1.3)],
        [V("rue", "nuit", "tresgros:victor", vic(0, 2.6, 0, "tremble", "triste"))],
        [V("rue", "nuit", "gros:victor", vic(0, 2.6, 0, "parle", "triste"))],
        [V("rue", "nuit", [0.6, -2.0, 1.4, 0, 2.2, 1.25, 36], vic(0, 2.8, 0, hum="triste"), P("zoe", 0, 1.6, 0, "marche", "content", vers=[0.85, 1.5]),
           objets=[piece_vole(0, 2.3, 1.2, 0.3, 1.5, 0.9, 0.7)], part=1.0),
         V("rue", "nuit", "gros:boulangere", P("boulangere", 0, 2.2, 0, "calme", "content"), part=0.8)],
        [V("rue", "nuit", [0.2, -2.2, 1.6, 0.1, 2.3, 1.45, 38], vic(-0.5, 2.3, 60, "parle", "triste"), P("facteur", 0.7, 2.4, -60, "tend", "content"),
           objets=[piece_vole(-0.2, 1.9, 1.2, 0.5, 1.9, 1.2, 0.7)])],
        [V("rue", "nuit", [0, -3.9, 2.2, 0, 4.2, 1.2, 31], vic(0, 6.2, 180, "marche", vers=[0, 8.0]), P("h3", -1.2, 3.2, 180, "leve"), P("h7", 1.2, 3.4, 180, "leve"), P("h2", -0.5, 4.0, 180, "leve"), P("h5", 0.6, 4.3, 180, "leve"), mv="arriere")],
        [V("rue", "matin", [0.7, -2.4, 0.95, 0.1, 2.2, 0.8, 36], vic(0.45, 2.4, -10, "assis baisse", "triste", z=-0.42), part=1.1),
         V("rue", "matin", [0.7, -2.6, 1.2, 0.1, 2.2, 0.95, 36], vic(0.45, 2.4, -10, "assis", "surpris", z=-0.42), P("zoe", -1.6, 2.1, 90, "marche", "content", vers=[-0.3, 2.1]), part=1.0)],
        [V("rue", "matin", "gros:zoe", P("zoe", -0.3, 2.1, 20, "parle", "content"))],
        [V("rue", "matin", [0.5, -2.0, 1.1, 0.1, 2.2, 0.95, 38], vic(0.5, 2.4, -25, "assis", "surpris", z=-0.42), P("zoe", -0.45, 2.1, 50, "tend", "content"),
           objets=[piece_vole(-0.2, 1.9, 0.9, 0.4, 1.9, 0.9, 0.6)], part=0.9),
         V("rue", "matin", [0.2, -0.9, 0.95, 0.45, 2.4, 0.98, 46], vic(0.45, 2.4, 0, "assis baisse", "triste", z=-0.42), part=1.1)],
        [V("rue", "matin", [0.2, -0.9, 1.0, 0.45, 2.4, 1.03, 48], vic(0.45, 2.4, 0, "assis parle", "content", z=-0.42), pause=0.4)],
        [V("rue", "matin", [0.5, -2.5, 1.1, 0.1, 2.2, 0.9, 36], vic(0.5, 2.4, -20, "assis", "content", z=-0.42), P("zoe", -0.45, 2.2, 10, "leve", "content"), part=0.8),
         V("rue", "matin", "gros:zoe", P("zoe", -0.3, 2.1, 0, "parle", "content"), part=1.0)],
    ]


def chaise():
    A3 = [O("assiette", -0.62, 1.0, 0.97), O("assiette", 0.62, 1.0, 0.97), O("assiette", 0.0, 1.38, 0.97), O("assiette", 0.0, 0.62, 0.97)]
    T = [O("table", 0, 1.0), O("chaise", -1.3, 1.0, r=[0, 0, 90]), O("chaise", 1.3, 1.0, r=[0, 0, -90]), O("chaise", 0, 2.02), *A3]
    vide_ch = O("chaise", 0, 0.05, r=[0, 0, 180])
    maman = lambda anim="assis", hum="neutre", **k: P("maman", G, 1.0, 62, anim, hum, **k)
    papa = lambda anim="assis", hum="neutre", **k: P("papa", D, 1.0, -62, anim, hum, **k)
    sam = lambda anim="assis", hum="neutre", **k: P("sam", 0, 2.0, 0, anim, hum, **k)
    FACE = [0.0, -4.7, 2.15, 0, 1.0, 1.28, 36]
    ENTREE = [-1.5, -1.0, 2.0, -2.35, 3.0, 2.05, 40]
    # Sam assis sur la chaise interdite : à droite de la table, Léa à côté de lui
    T2 = [O("table", 0, 1.0), O("chaise", -1.3, 1.0, r=[0, 0, 90]), O("chaise", 1.3, 1.0, r=[0, 0, -90]), O("chaise", -0.5, 2.02), O("chaise", 0.5, 2.02), *A3[:2], O("assiette", -0.45, 1.36, 0.97), O("assiette", 0.45, 1.36, 0.97)]
    samc = lambda anim="assis", hum="peur", cap=0, **k: P("sam", 0.52, 2.0, cap, anim, hum, **k)
    lea = lambda anim="assis", hum="content", cap=0, **k: P("lea", -0.52, 2.0, cap, anim, hum, **k)
    return [
        [V("salle", "nuit", FACE, maman(), papa(), sam(), objets=T, part=1.0),
         V("salle", "nuit", [0.0, -1.5, 2.3, 0, 0.8, 0.95, 40], objets=[*T, vide_ch], part=0.7),
         V("salle", "nuit", "gros:sam", samc("assis", "peur"), objets=T2, part=1.1)],
        [V("salle", "nuit", [0.5, -1.0, 1.75, 0.0, 0.75, 0.98, 46], objets=[*T, vide_ch], part=1.2),
         V("salle", "nuit", [1.8, -2.6, 1.0, 0, 0.5, 0.95, 38], objets=[*T, vide_ch], part=0.9, mv="arriere"),
         V("rue", "nuit", [0.2, -4.2, 2.0, 0, 6, 2.6, 30], part=0.8)],
        [V("salle", "nuit", "gros:papa", papa("assis", "mechant"), objets=T, part=1.0),
         V("salle", "nuit", "gros:maman", maman("assis", "triste"), objets=T, part=1.0)],
        [V("salle", "nuit", "gros:sam", sam("assis parle", "neutre"), objets=T, part=1.1),
         V("salle", "nuit", [0.9, -4.2, 2.6, 0, 1.0, 1.15, 34], maman(), papa(), sam(), objets=[*T, vide_ch], part=1.1)],
        [V("salle", "nuit", "gros:sam", sam("assis parle", "neutre"), objets=T, part=0.6),
         V("salle", "nuit", "tresgros:maman", maman("assis tremble", "peur"), objets=T, part=0.8),
         V("salle", "nuit", [1.3, -2.4, 1.7, -0.45, 2.6, 1.8, 40], P("papa", -0.45, 2.45, 180, "pousse"), part=0.8)],
        [V("salle", "nuit", "tresgros:sam", sam("assis", "neutre", tete=[0, 0, 28]), objets=T)],
        [V("cuisine", "nuit", [1.9, 0.4, 1.8, 2.62, 2.6, 1.5, 48], objets=[O("brosses", 2.66, 2.55, 1.08)]),
         V("salle", "nuit", ENTREE)],
        [V("salle", "nuit", [0.6, -0.9, 1.9, 1.35, 3.0, 1.75, 36], P("sam", 0.55, 2.2, 160, "montre"), objets=[O("toise", 1.5, 3.02)], part=1.3),
         V("salle", "nuit", [1.2, 0.2, 2.1, 1.35, 3.0, 2.15, 46], objets=[O("toise", 1.5, 3.02)], part=1.0),
         V("salle", "nuit", [1.75, 1.0, 1.7, 1.86, 3.0, 1.85, 58], objets=[O("toise", 1.5, 3.02)], part=1.0)],
        [V("salle", "nuit", [-0.6, -3.6, 1.6, 0, 1.4, 1.3, 38], P("maman", -0.9, 2.4, 180), P("papa", 0.95, 2.5, 180), P("sam", 0.2, -0.6, 0, "marche", "peur", vers=[0.0, 0.0]), part=1.1),
         V("salle", "nuit", "gros:sam", samc("assis", "peur"), objets=T2, part=1.0)],
        [V("salle", "nuit", "tresgros:sam", samc("assis", "surpris"), objets=T2, pause=0.5)],
        [V("salle", "nuit", "gros:sam", samc("assis parle", "peur", 25), objets=T2)],
        [V("salle", "nuit", "gros:maman", maman("assis baisse", "neutre"), objets=T2)],
        [V("salle", "nuit", "gros:sam", samc("assis parle", "peur", -25), objets=T2)],
        [V("salle", "nuit", "gros:papa", papa("assis baisse", "neutre"), objets=T2)],
        [V("salle", "nuit", [0.3, -3.9, 1.8, 0, 1.3, 1.35, 37], maman("assis", "neutre", tete=[0, 0, 25]), papa(), samc(), objets=T2, part=1.1),
         V("salle", "nuit", "gros:maman", maman("assis tend", "triste"), objets=T2, part=1.0),
         V("salle", "nuit", [0.2, -0.7, 1.7, -0.3, 1.3, 1.0, 46], objets=T2, part=0.9)],
        [V("salle", "nuit", "tresgros:sam", samc("assis tremble", "peur", tete=[0, 0, -12]), objets=T2)],
        [V("salle", "nuit", [0.05, -1.9, 1.55, 0.0, 2.0, 1.32, 42], samc("assis", "surpris", tete=[0, 0, -30]), lea("assis parle", "content", 28), objets=T2)],
        [V("salle", "nuit", "tresgros:lea", lea("assis", "content"), objets=T2)],
        [V("salle", "nuit", "gros:lea", lea("assis parle", "triste", 12), objets=T2)],
        [V("salle", "nuit", [0.05, -2.1, 1.55, 0.0, 2.0, 1.3, 42], samc("assis", "triste", tete=[0, 0, -25]), lea("assis", "content", 20), objets=T2, part=1.1),
         V("salle", "nuit", "tresgros:sam", samc("assis", "triste"), objets=T2, part=0.9)],
        [V("salle", "nuit", "gros:lea", lea("assis parle", "neutre", -6), objets=T2)],
        [V("salle", "nuit", [0.05, -1.8, 1.5, 0.0, 2.0, 1.32, 42], samc("assis", "peur", tete=[0, 0, -25]), lea("assis", "neutre", 20), objets=T2)],
        [V("salle", "nuit", [0.35, -0.5, 1.5, 0.1, 0.95, 0.95, 48], objets=[*T2, O("fourchette", 0.12, 0.75, 0.97, r=[0, 0, 60])], part=1.0),
         V("salle", "nuit", [1.0, -2.3, 0.8, 0.25, -0.3, 0.1, 46], objets=[*T2, O("fourchette", 0.35, -0.55, 0.03, r=[0, 0, 100])], part=0.8, rempl=3.0)],
        [V("salle", "nuit", "gros:maman", maman("assis tremble", "surpris"), objets=T2, part=1.0),
         V("salle", "nuit", [-1.3, -1.9, 1.75, 0.05, 1.9, 1.1, 40], objets=T2, part=1.0),
         V("salle", "nuit", "tresgros:maman", maman("assis tremble", "triste"), objets=T2, part=0.8)],
        [V("salle", "nuit", "tresgros:maman", maman("assis parle", "triste"), objets=T2)],
        [V("rue", "nuit", [0.2, -4.2, 2.0, 0, 6, 2.6, 30], part=0.7), V("rue", "nuit", [0.2, -4.2, 2.0, 0, 6, 2.6, 30], eteint=True, part=1.0, mv="fixe")],
        [V("salle", "nuit", [0.0, -4.3, 2.0, 0, 1.2, 1.32, 36], maman("assis", "content"), papa("assis", "surpris"), samc("assis", "content"), lea("assis", "content"), objets=T2, pause=0.6)],
        [V("rue", "nuit", [0.0, -4.6, 3.4, 0, 8, 3.0, 28], mv="arriere", part=1.2), V("salle", "nuit", [0.0, -1.5, 1.7, 0, 0.7, 0.9, 40], objets=[*T, vide_ch], part=0.9)],
        [V("salle", "nuit", "gros:sam", samc("assis parle", "neutre"), objets=T2, part=1.1),
         V("cuisine", "nuit", [0.4, -3.4, 1.5, 0.1, 1.6, 0.95, 36], objets=[O("chaise", 0.1, 1.4, r=[0, 0, 15])], part=1.2)],
        [V("cuisine", "nuit", [0.3, -1.6, 1.2, 0.1, 1.5, 0.9, 44], objets=[O("chaise", 0.1, 1.4, r=[0, 0, 15])], pause=0.8)],
    ]


def gomme():
    """La gomme géante. Les plans C(n) viennent de « Couleurs » : déjà calculés, ils ne coûtent rien."""
    anciens = [v for l in couleurs() for v in l]

    def C(n, part=1.0, **k):
        return {**anciens[n], "part": part, "pause": 0, **k}

    def G(x, y, z, e=1.0, quoi="gomme", **k):
        return O(quoi, x, y, z, e=e, **k)
    noe = lambda x, y, cap=0, anim="calme", hum="neutre", **k: P("noe", x, y, cap, anim, hum, **k)
    gris = lambda q, x, y, cap=0, anim="baisse", hum="triste", **k: P(q, x, y, cap, anim, hum, gris=1, **k)
    foule = [P("h1", -1.0, 3.0, 25, "leve", "content"), P("h7", 1.0, 3.2, -25, "leve", "content"), P("h5", -1.8, 4.4, 20, "leve", "content"), P("h9", 1.7, 4.8, -20, "leve", "content"), P("facteur", 0.1, 4.6, 0, "leve", "content")]
    BANCS = [0.9, -0.6, 1.4, -1.9, 2.6, 1.2, 33]
    return [
        [V("rue", "soir", [0.2, -3.6, 0.45, 0, 4.2, 3.7, 21], noe(0.0, 0.2, 180, "leve", gris=0.9), objets=[G(0, 6.4, 8.0, 1.6, vers=[0, 5.8, 2.6])], part=1.5, ouv=8, fx={"secousse": 26}),
         V("rue", "soir", [0, -0.6, 1.6, 0, 5.4, 3.3, 30], objets=[G(0, 5.4, 2.1)], part=1.1, ouv=8, fx={"secousse": 18}),
         V("rue", "soir", "tresgros:noe", noe(0, 2.0, 0, "tremble", "peur", gris=0.9), part=1.0, fx={"petales": [0.5, 0.6]})],
        [V("rue", "jour", [0, -4.0, 2.0, 0, 3.6, 1.3, 30], *foule, part=1.6, fx={"fete": [0.5, 0.5], "rayons": 1}),
         C(9, 1.0, fx={"retour": [0.5, 0.55], "rayons": 1})],
        [C(6, 1.3), V("rue", "jour", "tresgros:facteur", P("facteur", 0, 2.0, 8, "parle", "content"), part=1.0, fx={"aura": [0.35, 0.85, 1.0], "rayons": 1})],
        [C(3, 1.0), C(4, 0.7),
         V("rue", "jour", [0, -3.4, 1.4, 0, 2.4, 1.6, 31], gris("h1", 0, 2.4, 0, "parle"), P("h7", -2.3, 3.3, 90, "marche", vers=[1.9, 3.3]), P("h5", 2.3, 3.9, -90, "marche", vers=[-1.9, 3.9]), objets=[O("pnj", 0, 2.2, 3.0)], part=2.0, fx={"son": "jeu"})],
        [V("rue", "nuit", [0.3, -4.6, 1.0, 0, 4.2, 2.6, 24], gris("h3", -1.0, 2.6), gris("h1", 0.0, 2.9), gris("h11", 1.0, 2.6), objets=[G(0, 6.0, 3.4, 1.1)], part=1.3, ouv=8, fx={"secousse": 16}),
         V("rue", "nuit", "moyen:h1", gris("h1", 0, 2.2, 0, "leve", "peur"), part=1.0, fx={"efface": [0.05, 0.85]}),
         V("rue", "nuit", "gros:h11", gris("h11", 0, 2.2, 0, "calme", "peur"), part=0.8, fx={"efface": [0.05, 0.75]})],
        [C(7, 1.0), C(8, 1.0),
         V("rue", "nuit", [1.5, -2.4, 0.8, -1.4, 3.6, 2.1, 25], odette("assis", "triste"), objets=[G(-0.6, 5.2, 3.0, 0.9, "gommeperdue")], part=1.5, ouv=8)],
        [C(9, 0.8), C(10, 0.9), C(11, 1.1)],
        [C(12, 0.8), C(13, 0.8), C(14, 1.0), C(15, 1.3)],
        [C(2, 1.4), V("cuisine", "matin", "tresgros:noe", noe(0, 0.8, 0, "tremble", "peur"), part=0.8, fx={"secousse": 10})],
        [C(19, 1.0)],
        [C(17, 0.7),
         V("rue", "soir", [0, -2.9, 1.0, 0, 2.3, 1.3, 33], noe(-0.75, 2.2, 70, "calme", "mechant", gris=0.4), P("copain", 0.75, 2.2, -70, "calme", "mechant"), part=0.9, fx={"aura": [1.0, 0.45, 0.2], "secousse": 14}),
         V("rue", "soir", "contre:copain", P("copain", 0, 2.2, 0, "leve", "content"), part=1.2, fx={"aura": [1.0, 0.75, 0.15], "texte": ["-1000", "AURA"], "secousse": 14})],
        [C(18, 1.0)],
        [C(20, 1.1),
         V("rue", "jour", [0.2, -3.0, 1.4, 0, 2.2, 1.1, 34], P("facteur", 1.9, 2.0, -90, "marche", "content", vers=[-0.1, 2.1]), noe(-0.55, 2.1, -80, "trebuche", "surpris", gris=0.85), part=1.1, fx={"secousse": 12})],
        [C(21, 1.0),
         V("rue", "soir", [0.3, -4.4, 3.4, 0, 3.4, 1.0, 26], noe(0, 6.4, 0, "court", "peur", gris=0.9, vers=[0, 0.8]), part=1.1)],
        [C(22, 0.7), C(23, 1.3)],
        [C(24)],
        [C(25, pause=0.7)],
        [C(27, 1.5), C(28, 1.2)],
        [V("rue", "soir", [-0.5, -4.8, 0.5, 0, 3.6, 3.3, 22], noe(-0.5, 0.0, 170, "tremble", gris=0.95), objets=[G(0.2, 4.6, 3.3, 1.1)], part=1.2, ouv=8, fx={"secousse": 20}),
         V("rue", "soir", [0, 1.2, 2.5, 0, 5.4, 3.1, 34], objets=[G(0, 5.4, 2.1)], part=1.0, ouv=8, fx={"secousse": 18})],
        [C(20, 0.9), C(22, 0.9)],
        [C(31, 0.8), C(32, 1.0)],
        [V("rue", "soir", [0.6, -2.4, 0.35, 0, 2.4, 2.4, 20], noe(0, 1.8, 0, "tremble", "peur", gris=0.95), objets=[G(0, 2.2, 5.2, 0.9, vers=[0, 2.2, 2.35])], part=1.7, ouv=8, fx={"secousse": 24}),
         V("rue", "soir", "tresgros:noe", noe(0, 2.0, 0, "tremble", "ferme", gris=0.95), part=0.8, fx={"secousse": 10})],
        [C(33, pause=0.3)],
        [C(34)],
        [C(35, 1.2),
         V("rue", "soir", [0.3, -2.6, 1.25, 0, 2.2, 1.9, 27], noe(0, 1.9, 0, "calme", "surpris"), objets=[G(0, 2.1, 2.32, 0.8, "gommeperdue")], part=1.3, ouv=8, fx={"rayons": 1})],
        [C(36, 0.7), C(37, 0.7), C(39, 1.7), C(40, 0.9)],
        [V("rue", "nuit", [1.0, -0.6, 1.35, -1.9, 2.6, 1.2, 36], odette("assis", "triste"), part=1.0),
         V("rue", "nuit", [0.5, -3.0, 1.4, 0, 4.4, 1.3, 32], P("papi", 0.2, 3.4, 180, "marche", vers=[0.0, 6.2]), noe(-0.8, 0.8, 175, "marche", vers=[-0.7, 2.8]), part=1.3)],
        [V("rue", "nuit", "gros:papi", P("papi", 0.2, 2.2, 6, "calme", "triste"), part=1.2, fx={"petales": [0.5, 0.35]}),
         V("rue", "nuit", [1.1, -1.5, 1.45, -1.7, 2.6, 1.2, 32], P("papi", 0.8, 3.0, -90, "marche", "neutre", vers=[-1.1, 2.75]), odette(), part=1.4)],
        [V("rue", "nuit", "gros:papi", P("papi", -1.1, 2.7, -35, "parle", "content"))],
        [V("rue", "nuit", [-0.35, 1.2, 1.3, -2.45, 2.6, 1.28, 46], odette("assis parle", "content", 1), pause=0.5)],
        [V("rue", "nuit", [1.5, -2.4, 0.8, -1.4, 3.6, 2.1, 25], P("papi", -1.05, 2.75, -80, "calme", "content"), odette("assis", "content"), objets=[G(-0.6, 5.2, 3.0, 0.9, "gommeperdue")], part=1.3, ouv=8),
         V("rue", "nuit", [-1.3, -1.9, 1.45, -1.8, 2.5, 1.2, 40], P("papi", -1.15, 2.6, -70, "calme", "content"), odette("assis", "content"), part=1.2, fx={"rayons": 1})],
        [C(41, 0.8), C(42, 0.8),
         V("rue", "matin", [1.4, -2.2, 1.9, -1.35, 3.1, 1.15, 30], odette("assis", "content"), noe(-1.5, 3.75, -30, "leve", "content"), P("papi", -0.85, 4.0, -25, "calme", "content"), P("copain", -0.15, 4.2, -25, "leve", "content"), P("maitresse", -1.6, 5.0, -10, "leve", "content"), P("facteur", 0.65, 4.7, -30, "leve", "content"), P("h7", -0.5, 5.6, -20, "leve", "content"), P("h5", 1.2, 5.8, -30, "leve", "content"), part=1.3)],
        [C(44, pause=0.4)],
        [C(45, 1.2),
         V("rue", "nuit", [0, -4.8, 1.0, 0, 4.2, 2.7, 23], *[{**q, "cap": 180 + (15 if q["p"][0] > 0 else -15)} for q in foule], noe(-0.4, 2.0, 180, "leve"), P("papi", 0.5, 2.1, 180, "leve"), objets=[G(0, 7.4, 3.6, 1.15, "gommeperdue"), O("lanternes", 0, 0)], part=1.6, ouv=8, fx={"rayons": 1, "fete": [0.5, 0.5]}),
         V("rue", "nuit", [0, 1.2, 2.5, 0, 5.4, 3.1, 32], objets=[G(0, 5.4, 2.1, 1.0, "gommeperdue")], part=1.0, ouv=8, fx={"secousse": 8})],
        [C(47, 1.8), V("rue", "matin", [-1.3, -1.9, 1.45, -1.8, 2.5, 1.2, 40], P("papi", -1.15, 2.6, -50, "calme", "content"), odette("assis", "content", 0), part=1.1, fx={"rayons": 1})],
    ]


def treize():
    """Conte illustré : chaque plan est un dessin (histoires/treize_images.json), animé ou mis en relief au montage."""
    def D(img, part=1.0, mv="avant", pause=0, **fx):
        return {"img": img, "part": part, "mv": mv, "pause": pause, "fx": fx}
    return [
        [D("p00a", 1.5, secousse=22, jusque=0.5), D("p00b", 1.1, "arriere"), D("p00c", 1.0)],
        [D("p01a", 1.0), D("p01b", 1.3)],
        [D("p02a", 1.0), D("p02b", 1.0, secousse=34)],
        [D("p03a", 1.3, "arriere"), D("p03b", 1.2), D("p03c", 1.3, secousse=12)],
        [D("p04a", pause=0.5, secousse=20)],
        [D("p05a", 1.3), D("p05b", 1.3)],
        [D("p06a", 1.0), D("p06b", 1.0)],
        [D("p07a", 1.0), D("p07b", 1.0), D("p07c", 1.0, secousse=10)],
        [D("p08a")],
        [D("p09a", pause=0.35)],
        [D("p10a", 1.1), D("p10b", 1.0)],
        [D("p11a", 1.2), D("p11b", 1.2, secousse=16), D("p11c", 1.0)],
        [D("p12a", 1.1), D("p12b", 0.9), D("p12c", 1.0, "arriere")],
        [D("p13a", 1.0), D("p13b", 1.0)],
        [D("p14a", 1.0), D("p14b", 1.2, "arriere")],
        [D("p15a", pause=0.9, secousse=8)],
        [D("p16a", 1.2), D("p16b", 1.1), D("p16c", 1.2)],
        [D("p17a", 1.2), D("p17b", 1.0)],
        [D("p18a", pause=0.2)],
        [D("p19a", secousse=16)],
        [D("p20a", 1.0), D("p20b", 1.0), D("p20c", 0.9)],
        [D("p21a", 1.2), D("p21b", 1.1)],
        [D("p22a", pause=0.3)],
        [D("p23a", 1.0), D("p23b", 1.3)],
        [D("p24a", pause=0.8)],
        [D("p25a", 1.2), D("p25b", 1.4, "arriere")],
        [D("p26a", 1.0), D("p26b", 1.1, pause=0.35)],
        [D("p27a", 1.0), D("p27b", 1.6, secousse=18)],
    ]


def geant():
    """Le géant qui comptait : version simple et émouvante, mêmes personnages que « treize »."""
    def D(img, part=1.0, mv="avant", pause=0, **fx):
        return {"img": img, "part": part, "mv": mv, "pause": pause, "fx": fx}
    return [
        [D("g00a", 1.5, secousse=20), D("p00a", 1.1, secousse=16, jusque=0.5), D("g00b", 1.2)],
        [D("p00b", 1.2, "arriere"), D("p26b", 1.0)],
        [D("g02a", 1.2, "arriere"), D("p02b", 0.8, secousse=34), D("p03c", 0.8), D("p00c", 0.8)],
        [D("p06a", 1.1), D("p06b", 1.0)],
        [D("g04a", 1.5), D("g04b", 1.0)],
        [D("g05a")],
        [D("p02a", 1.0, secousse=8)],
        [D("p07a", 1.2), D("p11a", 1.0), D("g07a", 1.1)],
        [D("p08a")],
        [D("p09a", pause=0.35)],
        [D("p12a", 1.0), D("g10a", 1.1)],
        [D("g11a", 1.0, secousse=22), D("p19a", 0.8, pause=0.5, secousse=12)],
        [D("p20a", 1.0), D("p20b", 1.0), D("p20c", 0.9)],
        [D("p21a", 1.2), D("p21b", 1.1)],
        [D("p22a", pause=0.4)],
        [D("p24a", pause=0.5)],
        [D("g16a")],
        [D("g17a", 1.0, pause=0.5, secousse=24)],
        [D("g17b", 0.9, secousse=12), D("g18a", 1.4)],
        [D("p04a", pause=0.5, secousse=16)],
        [D("g20a")],
        [D("g21a", pause=1.2)],
        [D("p25a", 0.8), D("g22a", 1.2, pause=0.7)],
        [D("p17b", 0.8), D("g23a", 1.2, "arriere"), D("g23b", 1.5, "arriere")],
        [D("p23b", 1.0), D("g22a", 1.0, "arriere")],
        [D("p25b", 1.0, "arriere"), D("g25a", 1.2, "arriere")],
        [D("g26a", pause=0.6)],
        [D("p27a", 1.0), D("p27b", 1.4, secousse=10)],
    ]


def ombre():
    """Une minute d'avance : actions animées entre deux poses, rythme qui s'accélère jusqu'au saut."""
    def D(img, part=1.0, mv="avant", pause=0, **fx):
        return {"img": img, "part": part, "mv": mv, "pause": pause, "fx": fx}
    # effets : lignes ("centre" ou "cote"), impact (images négatives puis éclair), echo (traînée), son [(bruit, gain)…] au début du plan
    return [
        [D("o00a", 1.5, "fixe", secousse=22, impact=1), D("o00e", 0.8)],
        [D("o00d", 1.1, "fixe", boucle=1, lignes="cote", echo=1, secousse=10), D("o00f", 0.8, secousse=34, son=[("boum", 1)]), D("o00b", 0.9, "fixe", boucle=1, lignes="cote", echo=1)],
        [D("o04a", 1.2), D("o04b", 1.0), D("o06a", 1.0, secousse=14), D("o06c", 1.2)],
        [D("o30c", 1.0), D("o30a", 1.4), D("o30d", 0.7, secousse=26, lignes="centre")],
        [D("o03a", 1.0), D("o03b", 1.2), D("o03d", 1.0), D("o03e", 1.1)],
        [D("o07a", 1.0, lignes="centre"), D("o07b", 1.1)],
        [D("o08a", 1.0, secousse=10), D("o08c", 0.8), D("o08d", 0.9)],
        [D("o09a", 1.0, boucle=1, lignes="cote", echo=1), D("o09b", 1.0, secousse=10), D("o09c", 0.8, lignes="centre", secousse=20)],
        [D("o10a", 1.1), D("o10c", 1.0, pause=0.3, impact=1, secousse=40, son=[("boum", 1.1)])],
        [D("o11b", 1.0, "arriere"), D("o11a", 1.2, pause=0.5)],
        [D("o12b", 1.2), D("o12c", 0.9, secousse=12, lignes="cote", son=[("souffle", .8)]), D("o12a", 1.1, secousse=16, son=[("metal", .7)]), D("o12d", 1.1)],
        [D("o13c", 0.9), D("o13a", 1.2, pause=0.2)],
        [D("o14a", 1.0), D("o14e", 0.9), D("o14f", 0.9, "arriere")],
        [D("o14b", 1.1, secousse=22, lignes="centre"), D("o14g", 0.8, secousse=26), D("o14h", 0.9), D("o14c", 1.0, secousse=16)],
        [D("o41a", 1.0), D("o41b", 1.0), D("o41c", 1.1)],
        # après « Je lâche le poteau » : treize secondes d'action sans un mot
        [D("o40a", 1.4), D("o40c", 0.4, pause=0.3, secousse=20, son=[("toc", .8)]),
         D("o17d", 0.4, pause=0.35, secousse=34, son=[("boum", .8), ("verre", .3)]),
         D("o17a", 0.7, pause=0.6, secousse=14, boucle=1, lignes="centre", son=[("souffle", 1)]),
         D("o17g", 0.6, pause=0.6, secousse=8, son=[("montee", .7)]),
         D("o17e", 0.7, pause=0.6, secousse=12, boucle=1, lignes="cote", son=[("souffle", 1)]),
         D("o18h", 0.4, pause=0.35, secousse=44, lignes="centre", son=[("grondement", 1.2)]),
         D("o18c", 0.5, pause=0.4, impact=1, son=[("coeur", 1.2)]),
         D("o17b", 0.8, pause=0.6, secousse=12, lignes="cote", son=[("souffle", 1)]),
         D("o18d", 0.5, pause=0.4, impact=1, secousse=26, lignes="centre", son=[("boum", 1)]),
         D("o18a", 0.9, pause=0.8, secousse=34, lignes="centre", son=[("grondement", 1.2), ("souffle", 1)]),
         D("o18e", 1.0, pause=1.0, son=[("coeur", .9)]),
         D("o18i", 0.6, pause=0.6, secousse=24, son=[("souffle", 1), ("toc", .8)]),
         D("o19a", 1.0, pause=1.0, secousse=60, impact=2, jusque=0.6, son=[("boum", 1.4), ("metal", 1), ("verre", 1), ("grondement", 1)]),
         D("o19c", 0.8, pause=0.9, son=[("metal", .4)]),
         D("o19b", 1.3, "arriere", pause=1.4)],
        [D("o20a", pause=0.7)],
        [D("o21a", 1.0), D("o21d", 1.1), D("o21c", 1.0, pause=0.6)],
        [D("o22c", 1.3), D("o22a", 1.1, secousse=8), D("o22b", 0.9, pause=0.4)],
        [D("o23a", 0.7, pause=0.3), D("o23d", 0.7), D("o23b", 1.0, "fixe", pause=0.5, boucle=1, lignes="cote", echo=1)],
    ]


HISTOIRES = {"ombre": ombre, "geant": geant, "treize": treize, "gomme": gomme, "couleurs": couleurs, "pardon": pardon, "chaise": chaise}
