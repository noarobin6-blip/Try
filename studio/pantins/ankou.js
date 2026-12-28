// L'Ankou : pantin de profil (chapeau breton à rubans, gilet brodé, faux montée à l'envers) et sa charrette qui grince.
const M = require("./moteur.js");
const { forme, poly, rond, membre, pli, pas, hasard, lerp } = M;
const OS = "#cfc9b4", OS_O = "#9d977f", NOIR = "#1d1a2b", NOIR2 = "#2a2540", OR = "#e0a63a", BOIS = "#4a3428", BOIS2 = "#35251f";
const FOULEE = 330, CADENCE = 0.62;
const VITESSE = (FOULEE * CADENCE) / 0.6; // pixels par seconde, pour que les pieds ne glissent pas

function charrette(c, t, bord) {
  const a = (t * VITESSE) / 185, sx = Math.sin(t * 7.3) * 3 + Math.max(0, Math.sin(t * 2.1)) * 5;
  c.save(); c.translate(-690, sx);
  poly(c, [[-330, -330], [250, -330], [225, -250], [-300, -250]], BOIS2);
  const r = hasard(8); // les corps empilés sous le drap
  forme(c, [[-300, -335], [-270, -440], [-160, -470], [-60, -430], [40, -480], [150, -425], [215, -335]], "#b9b39c", bord, 3);
  for (let i = 0; i < 4; i++) { const x = -230 + i * 118; c.beginPath(); c.moveTo(x, -345); c.quadraticCurveTo(x + 18, -400, x + 46 * r(), -440); c.strokeStyle = "rgba(90,84,70,.55)"; c.lineWidth = 5; c.stroke(); }
  membre(c, 120, -345, 178, -262 + Math.sin(t * 3) * 7, 13, 8, OS_O); for (let i = 0; i < 4; i++) membre(c, 178, -262 + Math.sin(t * 3) * 7, 168 + i * 9, -222 + Math.sin(t * 3 + i) * 6, 5, 3, OS_O); // une main dépasse
  for (let i = 0; i < 6; i++) membre(c, -320 + i * 110, -250, -334 + i * 114, -395, 9, 8, BOIS, i % 2 ? null : bord);
  membre(c, -345, -372, 262, -372, 11, 11, BOIS, bord);
  membre(c, 200, -292, 640, -452, 15, 11, BOIS, bord); // le brancard
  c.save(); c.translate(-40, -185); c.rotate(a);
  c.lineWidth = 30; c.strokeStyle = BOIS2; c.beginPath(); c.arc(0, 0, 170, 0, 7); c.stroke();
  c.lineWidth = 8; c.strokeStyle = "#6d6a72"; c.beginPath(); c.arc(0, 0, 184, 0, 7); c.stroke();
  for (let i = 0; i < 10; i++) { const k = (i * Math.PI) / 5; membre(c, 0, 0, Math.cos(k) * 160, Math.sin(k) * 160, 13, 9, BOIS); }
  rond(c, 0, 0, 34, BOIS2); rond(c, 0, 0, 14, "#7d7a80"); c.restore();
  c.beginPath(); c.arc(-40, -185, 187, -2.6, -0.7); c.strokeStyle = bord; c.lineWidth = 4; c.stroke();
  c.restore();
}

function jambe(c, hx, hy, ph, dos, bord) {
  const [fx, fy] = pas(ph, FOULEE, 95), [gx, gy] = pli(hx, hy, fx + 10, fy - 34, 232, 226, -1);
  membre(c, hx, hy, gx, gy, 52, 33, dos ? "#141220" : NOIR, dos ? null : bord); // culotte bouffante
  membre(c, gx, gy, fx + 10, fy - 34, 20, 13, dos ? "#7d7863" : OS, dos ? null : bord);
  rond(c, gx, gy, 27, dos ? "#141220" : NOIR2);
  forme(c, [[fx - 34, fy + 2], [fx - 30, fy - 44], [fx + 26, fy - 46], [fx + 92, fy - 16], [fx + 88, fy + 2]], dos ? "#2c2019" : "#5b4030", dos ? null : bord, 3); // sabot
}

