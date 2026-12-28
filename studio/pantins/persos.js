// Les vivants : grosse tête, yeux ronds, membres souples. Origine aux pieds, 520 unités de haut, tournés vers `dir`.
const M = require("./moteur.js");
const { forme, poly, rond, membre, pli, borne, lerp, hasard } = M;
const TYPES = {
  moi: { peau: "#f2c7a2", ombre: "#dba27c", corps: "#f2b92f", corps2: "#d39a1c", bas: "#2d3c60", pied: "#3f7a78", tete: 98, larg: 74 },
  malo: { peau: "#f7cfb0", ombre: "#e3a583", corps: "#2c4a7c", corps2: "#223a63", bas: "#6a5344", pied: "#33272a", tete: 94, larg: 70 },
  mam: { peau: "#eec3a4", ombre: "#cf977a", corps: "#26222f", corps2: "#1a1722", bas: "#26222f", pied: "#4a3428", tete: 92, larg: 88, jupe: true, h: 0.84 },
  yann: { peau: "#eebd96", ombre: "#cf976d", corps: "#1d1a2b", corps2: "#12101c", bas: "#2a2540", pied: "#5b4030", tete: 94, larg: 80 },
  papa: { peau: "#eebf9b", ombre: "#cf9772", corps: "#4f7a78", corps2: "#3b5f5e", bas: "#3a3f58", pied: "#33272a", tete: 94, larg: 90 },
  gaston: { peau: "#e9b48f", ombre: "#c98a66", corps: "#f1ece0", corps2: "#d6cfbf", bas: "#4b5f86", pied: "#4a3428", tete: 94, larg: 98, moustache: true, gros: true, h: 1.12 },
  soldat: { peau: "#eec0a0", ombre: "#cf9676", corps: "#2f55a4", corps2: "#23407c", bas: "#efe8d8", pied: "#1e1a24", tete: 90, larg: 78, noir: true },
  bergere: { peau: "#eec0a0", ombre: "#cf9676", corps: "#d9879a", corps2: "#b9667b", bas: "#fff", pied: "#1e1a24", tete: 90, larg: 84, jupe: true, noir: true },
  roi: { peau: "#f4d2ba", ombre: "#dcaa8c", corps: "#2b4ba0", corps2: "#1f3779", bas: "#fff", pied: "#c8323c", tete: 90, larg: 96 },
  chastel: { peau: "#dba883", ombre: "#b98261", corps: "#6b4c34", corps2: "#523927", bas: "#40382f", pied: "#2a2019", tete: 90, larg: 82, barbe: 90, brun: true },
  boulanger: { peau: "#eec3a4", ombre: "#cf977a", corps: "#efe6d6", corps2: "#d5c8b2", bas: "#8a8fa0", pied: "#4a3428", tete: 92, larg: 92, barbe: 262 },
  maire: { peau: "#efc6a8", ombre: "#d09b7e", corps: "#39405c", corps2: "#2b3047", bas: "#2b3047", pied: "#221c20", tete: 92, larg: 92, moustache: true },
  voisin: { peau: "#e9bb99", ombre: "#c98f70", corps: "#8c2f35", corps2: "#6d2229", bas: "#4b5a4a", pied: "#33272a", tete: 90, larg: 80, barbe: 210 },
};
const TRAIT = "#17131f";
function oeil(c, x, y, e, o, k) { // k : -1 gauche, 1 droite
  const [rx, ry] = o.regard || [0, 0], cil = (o.t * 0.31 + (o.g || 0)) % 1 > 0.965 ? 0.08 : 1;
  if (e === "ferme" || cil < 1) { c.beginPath(); c.arc(x, y - 6, 17, 0.35, Math.PI - 0.35); c.strokeStyle = TRAIT; c.lineWidth = 6; c.stroke(); return; }
  if (e === "joie") { c.beginPath(); c.arc(x, y + 8, 18, Math.PI + 0.3, -0.3); c.strokeStyle = TRAIT; c.lineWidth = 7; c.stroke(); return; }
  const r = e === "peur" ? 30 : 24, p = e === "peur" ? 7 : 11; rond(c, x, y, r, "#fff"); c.beginPath(); c.arc(x, y, r, 0, 7); c.strokeStyle = TRAIT; c.lineWidth = 3.5; c.stroke();
  rond(c, x + rx * 11 + (e === "peur" ? Math.sin(o.t * 37) * 1.5 : 0), y + ry * 10, p, TRAIT); rond(c, x + rx * 11 + 4, y + ry * 10 - 4, 3, "#fff");
  if (e === "plisse") { c.save(); c.beginPath(); c.arc(x, y, r + 2, Math.PI, 0); c.clip(); c.fillStyle = o.P.peau; c.fillRect(x - 40, y - 40, 80, 32); c.restore(); }
  const b = { peur: -17, triste: -4, normal: -6, plisse: 4 }[e] ?? -6, inc = { peur: -0.28, triste: -0.36, plisse: 0.25 }[e] ?? 0; // sourcils
  c.save(); c.translate(x, y - r - 8 + b); c.rotate(inc * k * -1); c.beginPath(); c.moveTo(-17, 0); c.quadraticCurveTo(0, -7, 17, 0); c.strokeStyle = o.sourcil || TRAIT; c.lineWidth = 8; c.lineCap = "round"; c.stroke(); c.restore();
}
function bouche(c, x, y, b, v) {
  c.lineCap = "round"; c.strokeStyle = TRAIT; c.lineWidth = 6; c.beginPath();
  if (b === "o" || b === "parle") { const h = b === "o" ? 18 : 4 + 20 * (v || 0); c.ellipse(x, y, b === "o" ? 14 : 19, h, 0, 0, 7); c.fillStyle = "#6b1f2a"; c.fill(); c.stroke(); return; }
  if (b === "sourire") c.arc(x, y - 16, 27, 0.35, Math.PI - 0.35); else if (b === "triste") c.arc(x, y + 24, 23, Math.PI + 0.5, -0.5); else if (b === "dents") { c.rect(x - 24, y - 9, 48, 18); c.fillStyle = "#fff"; c.fill(); for (const k of [-12, 0, 12]) { c.moveTo(x + k, y - 9); c.lineTo(x + k, y + 9); } } else { c.moveTo(x - 17, y); c.lineTo(x + 17, y); }
  c.stroke();
}
const volume = (c, d, L, k) => { const g = c.createLinearGradient(-L * d, 0, L * d, 0); g.addColorStop(0, M.nuance(k, -0.24)); g.addColorStop(0.5, k); g.addColorStop(1, M.nuance(k, 0.16)); return g; };
const visage = (c, fx, d, R, P) => { const g = c.createRadialGradient(fx + d * 24, -34, R * 0.2, fx * 0.5, 0, R * 1.35); g.addColorStop(0, M.nuance(P.peau, 0.22)); g.addColorStop(0.55, P.peau); g.addColorStop(1, P.ombre); return g; };
const texteLys = (c, x, y) => { for (const k of [-1, 0, 1]) { c.beginPath(); c.ellipse(x + k * 8, y - (k ? 0 : 5), 5, k ? 9 : 14, k * 0.5, 0, 7); c.fillStyle = "#f0c24a"; c.fill(); } };
function perso(c, type, o) {
  const P = (o.P = TYPES[type]), d = o.dir ?? 1, t = o.t, e = (o.e ?? 1) * (P.h || 1), bord = o.bord, m = o.marche, tr = o.tremble ? Math.sin(t * 43) * 3.5 * o.tremble : 0;
  const resp = Math.sin(t * 2.1 + (o.g || 0)) * 3, bal = m != null ? Math.abs(Math.sin(m * Math.PI * 2)) * 10 : 0;
  c.save(); c.translate(o.x + tr, o.y); c.scale(e, e);
  if (o.ombre !== false) { c.globalAlpha = 0.32; rond(c, 0, 4, 112, "#0a0814", 17); c.globalAlpha = 1; }
  c.translate(0, -bal + (o.saut || 0)); c.rotate(o.incline || 0);
  const L = P.larg, epy = -300 + resp, assis = o.assis;
  for (const k of [-1, 1]) { // jambes
    let fx = k * 32, fy = bal; if (m != null) { const [a, b] = M.pas(m + (k > 0 ? 0.5 : 0), 110, 44); fx = a * d; fy = b + bal; } if (assis) { fx = d * 88 + k * 14; fy = 0; }
    if (!P.jupe) { membre(c, k * 28, -128, fx, fy - 26, 32, 26, k * d < 0 ? P.corps2 === "#d39a1c" ? "#22304f" : P.bas : P.bas); }
    forme(c, [[fx - 30 * d, fy + 2], [fx - 28 * d, fy - 46], [fx + 20 * d, fy - 48], [fx + 52 * d, fy - 20], [fx + 50 * d, fy + 2]], P.pied);
  }
  const bras = (cible, k, avant) => { const sx = k * (L - 14), sy = epy + 34, [hx, hy] = cible || [k * (L + 22) + (m != null ? Math.sin(m * Math.PI * 2 + (k > 0 ? 0 : Math.PI)) * 40 : 0), -150 + resp], A1 = pli(sx, sy, hx, hy, 88, 84, 1), A2 = pli(sx, sy, hx, hy, 88, 84, -1), note = (q) => q[1] + q[0] * k * 0.7, [cx, cy] = note(A1) > note(A2) ? A1 : A2; // le coude tombe vers l'extérieur
    if (P.gros) { const g = k > 0 ? 1 : 0.62, q = k > 0 ? 62 : 17, r = k > 0 ? 46 : 14; // le bras qui lance depuis trente ans
      membre(c, sx, sy, cx, cy, 34 * g + (k > 0 ? 16 : 0), q, P.peau, avant ? bord : null); if (k > 0) rond(c, (sx + cx) / 2, (sy + cy) / 2 - 6, 60, P.peau, 54); membre(c, cx, cy, hx, hy, q, r, P.peau, avant ? bord : null); rond(c, hx, hy, k > 0 ? 50 : 18, P.peau); if (k > 0) { c.beginPath(); c.arc((sx + cx) / 2, (sy + cy) / 2, 36, 0.3, 1.9); c.strokeStyle = P.ombre; c.lineWidth = 6; c.stroke(); } return; }
    membre(c, sx, sy, cx, cy, 27, 23, avant ? P.corps : P.corps2, avant ? bord : null); membre(c, cx, cy, hx, hy, 23, 20, avant ? P.corps : P.corps2, avant ? bord : null); rond(c, hx, hy, 21, P.peau); };
  bras(o.brasG, -d, false);
  // corps
  if (P.jupe) { forme(c, [[-L * 0.62, epy], [L * 0.62, epy], [L + 6, -170], [L + 52, -14], [0, 2], [-L - 52, -14], [-L - 6, -170]], volume(c, d, L + 40, P.corps), bord, 4);
    forme(c, [[-54, -205], [54, -205], [84, -24], [-84, -24]], "#5b74a8"); for (let i = 0; i < 7; i++) rond(c, -66 + i * 22, -44, 5, "#dfe6f5"); // tablier
    if (type === "mam") { forme(c, [[-52, epy + 6], [52, epy + 6], [58, -205], [-58, -205]], "#c9582a"); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { c.beginPath(); c.arc(-34 + i * 34, epy + 26 + j * 30, 11, 0, 7); c.strokeStyle = "#f6c64a"; c.lineWidth = 4.5; c.stroke(); rond(c, -34 + i * 34, epy + 26 + j * 30, 3.6, "#f6c64a"); } } else for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(-22, epy + 24 + i * 22); c.lineTo(22, epy + 34 + i * 22); c.moveTo(22, epy + 24 + i * 22); c.lineTo(-22, epy + 34 + i * 22); c.strokeStyle = "#fff"; c.lineWidth = 5; c.stroke(); } // broderie bigoudène, ou lacets
  } else forme(c, [[-L * 0.72, epy], [L * 0.72, epy], [L + 4, -210], [L, -104], [0, -92], [-L, -104], [-L - 4, -210]], volume(c, d, L, P.corps), bord, 4);
  if (type === "moi") { const n = 34; c.save(); c.beginPath(); c.moveTo(-n, epy - 2); c.lineTo(n, epy - 2); c.lineTo(n + 9, -104); c.lineTo(-n - 9, -104); c.clip(); c.fillStyle = "#f4f1e6"; c.fillRect(-90, epy - 10, 180, 260); c.fillStyle = "#24407a"; for (let i = 0; i < 8; i++) c.fillRect(-90, epy + 8 + i * 27, 180, 11); c.restore(); for (const k of [-1, 1]) { c.beginPath(); c.moveTo(k * n, epy); c.lineTo(k * (n + 9), -104); c.strokeStyle = P.corps2; c.lineWidth = 7; c.stroke(); } }
  if (type === "yann") { poly(c, [[-34, epy + 4], [34, epy + 4], [44, -112], [-44, -112]], "#8c2330"); for (let i = 0; i < 5; i++) { rond(c, 0, epy + 24 + i * 34, 11, "#e0a63a"); rond(c, 0, epy + 24 + i * 34, 5, "#8c2330"); } }
  if (type === "gaston") { for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 34, epy - 2); c.lineTo(s * 46, -120); c.strokeStyle = "#8c2f35"; c.lineWidth = 15; c.stroke(); } poly(c, [[-L - 2, -132], [L + 2, -132], [L, -104], [-L, -104]], P.bas); }
  if (type === "soldat") { for (const s of [-1, 1]) { c.beginPath(); c.moveTo(-s * 52, epy + 4); c.lineTo(s * 60, -120); c.strokeStyle = "#f7f4ee"; c.lineWidth = 17; c.stroke(); } rond(c, 0, -206, 15, "#e0a63a"); for (const s of [-1, 1]) rond(c, s * 70, epy + 10, 24, "#e0a63a", 13); }
  if (type === "roi") { poly(c, [[-L * 0.7, epy + 4], [L * 0.7, epy + 4], [L * 0.5, epy + 74], [-L * 0.5, epy + 74]], "#fff"); for (let i = 0; i < 7; i++) rond(c, -48 + i * 16, epy + 26 + (i % 2) * 24, 5, "#1a1520"); for (let i = 0; i < 6; i++) texteLys(c, -56 + (i % 3) * 56, -196 + Math.floor(i / 3) * 46); }
  if (type === "malo") { for (let i = 0; i < 3; i++) rond(c, -d * 40 + i * 13 * -d, epy + 12 + i * 3, 6, "#e9c46a"); c.fillStyle = P.corps2; c.fillRect(-L + 4, -122, 2 * L - 8, 18); }
  if (type === "maire") { c.save(); c.beginPath(); c.moveTo(-L + 6, epy + 6); c.lineTo(L - 6, epy + 6); c.lineTo(L + 2, -108); c.lineTo(-L - 2, -108); c.clip(); c.translate(0, -205); c.rotate(-0.62 * d); c.translate(0, 205); for (const [i, k] of ["#2f55a4", "#f4f1ea", "#c8323c"].entries()) { c.fillStyle = k; c.fillRect(-170, -232 + i * 19, 340, 19); } c.restore(); }
  if (type === "boulanger") forme(c, [[-46, epy + 40], [46, epy + 40], [66, -104], [-66, -104]], "#fbf7ee");
  // tête
  const hy = epy - 78 + (o.tete || 0), R = P.tete; c.save(); c.translate(0, hy); c.rotate((o.penche || 0) + Math.sin(t * 1.3 + (o.g || 0)) * 0.015); const fx = d * 20 * (o.face ?? 1);
  if (type === "mam") { for (const k of [-1, 1]) rond(c, k * 78, -8, 36, "#d9d6de"); } // cheveux gris
  if (type === "moi" || type === "yann") { forme(c, [[-104, 24], [-116, -50], [-70, -118], [10, -132], [84, -110], [116, -44], [102, 30]], "#2a1f2b"); }
  if (type === "malo") forme(c, [[-98, 10], [-114, -58], [-66, -112], [20, -126], [92, -98], [110, -36], [96, 14]], "#c9561f");
  rond(c, -d * (R - 6), 10, 19, P.ombre); forme(c, [[-R, -40], [-R * 0.55, -R - 8], [R * 0.55, -R - 8], [R, -40], [R * 0.94, 50], [R * 0.45, R], [-R * 0.45, R], [-R * 0.94, 50]], visage(c, fx, d, R, P), bord, 4);
  c.globalAlpha = 0.35; for (const k of [-1, 1]) rond(c, fx + k * 52, 36, 19, "#e8735a", 13); c.globalAlpha = 1;
  if (type === "malo") for (const [a, b] of [[-56, 22], [-44, 32], [-34, 21], [36, 21], [46, 32], [58, 22]]) rond(c, fx + a, b, 4, "#cf7a4a");
  if (P.jupe || P.barbe || P.moustache) { c.strokeStyle = P.ombre; c.lineWidth = 4; for (const k of [-1, 1]) { c.beginPath(); c.arc(fx + k * 60, 4, 20, k > 0 ? -0.6 : Math.PI - 0.6, k > 0 ? 0.7 : Math.PI + 0.7); c.stroke(); } for (let i = 0; i < 2; i++) { c.beginPath(); c.moveTo(-38 + fx, -62 + i * 14); c.quadraticCurveTo(fx, -70 + i * 14, 38 + fx, -62 + i * 14); c.stroke(); } } // rides
  o.sourcil = type === "malo" ? "#a84416" : P.noir || P.brun ? TRAIT : P.jupe || P.barbe || P.moustache ? "#cfcbd6" : TRAIT;
  oeil(c, fx - 36, -8, o.oeil || "normal", o, -1); oeil(c, fx + 36, -8, o.oeil || "normal", o, 1); rond(c, fx + d * 6, 22, 11, P.ombre, 9); bouche(c, fx + d * 4, 56, o.bouche || "plat", o.voix);
  if (type === "mam") { for (const k of [-1, 1]) { c.beginPath(); c.arc(fx + k * 36, -6, 33, 0, 7); c.strokeStyle = "#c9a24a"; c.lineWidth = 5; c.stroke(); } c.beginPath(); c.moveTo(fx - 5, -8); c.lineTo(fx + 5, -8); c.stroke();
    forme(c, [[-88, -52], [-50, -96], [50, -96], [88, -52], [50, -74], [-50, -74]], "#d9d6de"); // la haute coiffe de dentelle
    const h = 236, b = Math.sin(t * 2 + 1) * 4; poly(c, [[-46, -84], [46, -84], [40 + b, -84 - h], [-40 + b, -84 - h]], M.degrade(c, -46, 0, 46, 0, "#ffffff", "#d3cee0")); c.beginPath(); c.ellipse(b, -84 - h, 40, 11, 0, 0, 7); c.fillStyle = "#e3dfe6"; c.fill();
    c.strokeStyle = "#c9c4d2"; c.lineWidth = 3; for (let i = 0; i < 6; i++) { const y = -108 - i * 36, x = (b * i) / 6; c.beginPath(); c.arc(x - 20, y, 11, 0, 7); c.moveTo(x + 31, y); c.arc(x + 20, y, 11, 0, 7); c.stroke(); rond(c, x, y - 17, 4, "#c9c4d2"); }
    for (const k of [-1, 1]) { c.beginPath(); c.moveTo(-d * 40, -76); c.bezierCurveTo(-d * 96, -20 + k * 14, -d * 80, 60, -d * (104 + k * 14), 128 + Math.sin(t * 2 + k) * 12); c.strokeStyle = "#f7f4ee"; c.lineWidth = 14; c.stroke(); } if (o.cles) { c.save(); c.translate(b * 0.7, -84 - h - 16 + o.cles); c.strokeStyle = "#f0b93a"; c.lineWidth = 8; c.beginPath(); c.arc(0, -18, 16, 0, 7); c.stroke(); poly(c, [[-5, -2], [5, -2], [5, 44], [16, 44], [16, 34], [5, 34]], "#f0b93a"); c.restore(); } }
  if (type === "yann") for (const k of [-1, 1]) forme(c, [[fx, 36], [fx + k * 34, 32], [fx + k * 60, 48], [fx + k * 30, 54]], "#2a1f2b");
  if (type === "moi" || type === "yann") { forme(c, [[-98, -34], [-92, -96], [-20, -124], [62, -116], [102, -56], [78, -70], [52, -48], [24, -82], [-8, -52], [-40, -84], [-66, -44]], M.degrade(c, 0, -124, 0, -44, "#4a3850", "#241a26")); c.beginPath(); c.moveTo(-52, -98); c.quadraticCurveTo(0, -122, 50, -102); c.strokeStyle = "rgba(255,255,255,.22)"; c.lineWidth = 7; c.lineCap = "round"; c.stroke(); }
  if (type === "malo") { const v = Math.sin(t * 3) * 3; forme(c, [[-92, -40], [-84, -96], [-52, -132 + v], [-28, -104], [2, -146 + v], [28, -108], [62, -134 + v], [70, -94], [98, -42], [60, -72], [20, -66], [-20, -74], [-56, -62]], M.degrade(c, 0, -146, 0, -50, "#f28a3e", "#c9561f")); }
  if (P.barbe) { const w = Math.sin(t * 1.7) * 9; forme(c, [[-R + 4, 12], [-60, 34], [-30, 44], [0, 38], [30, 44], [60, 34], [R - 4, 12], [R * 0.8, 120], [34 + w, 90 + P.barbe], [w, 118 + P.barbe], [-34 + w, 90 + P.barbe], [-R * 0.8, 120]], P.brun ? "#4a3226" : M.degrade(c, 0, 0, 0, P.barbe, "#fbf9fd", "#cfc8d8"), P.brun ? "#33221a" : "#c4bfca", 4); bouche(c, fx, 62, o.bouche || "sourire", o.voix); for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(-36 + i * 24, 96); c.quadraticCurveTo(-30 + i * 22 + w, 60 + P.barbe * 0.6, -22 + i * 15 + w, 70 + P.barbe); c.strokeStyle = "#c4bfca"; c.lineWidth = 4; c.stroke(); } }
  if (P.moustache) { for (const k of [-1, 1]) forme(c, [[fx, 34], [fx + k * 40, 30], [fx + k * 96, 58], [fx + k * 120, 34], [fx + k * 84, 78], [fx + k * 30, 58]], "#ece8ee", "#c4bfca", 3); }
  if (type === "boulanger") { forme(c, [[-78, -66], [-74, -104], [-116, -150], [-70, -208], [0, -222], [72, -206], [114, -150], [74, -104], [78, -66]], M.degrade(c, -110, 0, 110, 0, "#ffffff", "#ddd3c4"), "#d8d0c2", 4); }
  if (type === "voisin") { forme(c, [[-90, -56], [-86, -106], [0, -128], [86, -106], [90, -56]], "#33415c"); forme(c, [[d * 30, -70], [d * 120, -68], [d * 132, -52], [d * 30, -46]], "#26314a"); }
  if (type === "papa") { forme(c, [[-R + 2, 14], [-58, 48], [fx, 78], [58, 48], [R - 2, 14], [R * 0.86, 66], [R * 0.4, R + 3], [-R * 0.4, R + 3], [-R * 0.86, 66]], "rgba(92,60,40,.55)"); bouche(c, fx + d * 4, 56, o.bouche || "plat", o.voix); forme(c, [[-100, -16], [-106, -70], [-56, -122], [24, -130], [92, -98], [106, -40], [98, -10], [80, -56], [30, -78], [-30, -70], [-76, -50]], M.degrade(c, 0, -130, 0, -10, "#7a5238", "#4a3022")); for (const k of [-1, 1]) { c.beginPath(); c.roundRect(fx + k * 38 - 33, -38, 66, 58, 20); c.strokeStyle = "#1c1826"; c.lineWidth = 8; c.stroke(); c.fillStyle = "rgba(190,225,255,.12)"; c.fill(); } c.beginPath(); c.moveTo(fx - 5, -14); c.lineTo(fx + 5, -14); c.strokeStyle = "#1c1826"; c.lineWidth = 8; c.stroke(); }
  if (type === "maire" || type === "gaston") rond(c, -d * 88, -14, 26, "#ece8ee", 34);
  if (P.noir) { for (const k of [-1, 1]) forme(c, [[fx, 36], [fx + k * 40, 30], [fx + k * 82, 12], [fx + k * 66, 46], [fx + k * 28, 58]], "#231a22"); }
  if (type === "gaston") { forme(c, [[-104, -54], [-96, -104], [-20, -134], [84, -118], [112, -74], [60, -62], [-40, -58]], M.degrade(c, 0, -134, 0, -54, "#3a3f58", "#1f2234")); rond(c, 6, -132, 9, "#1f2234"); }
  if (type === "soldat" || type === "chastel") { const q = type === "soldat" ? "#1e1a28" : "#4a3322"; forme(c, [[-66, -62], [-60, -116], [0, -132], [60, -116], [66, -62]], q); forme(c, [[-146, -92], [-80, -58], [0, -46], [80, -58], [146, -92], [90, -40], [0, -28], [-90, -40]], q, type === "soldat" ? "#f0e2b0" : "#6b4c34", 6); if (type === "soldat") rond(c, -d * 62, -84, 13, "#c8323c"); }
  if (type === "bergere") { for (const k of [-1, 1]) for (let i = 0; i < 4; i++) rond(c, k * (92 + (i % 2) * 5), 24 + i * 30, 20 - i * 2, i === 3 ? "#c8323c" : "#f0c24a"); forme(c, [[-108, 6], [-118, -60], [-70, -122], [0, -136], [70, -122], [118, -60], [108, 6], [84, -48], [40, -76], [-40, -76], [-84, -48]], "#fdf9f0", "#e3d9c6", 5); rond(c, 0, -102, 15, "#d9879a"); }
  if (type === "roi") { for (const k of [-1, 1]) for (let i = 0; i < 6; i++) rond(c, k * (104 + 8 * Math.sin(i * 2)), -62 + i * 34, 32 - i, i % 2 ? "#f4f1f8" : "#ddd7e6"); for (let i = 0; i < 5; i++) rond(c, -66 + i * 33, -86 - 16 * Math.sin((i / 4) * Math.PI), 32, i % 2 ? "#f4f1f8" : "#ddd7e6"); poly(c, [[-62, -112], [-74, -190], [-34, -150], [0, -204], [34, -150], [74, -190], [62, -112]], "#f0b93a"); rond(c, 0, -204, 10, "#c8323c"); rond(c, -74, -190, 8, "#c8323c"); rond(c, 74, -190, 8, "#c8323c"); }
  c.restore(); bras(o.brasD, d, true); if (o.apres) o.apres(c); c.restore();
}
module.exports = { perso };
