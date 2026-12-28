// Couverture 1080x1920 : le texte reste dans le carré central, visible dans la grille du profil.
const fs = require("fs"), M = require("./moteur.js"), L = require("./lande.js"), A = require("./ankou.js"), { W, H, halo, rond } = M;
const k = M.createCanvas(W, H), c = k.getContext("2d"); L.lande(c, 1.2, 380); c.save(); c.translate(420, 2560); c.scale(2.05, 2.05); A.ankou(c, 1.2, { charrette: false }); c.restore();
const g = c.createLinearGradient(0, 1080, 0, H); g.addColorStop(0, "rgba(6,5,16,0)"); g.addColorStop(0.45, "rgba(6,5,16,.82)"); g.addColorStop(1, "rgba(6,5,16,.95)"); c.fillStyle = g; c.fillRect(0, 1000, W, H - 1000);
const t = (s, y, p, q) => { c.font = `900 ${p}px "Inter"`; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; c.lineWidth = p * 0.17; c.strokeStyle = "#07060f"; c.strokeText(s, W / 2, y); c.fillStyle = q; c.fillText(s, W / 2, y); };
t("INTERDIT DE MOURIR", 1235, 94, "#fff"); t("LE 31 DÉCEMBRE", 1362, 118, "#ffb52e"); M.finir(c, 3, 0.45); fs.writeFileSync(process.argv[2], k.toBuffer("image/jpeg", 93));
