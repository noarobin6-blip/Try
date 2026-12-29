# Découpage de « Noyé dans l'espace » : (début, image, mention à l'écran, options)
J16, J9 = "Photo NASA · 16 juillet 2013", "Photo NASA · 9 juillet 2013"; ARC, REC, E20, ENT = "Images NASA · 16 juillet 2013", "Reconstitution", "Images NASA · sortie de 2020", "Entraînement sur Terre · NASA"
def gros(txt, y=760, t=300, c=(255, 255, 255), a=0.): return lambda im, u, s: ecrit(im, txt(u, s) if callable(txt) else txt, 540, y, "InterDisplay-Black", t, c, borne((s - a) / .12))
def minutes(im, u, s): q = borne(s / max(.6, V[4]["d"] * .62)); im[:] = (im * .42).astype(np.uint8); ecrit(im, str(int(round(23 * (1 - (1 - q) ** 1.7)))), 540, 760, "InterDisplay-Black", 430); ecrit(im, "MINUTES", 540, 1010, "InterDisplay-Bold", 74, (150, 226, 255))
def litre(im, u, s): q = borne(s / 1.0); ecrit(im, f"{1.5 * (1 - (1 - q) ** 2):.1f}".replace(".", ",") + " L", 540, 620, "InterDisplay-Black", 260, (150, 226, 255), borne(s / .15)); ecrit(im, "JUSQU'À", 540, 440, "InterDisplay-Bold", 62, al=borne(s / .15))
def trad(txt):
    def f(im, u, s):
        q = borne((s - .25) / .22)
        for j, l in enumerate(txt):
            w = int(pol("InterDisplay-Bold", 52).getlength(l)) + 44; x, y = 540 - w // 2, 1118 + 78 * j; cv2.rectangle(im, (x, y), (x + int(w * q), y + 74), (70, 226, 255), -1)
            if q >= 1: i = Image.fromarray(im[y:y + 74, x:x + w]); ImageDraw.Draw(i).text((w // 2, 37), l, font=pol("InterDisplay-Bold", 52), fill=(14, 12, 12), anchor="mm"); im[y:y + 74, x:x + w] = np.asarray(i)
    return f
def plans():
    v = lambda k: V[k]["t"]; f = lambda k: V[k]["t"] + V[k]["d"]; r = [e["t"] for e in RA]; P = []
    a = lambda t, g, lab=None, **o: P.append((t, g, lab, o))
    # accroche
    a(0, relief("iss036e019555", (.47, .42, .86), (.50, .40, .60), 46), "Enregistrement réel · 16 juillet 2013")
    a(v(0) - .06, relief("iss036e016704", (.47, .42, 1.0), (.47, .40, .56), 40), J9)
    a(mot(0, "Il", .55) - .04, relief("iss036e016625", (.56, .47, .62), (.56, .50, 1.0), 30, rot=(-5, 3)), J9, eclair=1)
    # la situation
    a(v(1) - .1, relief("iss036e020862", (.63, .52, .72), (.60, .50, .98), 34), J16)
    a(mot(1, "travaille", .3), casquecam(98, 330, z=(1.02, 1.14)), ARC)
    a(mot(1, "400", .48), hd("v_terre", 1, .42, .5, (1., .86), rot=(-3, 3)), E20)
    a(mot(1, "Et", .75) - .04, noye(hd("v_terre", 4.5, .5, .5, (.92, .8)), .16, .58, 3, 2), REC)
    # l'eau
    a(v(2) - .06, relief("gouttes", (.30, .45, .95), (.36, .42, .62), 20), "L'intérieur du casque, après · NASA")
    a(mot(2, "Elle colle", .22), schema(lambda u: .06 + .34 * u), "Schéma")
    a(mot(2, "elle entre", .5), schema(lambda u: .40 + .20 * u), "Schéma")
    a(mot(2, "Et lui", .68) - .04, relief("iss036e016853", (.42, .52, .98), (.40, .46, .74), 40), J9)
    a(mot(2, "ni enlever", .87), relief("iss036e019555", (.47, .41, .60), (.46, .40, .46), 30), J16)
    a(r[1] - .06, casquecam(118, 380, z=(1.0, 1.1)), ARC)
    a(v(3) - .08, cabine(326, 330), "Centre de contrôle, Houston · " + "16 juillet 2013")
    a(mot(3, "Sa", .6), cabine(352, 60, z=(1.12, 1.2)), "Centre de contrôle, Houston · " + "16 juillet 2013")
    a(r[2] - .06, casquecam(140, 330, z=(1.05, 1.14)), ARC)
    a(v(4) - .06, cabine(339, 120, z=(1.05, 1.16)), "Centre de contrôle, Houston · " + "16 juillet 2013", dessus=minutes)
    a(r[3] - .06, cabine(362, 330, z=(1.15, 1.3)), "Centre de contrôle, Houston · " + "16 juillet 2013", eclair=.7)
    # le retour
    a(v(5) - .1, casquecam(262, 300, z=(1.0, 1.12)), ARC)
    a(mot(5, "L'eau", .2) - .04, noye(hd("v_marche", 0, .5, .5, (1., .86), rot=(0, 6)), .50, .80, 8, 6, (.2, .6)), REC)
    a(mot(5, "Puis", .45), schema(lambda u: .62 + .36 * u), "Schéma")
    a(mot(5, "Et", .58) - .04, noye(hd("v_soleil", 1.5, .42, .55, (1., .84), rot=(-4, 4)), .70, .86, 21, 9, (.4, .8), (1., .35)), REC)
    # la nuit
    a(f(5) + .12, noye(hd("v_nuit", 0, .5, .5, (.9, .8), rot=(4, -6)), .86, .96, 3, 14, (1., 1.6), (.5, .14), (1.15, .9, .75)), REC)
    a(mot(6, "Et", .4), noye(hd("v_nuit", 4, .4, .45, (.85, .7), rot=(-8, 6)), .92, 1.0, 21, 20, (1.4, 2.0), (.24, .05), (1.2, .9, .7)), REC)
    a(f(6) + .1, noir)
    a(v(7) - .05, cable, "Schéma")
    a(mot(7, "Alors", .48), noye(hd("v_nuit", 1, .55, .6, (.6, .5), rot=(0, 9)), .84, .90, 8, 30, (1.2, 1.4), (.34, .22), (1.15, .92, .78)), REC)
    a(mot(7, "jusqu", .84), noye(hd("v_sas", 0, .5, .5, (.95, .62)), .80, .72, 3, 40, (1., .5), (.35, .8), (1.1, .95, .85)), REC)
    # le sas
    a(v(8) - .05, cabine(381, 330, z=(1.04, 1.12)), ARC)
    a(mot(8, "Mais", .15), cabine(386, 420, z=(1.14, 1.26)), ARC)
    a(mot(8, "Il n'entend", .45), relief("iss036e019886", (.36, .40, .86), (.35, .38, .60), 36), J16 + ", avant la sortie")
    a(mot(8, "Alors", .62), hd("r_main", 0, .42, .5, (.95, .72)), ENT)
    a(mot(8, "Lui", .87), hd("r_main", 3, .30, .55, (.74, .58)), ENT)
    # le casque
    a(A - .02, cabine(437, 190, z=(1.0, 1.05)), ARC, eclair=.8)
    a(A + 1.1, cabine(447, 170, z=(1.04, 1.1)), ARC)
    a(v(9) + .3, cabine(466, 420, z=(1.02, 1.1)), ARC)
    a(mot(9, "À l'intérieur", .45) - .04, relief("casque", (.46, .45, 1.0), (.48, .50, .78), 34), "Le casque, après la sortie · NASA", dessus=litre)
    # l'enquête
    a(v(10) - .1, rapport("1", 0, (.5, .30, 1.05), (.5, .25, .86), []), "Rapport d'enquête · 20 décembre 2013")
    a(mot(10, "Une", .22), rapport("Q33", 0, (.5, .80, 1.0), (.505, .845, .86), [(.455, .792, .895, .808), (.115, .810, .465, .826)]), "Rapport d'enquête · la sortie du 9 juillet", dessus=trad(["« un demi-litre à un litre d'eau", "a été découvert dans le casque »"]))
    a(mot(10, "On", .62), rapport("Q34", 0, (.5, .14, 1.0), (.5, .155, .86), [(.115, .093, .89, .108), (.115, .111, .265, .127)]), "Rapport d'enquête · la sortie du 9 juillet", dessus=trad(["« la présence d'eau […]", "n'a pas été étudiée davantage »"]))
    # après
    a(v(11) - .1, hd("v_debut", 0, .45, .5, (1., .88), rot=(-3, 2)), E20)
    a(mot(11, "Il est", .36), hd("v_collegue", 0, .5, .5, (1., .86)), E20)
    a(mot(11, "Et", .55) - .04, hd("r_orange", 1.2, .5, .5, (1., .92)), "NASA · 2026", eclair=.6)
    a(mot(11, "il doit", .76), hd("r_orange", 11, .5, .45, (.92, .78)), "NASA · 2026")
    a(v(12) - .08, hd("r_casque", .5, .5, .5, (1., .86)), ENT)
    a(mot(12, "on y", .5), schema(lambda u: .05), "Schéma")
    a(mot(12, "Un tuba", .93) - .03, schema(lambda u: .05, lambda u: borne(u * 5)), "Schéma", eclair=.5)
    P.sort(key=lambda p: p[0]); return P
def cable(u, t):
    im = np.zeros((H, W, 3), np.float32) + np.float32([9, 6, 5]); q = np.linspace(0, 1, 160); x = 540 + (330 - 250 * q) * np.sin(q * 5.2 + .5 + .25 * math.sin(t)) * (1 - q) ** .7; y = 2050 - 1500 * q ** .72; n = max(2, int(160 * borne(t / 1.5))); c = np.zeros((H, W), np.uint8); P = np.int32(np.stack([x, y], 1) * 16)
    for i in range(n - 1): cv2.line(c, tuple(P[i]), tuple(P[i + 1]), int(255 * (.35 + .65 * (1 - q[i]))), max(2, int(13 * (1 - q[i]) ** 1.5)), cv2.LINE_AA, 4)
    lu = cv2.GaussianBlur(c, (0, 0), 14).astype(np.float32); m = 60 * np.exp(-(((q * 1.0 - (t * .5) % 1.15)) / .05) ** 2); pu = np.zeros((H, W), np.uint8)
    for i in range(n - 1):
        if m[i] > 6: cv2.line(pu, tuple(P[i]), tuple(P[i + 1]), int(min(255, m[i] * 4)), max(3, int(16 * (1 - q[i]) ** 1.5)), cv2.LINE_AA, 4)
    im += c[..., None] * np.float32([.62, .80, .92]) + lu[..., None] * np.float32([.30, .34, .40]) + cv2.GaussianBlur(pu, (0, 0), 9)[..., None] * np.float32([.5, .8, 1.])
    a = .12 + .88 * borne((t - 1.2) / 1.2); d = np.exp(-(((GX - 540) / 74) ** 2 + ((GY - 520) / 92) ** 2) ** 3)[..., None]; im += d * np.float32([120, 190, 235]) * a + cv2.GaussianBlur(d.astype(np.float32), (0, 0), 60)[..., None] * np.float32([70, 110, 140]) * a; return np.clip(im, 0, 255).astype(np.uint8)
