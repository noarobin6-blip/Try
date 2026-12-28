// Moteur de pantins vectoriels : tout est dessiné par du code, image par image, sans modèle d'IA ni carte graphique.
const { createCanvas, GlobalFonts } = require("@napi-rs/canvas");
const W = 1080, H = 1920, IPS = +(process.env.IPS || 30), R = +(process.env.NETTETE || 1); // NETTETE=2 : vraie 4K
const fixe = (c) => c.setTransform(R, 0, 0, R, 0, 0);
const degrade = (c, x0, y0, x1, y1, a, b) => { const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, a); g.addColorStop(1, b); return g; };
const nuance = (k, f) => { const n = parseInt(k.slice(1), 16), m = (v) => Math.round(Math.min(255, Math.max(0, f > 0 ? v + (255 - v) * f : v * (1 + f)))); return `rgb(${m(n >> 16)},${m((n >> 8) & 255)},${m(n & 255)})`; };
const hasard = (g) => () => ((g = (g * 1664525 + 1013904223) >>> 0) / 4294967296);
const lerp = (a, b, u) => a + (b - a) * u;
const borne = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const doux = (u) => { u = borne(u); return u * u * (3 - 2 * u); };
const elan = (u) => { u = borne(u); const c = 1.6; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; }; // dépasse puis revient

function forme(c, pts, couleur, bord, ep = 3) { // polygone aux angles adoucis
  c.beginPath();
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[(i + 1) % n];
    const mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
    if (!i) c.moveTo(mx, my); else c.quadraticCurveTo(x0, y0, mx, my);
  }
  c.quadraticCurveTo(pts[0][0], pts[0][1], (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2);
  c.closePath(); c.fillStyle = couleur; c.fill();
  if (bord) { c.strokeStyle = bord; c.lineWidth = ep; c.stroke(); }
}
function poly(c, pts, couleur) { c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); c.fillStyle = couleur; c.fill(); }
function rond(c, x, y, r, couleur, ry = r) { c.beginPath(); c.ellipse(x, y, r, ry, 0, 0, 7); c.fillStyle = couleur; c.fill(); }
function membre(c, x0, y0, x1, y1, l0, l1, couleur, lisere) { // os effilé, avec un liseré de lumière d'un côté
  const a = Math.atan2(y1 - y0, x1 - x0), s = Math.sin(a), k = Math.cos(a);
  c.beginPath(); c.arc(x0, y0, l0, a + Math.PI / 2, a - Math.PI / 2); c.arc(x1, y1, l1, a - Math.PI / 2, a + Math.PI / 2); c.closePath();
  c.fillStyle = couleur; c.fill();
  if (lisere) { c.beginPath(); c.moveTo(x0 + s * l0, y0 - k * l0); c.lineTo(x1 + s * l1, y1 - k * l1); c.strokeStyle = lisere; c.lineWidth = 3.5; c.lineCap = "round"; c.stroke(); }
}
function pli(x0, y0, x1, y1, a, b, sens = 1) { // articulation à deux os : position du genou ou du coude
  const d = Math.min(a + b - 0.5, Math.hypot(x1 - x0, y1 - y0) || 1), t = Math.atan2(y1 - y0, x1 - x0);
  const o = Math.acos(borne((a * a + d * d - b * b) / (2 * a * d), -1, 1)) * sens;
  return [x0 + a * Math.cos(t + o), y0 + a * Math.sin(t + o)];
}
function pas(phase, foulee, leve) { // pied au sol pendant 60 % du cycle, puis levé vers l'avant
  const p = ((phase % 1) + 1) % 1;
  if (p < 0.6) return [lerp(foulee / 2, -foulee / 2, p / 0.6), 0];
  const u = (p - 0.6) / 0.4;
  return [lerp(-foulee / 2, foulee / 2, doux(u)), -Math.sin(u * Math.PI) * leve];
}
function ciel(c, arrets) { const g = c.createLinearGradient(0, 0, 0, H); arrets.forEach(([p, k]) => g.addColorStop(p, k)); c.fillStyle = g; c.fillRect(-400, -400, W + 800, H + 800); }
function halo(c, x, y, r, couleur, force = 1) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, couleur); g.addColorStop(1, couleur.replace(/[\d.]+\)$/, "0)")); c.globalAlpha = force; c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.globalAlpha = 1; }
let grain, flou, flou2;
function finir(c, n, vignette = 0.72) {
  if (!flou) { flou = createCanvas(W / 6, H / 6); flou2 = createCanvas(W / 24, H / 24); } // lumière diffuse : les zones claires débordent doucement
  const a = flou.getContext("2d"), b = flou2.getContext("2d"); a.imageSmoothingQuality = b.imageSmoothingQuality = "high"; a.drawImage(c.canvas, 0, 0, W / 6, H / 6); b.drawImage(flou, 0, 0, W / 24, H / 24); a.drawImage(flou2, 0, 0, W / 6, H / 6);
  c.save(); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high"; c.globalCompositeOperation = "soft-light"; c.globalAlpha = 0.45; c.drawImage(flou, 0, 0, W, H); c.globalCompositeOperation = "screen"; c.globalAlpha = 0.13; c.drawImage(flou, 0, 0, W, H); c.restore();
  const g = c.createRadialGradient(W / 2, H * 0.45, H * 0.28, W / 2, H * 0.5, H * 0.72);
  g.addColorStop(0, "rgba(4,3,10,0)"); g.addColorStop(1, `rgba(4,3,10,${vignette})`); c.fillStyle = g; c.fillRect(0, 0, W, H);
  if (!grain) { grain = createCanvas(256, 256); const k = grain.getContext("2d"), d = k.createImageData(256, 256), r = hasard(3); for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 7; } k.putImageData(d, 0, 0); }
  const ox = (n * 97) % 256, oy = (n * 61) % 256; for (let x = -ox; x < W; x += 256) for (let y = -oy; y < H; y += 256) c.drawImage(grain, x, y);
}
function sousTitre(c, mots, actif, accent = "#ffb52e", y = 1500) {
  c.font = '800 78px "Fira Sans", "Inter", sans-serif'; c.textBaseline = "middle"; c.lineJoin = "round";
  const l = mots.map((m) => c.measureText(m).width), e = 22; let x = (W - l.reduce((a, b) => a + b, 0) - e * (mots.length - 1)) / 2;
  mots.forEach((m, i) => { c.lineWidth = 16; c.strokeStyle = "rgba(8,6,16,.92)"; c.strokeText(m, x, y); c.fillStyle = i === actif ? accent : i < actif ? "#fff" : "rgba(255,255,255,.62)"; c.fillText(m, x, y); x += l[i] + e; });
}
module.exports = { R, fixe, degrade, nuance, createCanvas, GlobalFonts, W, H, IPS, hasard, lerp, borne, doux, elan, forme, poly, rond, membre, pli, pas, ciel, halo, finir, sousTitre };
