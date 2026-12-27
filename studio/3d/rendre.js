// node rendre.js plan.json dossier/ : une image JPEG par état.
const fs = require('fs');
const path = require('path');
let playwright;
try { playwright = require('playwright'); } catch { playwright = require(path.join(__dirname, 'node_modules/playwright')); }

(async () => {
  const [plan, dossier] = process.argv.slice(2);
  const etats = JSON.parse(fs.readFileSync(plan));
  const nav = await playwright.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await nav.newPage({ viewport: { width: 1080, height: 1920 } });
  const erreurs = [];
  page.on('pageerror', (e) => erreurs.push(e.message));
  await page.setContent('<body style="margin:0"></body>');
  await page.addScriptTag({ path: path.join(__dirname, 'node_modules/three/build/three.min.js') });
  await page.addScriptTag({ path: path.join(__dirname, 'monde.js') });
  if (erreurs.length) throw new Error(erreurs.join('\n'));
  for (let i = 0; i < etats.length; i++) {
    const url = await page.evaluate((e) => window.rendre(e), etats[i]);
    fs.writeFileSync(path.join(dossier, `${String(i).padStart(5, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
  }
  await nav.close();
})().catch((e) => { console.error(e); process.exit(1); });
