#!/usr/bin/env python3
"""Contrôle un texte « tu construis » avant de fabriquer : python3 verifier_script.py histoires/x.json  (code 1 si une règle est manquée)"""
import json, re, sys
S = json.load(open(sys.argv[1]))["scenes"]; P = [s["texte"] for s in S]; T = " ".join(P).lower().replace("’", "'"); M = lambda t: re.findall(r"[\wàâçéèêëîïôûùüœ]+(?:'[\wàâçéèêëîïôûùüœ]+)?", t.lower().replace("’", "'")); n = len(M(T)); DEB = 220
OBST = re.compile(r"\b(sauf qu|mais |le souci|reste |dernier souci)", re.I); SOL = re.compile(r"\b(alors|du coup|donc|résultat)\b", re.I); t, prob = 0, []
for p in P:
    if OBST.match(p.replace("’", "'")): prob.append(round(t))
    t += len(M(p)) / DEB * 60
fin = next((i for i, p in enumerate(P) if "existe vraiment" in p), None); ecarts = [b - a for a, b in zip([0] + prob, prob)]
R = [("commence par « Tu »", P[0].startswith("Tu ")), ("première phrase ≤ 24 mots", len(M(P[0])) <= 24), ("« Sauf que » en deuxième phrase", P[1].lower().startswith("sauf qu")), (f"230 à 350 mots ({n})", 230 <= n <= 350), (f"au moins 5 problèmes ({len(prob)}, à {prob} s)", len(prob) >= 5), (f"jamais plus de 20 s sans problème ({max(ecarts or [99])} s)", max(ecarts or [99]) <= 20), (f"au moins 4 solutions ({len(SOL.findall(T))})", len(SOL.findall(T)) >= 4), (f"au moins 4 comparaisons ({len(re.findall(r'comme une?|comme des|comme dans|comme avec|devient un|c.est juste un|la hauteur|terrains de foot|un immeuble de|de quoi |l.électricité de', T))})", len(re.findall(r"comme une?|comme des|comme dans|comme avec|devient un|c.est juste un|la hauteur|terrains de foot|un immeuble de|de quoi |l.électricité de", T)) >= 4), ("« existe vraiment » dans le dernier quart", fin is not None and fin >= len(P) * .7), ("« Félicitations » à la fin", any("Félicitations" in p for p in P[-3:])), (f"phrases ≤ 28 mots (max {max(len(M(p)) for p in P)})", max(len(M(p)) for p in P) <= 28), ("lieu jamais nommé avant la révélation", fin is not None and not any(m in " ".join(P[:fin]).lower() for m in json.load(open(sys.argv[1])).get("secret", [])))]
for l, ok in R: print("✔" if ok else "✘", l)
print(f"durée estimée {n / DEB * 60:.0f} s"); sys.exit(not all(ok for _, ok in R))