function tete(c, t, x, y, inc, bord, o = {}) {
  const oeil = "#ffcf6b";
  c.save(); c.translate(x, y); c.rotate(inc);
  for (let i = 0; i < 9; i++) { const v = Math.sin(t * 2.2 + i * 0.7) * 16; c.beginPath(); c.moveTo(-62 + i * 7, -30); c.quadraticCurveTo(-105 + i * 6 + v * 0.4, 70, -150 + i * 11 + v, 165 + (i % 3) * 22); c.strokeStyle = i % 2 ? "#e6e2d6" : "#b8b3a6"; c.lineWidth = 11 - (i % 3) * 2; c.lineCap = "round"; c.stroke(); } // cheveux blancs
  forme(c, [[-66, -58], [20, -84], [80, -62], [92, -18], [122, 22], [98, 34], [96, 58], [80, 104], [30, 120], [-6, 84], [-52, 52], [-74, 0]], M.degrade(c, -80, 40, 110, -40, "#a39c84", "#eae5d2"), bord, 3.5);
  forme(c, [[6, 38], [58, 36], [44, 66], [16, 78], [-14, 60]], OS_O); // joue creuse
  rond(c, 52, -8, 25, "#1b1622", 22); M.halo(c, 60, -6, 46, "rgba(255,190,80,0.75)"); if (o.tendre) { c.beginPath(); c.arc(56, -2, 17, Math.PI * 1.1, Math.PI * 1.9); c.strokeStyle = oeil; c.lineWidth = 8; c.lineCap = "round"; c.stroke(); } else rond(c, 60, -6, 7.5, oeil);
  poly(c, [[104, 20], [84, 10], [90, 34]], "#3a3340");
  const m = o.parle != null ? 2 + 26 * o.parle : 5 + 4 * Math.sin(t * 1.7); // la mâchoire tremble
  c.save(); c.translate(0, m); forme(c, [[96, 66], [70, 122], [22, 128], [2, 92], [40, 84]], OS, bord, 3); c.restore();
  for (let i = 0; i < 6; i++) poly(c, [[36 + i * 11, 66], [45 + i * 11, 66], [44 + i * 11, 80], [38 + i * 11, 80]], "#efe9d4");
  // chapeau breton : large bord, calotte ronde, ruban de velours et boucle
  forme(c, [[-88, -66], [-82, -150], [0, -176], [74, -148], [84, -72]], NOIR, bord, 3.5);
  poly(c, [[-88, -104], [84, -108], [86, -72], [-90, -66]], "#7a1f2b"); poly(c, [[6, -112], [42, -113], [42, -66], [6, -66]], OR); poly(c, [[15, -101], [33, -102], [33, -77], [15, -77]], "#7a1f2b");
  c.save(); c.rotate(-0.035); c.beginPath(); c.ellipse(2, -62, 216, 27, 0, 0, 7); c.fillStyle = NOIR; c.fill(); c.beginPath(); c.ellipse(2, -66, 214, 24, 0, Math.PI * 1.02, Math.PI * 1.98); c.strokeStyle = bord; c.lineWidth = 4; c.stroke(); c.restore();
  for (const k of [0, 1]) { const v = Math.sin(t * 2.6 + k) * 26; c.beginPath(); c.moveTo(-86, -80 + k * 8); c.bezierCurveTo(-170, -50 + v * 0.4, -190 - k * 26, 30 + v, -262 - k * 22, 52 + v * 1.4 + k * 40); c.strokeStyle = k ? "#5c1720" : "#7a1f2b"; c.lineWidth = 20; c.stroke(); } // rubans au vent
  c.restore();
}

