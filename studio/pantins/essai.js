const fs = require("fs"), { spawn } = require("child_process"), M = require("./moteur.js"), A = require("./ankou.js");
const { W, H, IPS, hasard, lerp, doux, elan, forme, poly, rond, membre, borne } = M;
const c0 = M.createCanvas(W, H), c = c0.getContext("2d");
function nuages(t, k, g, y0, a) { const r = hasard(g); for (let i = 0; i < 9; i++) { const x = ((r() * 1900 + t * (6 + 9 * r())) % 1900) - 400, y = y0 + r() * 330; c.fillStyle = k; c.globalAlpha = a; for (let j = 0; j < 5; j++) { c.beginPath(); c.ellipse(x + j * 82, y + Math.sin(j * 2) * 14, 118, 27 + 15 * Math.sin(j + i), 0, 0, 7); c.fill(); } } c.globalAlpha = 1; }
function lande(t, dx) { // couches du fond vers l'avant, chacune glisse à sa vitesse
  M.ciel(c, [[0, "#0d1a33"], [0.26, "#1c3a55"], [0.42, "#3f6b6e"], [0.53, "#d79a4e"], [0.60, "#f2b75c"], [1, "#1a1626"]]);
  const r0 = hasard(4); for (let i = 0; i < 70; i++) rond(c, r0() * W, r0() * 620, 1 + r0() * 2, `rgba(230,240,255,${0.25 + 0.5 * Math.abs(Math.sin(t * 1.5 + i))})`);
  M.halo(c, 700 - dx * 0.02, 1060, 620, "rgba(255,196,104,0.62)"); rond(c, 700 - dx * 0.02, 1066, 78, "#ffe2a0");
  nuages(t, "#294a5e", 3, 330, 0.55); nuages(t, "#e39a55", 5, 760, 0.32);
  const g = c.createLinearGradient(0, 1080, 0, 1240); g.addColorStop(0, "#5a4a5c"); g.addColorStop(1, "#33304a"); c.save(); c.translate(-dx * 0.1, 0);
  c.fillStyle = "#6e5560"; c.beginPath(); c.moveTo(-200, 1300); for (let x = -200; x <= 2200; x += 40) c.lineTo(x, 1108 - 46 * Math.sin(x / 310) - 18 * Math.sin(x / 97)); c.lineTo(2200, 1300); c.fill();
  // le bourg : clocher à jour et maisons aux fenêtres allumées
  c.fillStyle = "#3c3149"; poly(c, [[250, 1130], [250, 930], [276, 930], [298, 760], [320, 930], [346, 930], [346, 1130]], "#3c3149"); poly(c, [[284, 905], [312, 905], [312, 868], [298, 850], [284, 868]], "#e7a457");
  for (let i = 0; i < 7; i++) { const x = 60 + i * 92 + (i > 2 ? 90 : 0), h = 48 + (i % 3) * 14; poly(c, [[x, 1140], [x, 1140 - h], [x + 38, 1106 - h], [x + 76, 1140 - h], [x + 76, 1140]], "#3c3149"); poly(c, [[x + 26, 1128], [x + 26, 1108], [x + 44, 1108], [x + 44, 1128]], Math.sin(t * 3 + i * 2) > -0.93 ? "#ffd27a" : "#8a6a48"); }
  c.restore();
  c.save(); c.translate(-dx * 0.3, 0); c.fillStyle = "#3a3048"; c.beginPath(); c.moveTo(-300, 1500); for (let x = -300; x <= 3000; x += 40) c.lineTo(x, 1196 - 30 * Math.sin(x / 260 + 1) - 10 * Math.sin(x / 61)); c.lineTo(3000, 2400); c.lineTo(-300, 2400); c.fill();
  const r = hasard(12); for (let i = 0; i < 9; i++) { const x = -120 + i * 300 + r() * 90, h = 120 + r() * 170, l = 30 + r() * 22; const p = [[x - l, 1240], [x - l * 0.95, 1225 - h * 0.55], [x - l * 0.6, 1206 - h * 0.9], [x - l * 0.05, 1200 - h], [x + l * 0.5, 1212 - h * 0.88], [x + l * 0.82, 1224 - h * 0.45], [x + l * 1.05, 1240]]; poly(c, p, "#2c2540"); c.beginPath(); p.slice(3).forEach(([a, b], k) => (k ? c.lineTo(a, b) : c.moveTo(a, b))); c.strokeStyle = "rgba(255,184,103,.6)"; c.lineWidth = 4; c.lineJoin = "round"; c.stroke(); } // menhirs
  c.restore();
}
function sol(t, dx, y) { c.save(); c.translate(-dx, 0); c.fillStyle = "#1c1729"; c.fillRect(-600, y, 9000, 900); poly(c, [[-600, y - 4], [8400, y - 4], [8400, y + 26], [-600, y + 26]], "#4a3440");
  const r = hasard(21); for (let i = 0; i < 150; i++) { const x = -500 + i * 40 + r() * 30, h = 20 + r() * 58, o = Math.sin(t * 2 + i) * 7; c.beginPath(); c.moveTo(x, y + 6); c.quadraticCurveTo(x + 3, y - h * 0.5, x + o + 8, y - h); c.strokeStyle = i % 3 ? "#2b2338" : "#8a6a3a"; c.lineWidth = 4; c.lineCap = "round"; c.stroke(); if (i % 4 == 0) { rond(c, x + o + 8, y - h, 7, "#f0bf3c"); rond(c, x + o + 18, y - h + 12, 5, "#d79a2a"); } } // ajoncs en fleur
  c.restore(); }
