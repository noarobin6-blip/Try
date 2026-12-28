// Mascotte du compte : le narrateur en ciré jaune, sa lanterne, et un monstre plutôt gentil derrière lui.
const fs = require("fs"), M = require("./moteur.js"), { perso } = require("./persos.js"), { rond, halo, hasard, forme, membre, poly } = M, k = M.createCanvas(1080, 1080), c = k.getContext("2d");
const g = c.createRadialGradient(540, 420, 60, 540, 540, 800); g.addColorStop(0, "#3fb0a2"); g.addColorStop(0.55, "#1f7480"); g.addColorStop(1, "#123a55"); c.fillStyle = g; c.fillRect(0, 0, 1080, 1080);
const r = hasard(6); for (let i = 0; i < 26; i++) { c.globalAlpha = 0.5; rond(c, r() * 1080, r() * 700, 3 + r() * 5, "#ffe9a8"); } c.globalAlpha = 1;
c.translate(540, 700); c.scale(0.83, 0.83); c.translate(-540, -640);
// le monstre : grosse ombre ronde et poilue, cornes, yeux curieux, crocs
const P = "#2b1f4a", P2 = "#3a2b63"; for (const s of [-1, 1]) forme(c, [[540 + s * 190, 250], [540 + s * 300, 190], [540 + s * 330, 20], [540 + s * 400, 180], [540 + s * 330, 330]], "#f3e2b8", "#cdb27c", 6);
const pts = []; for (let i = 0; i < 44; i++) { const a = Math.PI + (i / 43) * Math.PI, d = i % 2 ? 452 : 414; pts.push([540 + Math.cos(a) * d * 1.02, 600 + Math.sin(a) * d]); } pts.push([1010, 1300], [70, 1300]); poly(c, pts, P); rond(c, 540, 640, 385, P2, 400);
for (const s of [-1, 1]) { rond(c, 540 + s * 150, 335, 84, "#fff"); rond(c, 540 + s * 150 - s * 14, 372, 38, "#1a1329"); rond(c, 540 + s * 150 - s * 14 + 14, 358, 12, "#fff"); } 
// le narrateur
perso(c, "moi", { x: 540, y: 1480, t: 0.4, e: 2.05, oeil: "peur", bouche: "dents", regard: [0.25, -0.75], ombre: false, bord: "#fff1c4", brasD: [104, -262], brasG: [-96, -200] });
// pattes posées sur ses épaules
for (const s of [-1, 1]) { const x = 540 + s * 225, y = 930; membre(c, 540 + s * 470, 1080, x + s * 40, y + 10, 78, 58, P2); rond(c, x, y, 66, "#4a3a7a"); for (let i = -1; i <= 1; i++) { rond(c, x - s * 36 + i * 6, y + i * 42, 28, "#4a3a7a"); poly(c, [[x - s * 50, y + i * 42 - 12], [x - s * 94, y + i * 42 + 6], [x - s * 50, y + i * 42 + 16]], "#f3e2b8"); } }
fs.writeFileSync(process.argv[2], k.toBuffer("image/png"));