function ankou(c, t, o = {}) {
  const bord = o.bord || "#ffb867", ph = o.phase ?? t * CADENCE, bal = Math.abs(Math.sin(ph * Math.PI * 2)) * 13, hx = 0, hy = -432 + bal, sx = 78, sy = -770 + bal * 1.25;
  if (o.charrette !== false) charrette(c, t, bord);
  jambe(c, hx - 8, hy, ph + 0.5, true, bord);
  const [mx, my] = o.main2 || [-62, -470 + bal]; // la main arrière tient le brancard
  const [ex, ey] = pli(sx - 40, sy + 40, mx, my, 178, 176, -1); membre(c, sx - 40, sy + 40, ex, ey, 34, 24, "#141220"); membre(c, ex, ey, mx, my, 17, 12, "#8a8570"); rond(c, mx, my, 17, "#8a8570");
  // la faux, lame retournée vers l'avant
  if (o.faux !== false) { const f = -0.16 + Math.sin(t * 1.3) * 0.02; c.save(); c.translate(150, -560 + bal); c.rotate(f); membre(c, 0, 420, 0, -620, 12, 10, BOIS, bord);
  c.beginPath(); c.moveTo(-8, -612); c.quadraticCurveTo(190, -742, 420, -560); c.quadraticCurveTo(205, -652, 2, -566); c.closePath(); c.fillStyle = M.degrade(c, 0, -700, 60, -560, "#eef3fb", "#8d97ab"); c.fill(); c.beginPath(); c.moveTo(8, -616); c.quadraticCurveTo(195, -734, 420, -560); c.strokeStyle = "#f3f6ff"; c.lineWidth = 5; c.stroke(); c.restore(); }
  jambe(c, hx + 10, hy, ph, false, bord);
  // buste : veste noire, gilet brodé d'or, côtes qui apparaissent
  const v = Math.sin(t * 2.4) * 14;
  forme(c, [[sx - 118, sy + 20], [sx - 30, sy - 34], [sx + 62, sy], [sx + 78, sy + 120], [hx + 92, hy + 26], [hx + 66, hy + 96], [hx - 74, hy + 104 + v], [hx - 128, hy + 44 + v], [sx - 158, sy + 176]], M.degrade(c, hx - 140, 0, hx + 150, 0, "#100e1b", "#332d4d"), bord, 4);
  forme(c, [[sx + 16, sy + 22], [sx + 62, sy + 16], [sx + 74, sy + 128], [hx + 80, hy + 12], [hx + 26, hy + 22], [sx - 6, sy + 156]], "#8c2330");
  for (let i = 0; i < 6; i++) { const u = i / 6, x = lerp(sx + 34, hx + 52, u), y = lerp(sy + 48, hy - 8, u); c.beginPath(); c.arc(x, y, 15, 0, 7); c.strokeStyle = OR; c.lineWidth = 4; c.stroke(); rond(c, x, y, 5, OR); }
  c.beginPath(); c.moveTo(sx + 14, sy + 26); c.quadraticCurveTo(sx - 8, sy + 160, hx + 24, hy + 18); c.strokeStyle = OR; c.lineWidth = 6; c.stroke();
  poly(c, [[hx - 104, hy + 6], [hx + 90, hy - 6], [hx + 92, hy + 26], [hx - 112, hy + 40]], "#553a2a"); poly(c, [[hx + 42, hy - 8], [hx + 78, hy - 10], [hx + 80, hy + 30], [hx + 44, hy + 32]], OR);
  membre(c, sx + 6, sy + 8, sx + 44, sy - 66, 27, 23, OS_O, bord); tete(c, t, sx + 64, sy - 128 + bal * 0.4, (o.nuque ?? 0.05) + Math.sin(t * 1.1) * 0.035, bord, o);
  // bras avant, main qui serre la faux
  const [gx, gy] = o.main || [163, -520 + bal], [cx, cy] = pli(sx - 24, sy + 48, gx, gy, 176, 170, 1);
  membre(c, sx - 24, sy + 48, cx, cy, 43, 30, NOIR2, bord); poly(c, [[cx - 32, cy - 14], [cx + 28, cy - 28], [cx + 34, cy + 2], [cx - 26, cy + 20]], OR);
  membre(c, cx, cy, gx, gy, 17, 12, OS, bord); for (let i = 0; i < 4; i++) membre(c, gx - 12, gy - 24 + i * 16, gx + 24, gy - 28 + i * 16, 9, 6, OS, i ? null : bord);
}
module.exports = { ankou, tete, VITESSE };