function devant(t, dx) { c.save(); c.translate(-dx * 1.9, 0); const r = hasard(33); for (let i = 0; i < 26; i++) { const x = -300 + i * 330 + r() * 160; for (let j = 0; j < 9; j++) { const o = Math.sin(t * 1.6 + i + j) * 12; c.beginPath(); c.moveTo(x + j * 14, H + 30); c.quadraticCurveTo(x + j * 14, H - 160, x + (j - 4) * 44 + o, H - 230 - r() * 120); c.strokeStyle = "#0c0a16"; c.lineWidth = 13; c.stroke(); } } c.restore();
  for (let i = 0; i < 5; i++) { const x = ((i * 520 + t * (26 + i * 9)) % 2600) - 700, y = 1360 + (i % 3) * 60; c.save(); c.translate(x, y); c.scale(1, 0.16); M.halo(c, 0, 0, 560, "rgba(190,214,214,0.34)"); c.restore(); } } // brume
function cercles(t, x, y) { for (let i = 0; i < 3; i++) { const u = (t * 0.9 + i / 3) % 1; c.beginPath(); c.arc(x, y, 60 + u * 240, -2.2, -0.9); c.strokeStyle = `rgba(255,214,140,${0.6 * (1 - u)})`; c.lineWidth = 7; c.lineCap = "round"; c.stroke(); } } // le grincement, visible

function gros(t) { const dx = t * A.VITESSE * 0.55; lande(t, 300 + dx); sol(t, dx, 1980); const z = 1.62 + 0.10 * doux(t / 3); c.save(); c.translate(470 + t * 26, 2320); c.scale(z, z); A.ankou(c, t, {}); c.restore(); }
function large(t) { const dx = 200 + t * 46; lande(t, dx + 260); const y = 1330; sol(t, dx, y); c.save(); const z = 0.62; c.translate(560 + t * 24, y + 6); c.scale(z, z); A.ankou(c, t * 1.0, {}); c.restore(); cercles(t, 105 + t * 24, y - 150); devant(t, dx); }
function carte(t) {
  c.fillStyle = "#120b16"; c.fillRect(0, 0, W, H); M.halo(c, W / 2, 820, 900, "rgba(140,35,48,0.42)");
  const o = elan(t / 0.5); c.save(); c.translate(W / 2, 960); c.scale(0.82 + 0.18 * o, 0.82 + 0.18 * o); c.translate(-W / 2, -960);
  for (const [x, s] of [[110, 1], [970, -1]]) for (let i = 0; i < 13; i++) { const y = 230 + i * 118; c.save(); c.translate(x, y); c.rotate(Math.PI / 4 + Math.sin(t * 1.2 + i) * 0.04); c.strokeStyle = "#e0a63a"; c.lineWidth = 6; c.strokeRect(-24, -24, 48, 48); c.fillStyle = i % 2 ? "#8c2330" : "#e0a63a"; c.fillRect(-10, -10, 20, 20); c.restore(); } // broderie bigoudène
  c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#f3e6c4"; c.font = '900 150px "Inter"'; c.fillText("L'ANKOU", W / 2, 300); c.fillStyle = "#e0603f"; c.font = '700 44px "Inter"'; c.fillText("[ L'OUVRIER DE LA MORT ]", W / 2, 412);
  c.fillStyle = "#b9a98a"; c.font = '700 26px "Inter"'; c.fillText("NIVEAU DE DANGER", W / 2, 482); const n = Math.floor(borne((t - 0.45) / 1.3) * 20); c.strokeStyle = "#f3e6c4"; c.lineWidth = 4; c.strokeRect(238, 508, 604, 46); for (let i = 0; i < n; i++) { c.fillStyle = i < 9 ? "#57b86a" : i < 15 ? "#f0b93a" : "#e0402f"; c.fillRect(246 + i * 29.5, 516, 24, 30); }
  c.save(); c.beginPath(); c.rect(210, 610, 660, 800); c.clip(); M.ciel(c, [[0, "#0d1a33"], [0.45, "#3f6b6e"], [0.7, "#d79a4e"], [1, "#1a1626"]]); M.halo(c, 560, 1120, 460, "rgba(255,196,104,0.6)"); c.save(); c.translate(500 + Math.sin(t) * 8, 1660); c.scale(1.5 + t * 0.03, 1.5 + t * 0.03); c.translate(-90, 330); A.ankou(c, 0.4 + t * 0.12, { charrette: false }); c.restore(); c.restore();
  c.strokeStyle = "#e0a63a"; c.lineWidth = 10; c.strokeRect(210, 610, 660, 800); c.fillStyle = "#f3e6c4"; c.font = '700 36px "Inter"'; c.fillText("BRETAGNE · FINISTÈRE", W / 2, 1680); c.fillStyle = "#e0603f"; c.font = '700 32px "Inter"'; const txt = "SI ÇA GRINCE, N'OUVRE PAS"; c.fillText(txt.slice(0, Math.floor(borne((t - 0.9) / 1.1) * txt.length)), W / 2, 1736); c.restore(); c.textAlign = "left";
}
function regard(t) { const dx = t * 30; lande(t, 420 + dx); const z = 2.5 + 0.55 * doux(t / 2.6); c.save(); c.translate(330 - t * 14, 3060 + 520 * doux(t / 2.6)); c.scale(z, z); A.ankou(c, 1.1 + t * 0.35, { charrette: false }); c.restore(); }
const D = JSON.parse(fs.readFileSync("mots.json")), plans = [[0, gros], [D.t[0], large], [D.t[1], regard], [D.t[2], carte]], FIN = D.fin;
const mots = D.mots;
function image(n) { const t = n / IPS; let i = plans.length - 1; while (t < plans[i][0]) i--; c.setTransform(1, 0, 0, 1, 0, 0); plans[i][1](t - plans[i][0]); c.setTransform(1, 0, 0, 1, 0, 0); M.finir(c, n, i == 3 ? 0.5 : 0.7);
  const f = t - (plans[i + 1] || [FIN])[0]; if (t < 0.5) { c.fillStyle = `rgba(4,3,10,${1 - t / 0.5})`; c.fillRect(0, 0, W, H); }
  const b = mots.find((b) => t >= b.debut && t < b.fin); if (b) { let a = 0; b.instants.forEach((x, k) => { if (t >= x) a = k; }); M.sousTitre(c, b.mots, a, "#ffb52e", i == 3 ? 1560 : 1500); } }
if (process.argv[2] === "vues") { for (const s of process.argv.slice(3)) { image(Math.round(+s * IPS)); fs.writeFileSync(`/tmp/claude-0/s/429534458575/scratchpad/k_${s}.jpg`, c0.toBuffer("image/jpeg", 88)); } }
else { const p = spawn("ffmpeg", ["-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", IPS, "-i", "-", ...(process.argv[3] ? ["-i", process.argv[3], "-c:a", "aac", "-b:a", "192k", "-shortest"] : []), "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", process.argv[2]], { stdio: ["pipe", "inherit", "inherit"] });
  (async () => { const t0 = Date.now(); for (let n = 0; n < FIN * IPS; n++) { image(n); if (!p.stdin.write(Buffer.from(c0.data()))) await new Promise((r) => p.stdin.once("drain", r)); } p.stdin.end(); console.log("rendu", (Date.now() - t0) / 1000, "s"); })(); }
