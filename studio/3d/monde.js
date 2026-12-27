/* Biscotteville en blocs : décors, personnages et caméra. Original, sans élément de jeu existant.
   window.rendre(etat) dessine une image ; etat vient de monter.py. */
const L = 1080, H = 1920;
const rendu = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
rendu.setSize(L, H);
rendu.shadowMap.enabled = true;
rendu.shadowMap.type = THREE.PCFSoftShadowMap;
rendu.outputEncoding = THREE.sRGBEncoding;
document.body.appendChild(rendu.domElement);
const camera = new THREE.PerspectiveCamera(46, L / H, 0.1, 200);

const matieres = new Map();
const mat = (c) => {
  if (!matieres.has(c)) matieres.set(c, new THREE.MeshLambertMaterial({ color: new THREE.Color(c).convertSRGBToLinear() }));
  return matieres.get(c);
};
function bloc(parent, w, h, d, c, x = 0, y = 0, z = 0, rz = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(c));
  m.position.set(x, y, z);
  m.rotation.z = rz;
  m.castShadow = m.receiveShadow = true;
  parent.add(m);
  return m;
}
function pancarte(parent, texte, w, h, x, y, z, fond, encre) {
  const c = document.createElement('canvas');
  c.width = 512; c.height = Math.round(512 * h / w);
  const g = c.getContext('2d');
  g.fillStyle = fond; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = encre; g.textAlign = 'center'; g.textBaseline = 'middle';
  let taille = c.height * 0.62;
  do { g.font = `bold ${taille}px "DejaVu Sans"`; taille -= 4; } while (g.measureText(texte).width > 480);
  g.fillText(texte, 256, c.height / 2);
  const tex = new THREE.CanvasTexture(c);
  tex.encoding = THREE.sRGBEncoding;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex }));
  m.position.set(x, y, z);
  parent.add(m);
}

/* ---------- personnages ---------- */
function visage(tete, z, ecart, y, taille) {
  const yeux = [-1, 1].map((s) => {
    const oeil = new THREE.Group();
    bloc(oeil, taille, taille, 0.06, '#ffffff');
    bloc(oeil, taille * 0.5, taille * 0.55, 0.04, '#1c1420', 0, -0.02, 0.05);
    oeil.position.set(s * ecart, y, z);
    tete.add(oeil);
    return oeil;
  });
  return yeux;
}
function membre(parent, w, h, d, c, x, y, bout) {
  const pivot = new THREE.Group();
  pivot.position.set(x, y, 0);
  bloc(pivot, w, h, d, c, 0, -h / 2, 0);
  if (bout) bloc(pivot, w + 0.02, 0.22, d + 0.02, bout, 0, -h - 0.05, 0);
  parent.add(pivot);
  return pivot;
}
const FABRIQUES = {
  lulu() {
    const g = new THREE.Group(), corps = new THREE.Group(), tete = new THREE.Group();
    const jambes = [-0.22, 0.22].map((x) => membre(g, 0.32, 0.65, 0.34, '#2449c9', x, 0.8, '#e8323c'));
    bloc(corps, 0.9, 0.95, 0.55, '#ffd23f', 0, 1.25);
    const bras = [-0.6, 0.6].map((x) => membre(corps, 0.24, 0.8, 0.3, '#ffd23f', x, 1.65, '#ffcf9e'));
    bloc(tete, 1.15, 1.05, 0.95, '#ffcf9e', 0, 0.5);
    bloc(tete, 1.25, 0.35, 1.05, '#7a3d1d', 0, 1.1);
    bloc(tete, 1.25, 0.8, 0.2, '#7a3d1d', 0, 0.6, -0.55);
    bloc(tete, 0.4, 0.4, 0.4, '#7a3d1d', 0.55, 1.35, 0);
    const yeux = visage(tete, 0.5, 0.26, 0.6, 0.32);
    const bouche = bloc(tete, 0.3, 0.07, 0.05, '#5a1030', 0, 0.22, 0.5);
    tete.position.y = 1.72;
    corps.add(tete);
    g.add(corps);
    return { g, corps, tete, bras, jambes, bouche, yeux, haut: 3.0, visee: 2.2 };
  },
  biquette() {
    const g = new THREE.Group(), corps = new THREE.Group(), tete = new THREE.Group();
    const jambes = [-0.3, 0.3].map((x) => membre(g, 0.42, 0.8, 0.42, '#2a2140', x, 0.95, '#1c1420'));
    bloc(corps, 1.25, 1.25, 0.7, '#ff2f86', 0, 1.6);
    bloc(corps, 0.36, 0.5, 0.05, '#ffffff', 0, 1.98, 0.36);
    [['#2449c9', -0.14], ['#ffffff', 0], ['#e8323c', 0.14]].forEach(([c, d]) => bloc(corps, 0.14, 1.55, 0.05, c, d, 1.6, 0.39, -0.7));
    const bras = [-0.82, 0.82].map((x) => membre(corps, 0.34, 1.0, 0.4, '#ff2f86', x, 2.15, '#fffaf3'));
    bloc(tete, 1.35, 1.15, 1.0, '#fffaf3', 0, 0.55);
    bloc(tete, 0.85, 0.5, 0.35, '#ffd3bd', 0, 0.27, 0.6);
    [-0.14, 0.14].forEach((x) => bloc(tete, 0.09, 0.09, 0.05, '#1c1420', x, 0.38, 0.79));
    [-1, 1].forEach((s) => {
      bloc(tete, 0.55, 0.28, 0.2, '#f4ede4', s * 0.92, 0.72, 0, s * -0.25);
      bloc(tete, 0.22, 0.55, 0.22, '#ffbf45', s * 0.42, 1.34, -0.1, s * -0.3);
      bloc(tete, 0.18, 0.35, 0.18, '#ffbf45', s * 0.62, 1.66, -0.1, s * -0.9);
      bloc(tete, 0.55, 0.34, 0.08, '#120e18', s * 0.34, 0.76, 0.55);
      bloc(tete, 0.18, 0.06, 0.02, '#ffffff', s * 0.34 - 0.1, 0.84, 0.6);
    });
    bloc(tete, 0.2, 0.08, 0.08, '#120e18', 0, 0.84, 0.55);
    bloc(tete, 0.25, 0.4, 0.2, '#fffaf3', 0, -0.2, 0.55);
    const bouche = bloc(tete, 0.34, 0.07, 0.06, '#5a1030', 0, 0.14, 0.8);
    tete.position.y = 2.22;
    const cle = new THREE.Group();
    bloc(cle, 0.18, 0.18, 0.7, '#ffcf33', 0, 0, -0.35);
    [-0.34, 0.34].forEach((x) => bloc(cle, 0.5, 0.62, 0.16, '#ffcf33', x, 0, -0.78));
    cle.position.set(0, 1.7, -0.35);
    cle.visible = false;
    corps.add(cle);
    corps.add(tete);
    g.add(corps);
    return { cle, g, corps, tete, bras, jambes, bouche, haut: 4.0, visee: 2.9 };
  },
  jeanmi() {
    const g = new THREE.Group(), corps = new THREE.Group(), tete = new THREE.Group();
    const jambes = [-0.22, 0.22].map((x) => membre(g, 0.16, 0.7, 0.16, '#3a2416', x, 0.8, '#1c1420'));
    bloc(corps, 0.95, 2.6, 0.75, '#e59a3c', 0, 2.0);
    bloc(corps, 0.75, 0.3, 0.65, '#e59a3c', 0, 3.42);
    [1.05, 1.5, 3.1].forEach((y) => bloc(corps, 0.85, 0.14, 0.03, '#ffe0a3', 0, y, 0.39, 0.35));
    const yeux = visage(corps, 0.42, 0.22, 2.7, 0.36);
    const bouche = bloc(corps, 0.4, 0.08, 0.05, '#5a1030', 0, 2.2, 0.4);
    const bras = [-0.58, 0.58].map((x) => membre(corps, 0.14, 0.95, 0.14, '#3a2416', x, 2.0, '#e59a3c'));
    corps.add(tete);
    g.add(corps);
    return { g, corps, tete, bras, jambes, bouche, yeux, haut: 3.6, visee: 2.5 };
  },
  gerard() {
    const g = new THREE.Group(), corps = new THREE.Group(), tete = new THREE.Group();
    const jambes = [-0.3, 0.3].map((x) => membre(g, 0.15, 0.6, 0.15, '#ff7a45', x, 0.65, '#ff7a45'));
    bloc(corps, 1.5, 1.35, 1.0, '#8c93ab', 0, 1.3);
    bloc(corps, 1.2, 0.35, 0.85, '#3fb597', 0, 2.05);
    bloc(corps, 0.22, 0.85, 0.06, '#d0263c', 0, 1.4, 0.53);
    bloc(corps, 0.6, 0.4, 0.5, '#6b728a', 0, 1.0, -0.65);
    const bras = [-0.86, 0.86].map((x) => membre(corps, 0.24, 1.05, 0.75, '#6b728a', x, 1.9));
    bloc(tete, 1.15, 1.0, 0.95, '#a3aabf', 0, 0.5);
    const yeux = visage(tete, 0.5, 0.28, 0.65, 0.34);
    [-1, 1].forEach((s) => bloc(tete, 0.5, 0.13, 0.06, '#1c1420', s * 0.28, 0.91, 0.55, s * 0.35));
    bloc(tete, 0.34, 0.16, 0.45, '#ffb02e', 0, 0.33, 0.66);
    const bouche = bloc(tete, 0.28, 0.1, 0.35, '#e07c14', 0, 0.19, 0.6);
    tete.position.y = 2.2;
    corps.add(tete);
    g.add(corps);
    return { g, corps, tete, bras, jambes, bouche, yeux, haut: 3.2, visee: 2.4 };
  },
};
function passant(parent, x, z, c) {
  const p = new THREE.Group();
  [-0.18, 0.18].forEach((d) => bloc(p, 0.26, 0.6, 0.3, '#2a2140', d, 0.3));
  bloc(p, 0.75, 0.8, 0.45, c, 0, 1.0);
  bloc(p, 0.6, 0.6, 0.55, '#ffcf9e', 0, 1.72);
  [-0.13, 0.13].forEach((d) => bloc(p, 0.09, 0.11, 0.03, '#1c1420', d, 1.76, 0.29));
  const bras = [-0.49, 0.49].map((d) => membre(p, 0.2, 0.7, 0.25, c, d, 1.38, '#ffcf9e'));
  p.position.set(x, 0, z);
  parent.add(p);
  return { p, bras };
}

/* ---------- décors ---------- */
function maison(s, x, z, w, h, mur, toit) {
  bloc(s, w, h, 2, mur, x, h / 2, z);
  bloc(s, w + 0.5, 0.45, 2.5, toit, x, h + 0.2, z);
  bloc(s, w * 0.65, 0.45, 1.9, toit, x, h + 0.65, z);
  for (let j = 0; j < Math.floor((h - 1) / 1.5); j++)
    for (const d of [-w / 4, w / 4]) bloc(s, w / 3.4, 0.8, 0.08, '#bfeaff', x + d, 1.9 + j * 1.5, z + 1.02);
  bloc(s, 0.7, 1.2, 0.08, '#6b3b22', x, 0.6, z + 1.03);
}
function arbre(s, x, z) {
  bloc(s, 0.45, 1.3, 0.45, '#7a4a2a', x, 0.65, z);
  bloc(s, 1.7, 1.2, 1.7, '#3fae5a', x, 1.8, z);
  bloc(s, 1.1, 0.7, 1.1, '#52c46c', x, 2.7, z);
}
function exterieur(s, nom) {
  bloc(s, 80, 0.2, 80, nom === 'rue' ? '#8b8794' : nom === 'place_nuit' ? '#6d6590' : '#e8d3ae', 0, -0.1, 0);
  for (let i = -6; i <= 6; i++)
    for (let j = -2; j <= 5; j++) if ((i + j) % 2 === 0) bloc(s, 1.9, 0.02, 1.9, nom === 'rue' ? '#7f7b89' : nom === 'place_nuit' ? '#635b85' : '#dcc298', i * 2, 0.011, j * 2);
  arbre(s, -5.2, -2.5); arbre(s, 5.2, -2.5);
  if (nom === 'rue') {
    maison(s, -5.6, -7, 4, 5, '#b9a2ff', '#6a4fc4');
    maison(s, 0, -7.5, 5, 6.5, '#ffc2a1', '#d9694a');
    maison(s, 5.6, -7, 4, 4.5, '#9fe0ff', '#3b88b5');
    pancarte(s, 'BOULANGERIE', 3.6, 0.8, 0, 2.0, -6.4, '#ffffff', '#7a3d1d');
    bloc(s, 4, 0.3, 1, '#e8323c', 0, 1.45, -6.1);
    for (let i = -4; i <= 4; i++) bloc(s, 1.2, 0.03, 0.3, '#ffe45c', i * 2.2, 0.03, 3.4);
  } else {
    bloc(s, 7.6, 0.5, 3.4, '#f7e6bd', 0, 0.25, -7);
    bloc(s, 7, 4.6, 2.4, '#f3d9a6', 0, 2.8, -7.6);
    for (let i = 0; i < 5; i++) bloc(s, 0.5, 3.8, 0.5, '#fffaf0', -2.8 + i * 1.4, 2.4, -6.1);
    bloc(s, 7.8, 0.6, 3, '#e0b266', 0, 4.6, -6.9);
    bloc(s, 5.4, 0.6, 2.6, '#e0b266', 0, 5.2, -7);
    bloc(s, 2.8, 0.6, 2.2, '#e0b266', 0, 5.8, -7.1);
    pancarte(s, 'MAIRIE', 3.4, 0.75, 0, 4.6, -5.38, '#fffaf0', '#1c1420');
    bloc(s, 0.12, 2, 0.12, '#444444', 0, 7, -7);
    ['#2449c9', '#ffffff', '#e8323c'].forEach((c, i) => bloc(s, 0.5, 0.9, 0.08, c, 0.35 + i * 0.5, 7.5, -7));
    maison(s, -7, -5.5, 3.4, 4.2, '#ff9aa2', '#c94a5a');
    maison(s, 7, -5.5, 3.4, 4.8, '#8fd9c4', '#2f8f7a');
  }
}
function bureau(s) {
  bloc(s, 40, 0.2, 40, '#a5653a', 0, -0.1);
  bloc(s, 30, 16, 0.3, '#ff9cc4', 0, 8, -4.6);
  for (let i = -4; i <= 4; i++) bloc(s, 0.7, 16, 0.05, '#ffb6d4', i * 2.1, 8, -4.42);
  bloc(s, 4.0, 2.6, 0.2, '#ffbf45', 0, 4.9, -4.35);
  pancarte(s, 'BOSS', 3.6, 2.2, 0, 4.9, -4.22, '#fffaf0', '#ff2f86');
  [-4.2, 4.2].forEach((x) => {
    bloc(s, 1, 1, 1, '#d9694a', x, 0.5, -3.4);
    bloc(s, 1.4, 1.6, 1.2, '#3fae5a', x, 1.8, -3.4);
  });
  bloc(s, 1.9, 3.2, 0.3, '#6a2f8f', 0, 1.9, -2.2);
}
const scenes = new Map();
function monde(nom) {
  if (scenes.has(nom)) return scenes.get(nom);
  const s = new THREE.Scene();
  const nuit = nom === 'place_nuit';
  const ciel = { place: '#7fd3ff', place_nuit: '#1c1448', bureau: '#ff9cc4', rue: '#ffd58a' }[nom];
  s.background = new THREE.Color(ciel);
  s.add(new THREE.HemisphereLight(nuit ? '#9a8cff' : '#ffffff', nuit ? '#2a2050' : '#8a6a50', nuit ? 0.75 : 0.62));
  const soleil = new THREE.DirectionalLight(nuit ? '#b9b0ff' : '#fff1d0', nuit ? 0.55 : 0.75);
  soleil.position.set(6, 12, 8);
  soleil.castShadow = true;
  soleil.shadow.mapSize.set(1024, 1024);
  Object.assign(soleil.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12 });
  s.add(soleil);
  if (nom === 'bureau') bureau(s); else exterieur(s, nom);
  if (nuit) for (let i = 0; i < 90; i++) {
    const e = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.1), new THREE.MeshBasicMaterial({ color: '#ffffff' }));
    e.position.set(((i * 37) % 60) - 30, 7 + ((i * 13) % 17), -18);
    s.add(e);
  }
  const acteurs = {};
  for (const n of Object.keys(FABRIQUES)) { acteurs[n] = FABRIQUES[n](); s.add(acteurs[n].g); }
  const foule = ['#2f7dff', '#ffb02e', '#3fae5a', '#e8323c', '#9b59ff', '#00b8b0']
    .map((c, i) => passant(s, (i % 2 ? 1 : -1) * (2.6 + (i % 3)), -3.6 + (i % 3) * 0.7, c));
  const confettis = Array.from({ length: 140 }, (_, i) => {
    const c = bloc(s, 0.11, 0.18, 0.02, ['#ff2f86', '#ffe45c', '#2f7dff', '#3fae5a'][i % 4]);
    c.castShadow = false;
    return c;
  });
  const v = { s, acteurs, foule, confettis };
  scenes.set(nom, v);
  return v;
}

/* ---------- mise en scène ---------- */
/* Un personnage peut grandir pendant une scène : tailles = {nom: [avant, après]}. */
function taille(e, nom) {
  const [de, a] = (e.tailles && e.tailles[nom]) || [1, 1];
  const p = Math.min(e.t / 0.6, 1);
  return de + (a - de) * p * p * (3 - 2 * p);
}
window.rendre = (e) => {
  const { s, acteurs, foule, confettis } = monde(e.decor);
  const places = [[], [0], [-1.25, 1.25], [-2.1, 0, 2.1]][e.persos.length];
  for (const [nom, a] of Object.entries(acteurs)) {
    const rang = e.persos.indexOf(nom);
    a.g.visible = rang >= 0;
    if (rang < 0) continue;
    const parle = nom === e.qui, n = parle ? e.niveau : 0, t = e.t;
    a.g.scale.setScalar(taille(e, nom));
    a.g.position.set(places[rang], parle ? Math.abs(Math.sin(t * 9)) * n * 0.35 : 0, parle ? 0.3 : 0);
    const dos = e.dos.includes(nom);
    a.g.rotation.y = dos ? Math.PI - 0.35 : -places[rang] * 0.17;
    if (a.cle) { a.cle.visible = e.cle; a.cle.rotation.z = e.fige ? 0.6 : e.temps * 2.5; }
    a.corps.rotation.z = parle ? Math.sin(t * 7) * 0.06 : Math.sin(t * 2 + rang) * 0.025;
    a.tete.rotation.set(parle ? Math.sin(t * 8) * n * 0.18 : 0, parle ? 0 : -places[rang] * 0.25, 0);
    a.bras.forEach((b, i) => {
      const signe = i ? 1 : -1;
      const geste = parle ? 0.35 + n * 1.3 + Math.sin(t * 6 + i * 2) * 0.35 : 0.08;
      b.rotation.z = signe * (e.effet === 'secousse' && parle ? 2.4 + Math.sin(t * 22 + i) * 0.4 : geste);
    });
    a.bouche.scale.y = 1 + n * 4.5;
    if (a.yeux) a.yeux.forEach((o) => { o.scale.y = (t + rang * 1.3) % 3.1 < 0.12 ? 0.12 : 1; });
  }
  foule.forEach((f, i) => {
    f.p.visible = e.foule;
    const h = e.fige ? 0 : e.temps;
    f.p.position.y = Math.abs(Math.sin(h * 7)) * 0.5;
    f.p.rotation.y = Math.sin(h * 3 + i) * 0.6;
    f.bras.forEach((b, j) => { b.rotation.z = (j ? 1 : -1) * (2.3 + Math.sin(e.temps * 9 + i) * 0.5); });
  });
  confettis.forEach((c, i) => {
    c.visible = e.foule && !e.fige && !e.sobre;
    c.position.set(((i * 53) % 90) / 10 - 4.5, 7.5 - ((e.temps * (1.3 + (i % 5) * 0.2) + i * 0.37) % 7.5), ((i * 29) % 50) / 10 - 2);
    c.rotation.set(e.temps * 3 + i, e.temps * 2, i);
  });

  const cible = e.cadre || e.qui;
  const a = e.persos.includes(cible) ? acteurs[cible] : null;
  const cx = a ? a.g.position.x : 0;
  const large = e.persos.length === 3 ? 13.5 : e.persos.length === 2 ? 11.5 : 9.5;
  const u = e.u; /* avancée dans le plan, 0 → 1 */
  let pos, vise;
  if (!a) { pos = [-3 + 6 * u, 3 + u, 12 - 3 * u]; vise = [0, 3.6, -5]; }
  else if (e.persos.length === 3) { pos = [1 - 2 * u, 4.2, large + 1 - u]; vise = [0, 2.2, 0]; }
  else if (e.plan === 'gros') { pos = [cx * 0.6 + 0.6, a.visee + 0.3, 7.6 - 0.5 * u]; vise = [cx, a.visee - 0.25, 0]; }
  else if (e.plan === 'contre') { pos = [cx + (cx > 0 ? -2.6 : 2.6), 0.9, 8.2 - 0.6 * u]; vise = [cx, a.visee - 0.4, 0]; }
  else if (e.plan === 'cote') { pos = [cx - 4.5 + 2 * u, a.visee + 1.4, 7.5]; vise = [cx * 0.7, a.visee - 0.7, 0]; }
  else { pos = [1.2 - 2.4 * u, 4.1, large - 0.8 * u]; vise = [0, 2.2, 0]; }
  if (e.effet === 'secousse' && e.t < 0.5) { pos[0] += Math.sin(e.t * 90) * 0.18; pos[1] += Math.cos(e.t * 70) * 0.14; }
  /* la caméra recule et monte avec le plus grand */
  const k = a && (e.plan === 'gros' || e.plan === 'contre') && e.persos.length < 3 ? taille(e, e.qui) : Math.max(1, ...e.persos.map((n) => taille(e, n)));
  if (a && k !== 1) { pos = pos.map((v) => v * k); vise = vise.map((v) => v * k); }
  camera.fov = 46 - (e.effet === 'zoom' || e.effet === 'boom' ? 12 * Math.max(0, 1 - e.t / 0.5) : 0);
  camera.updateProjectionMatrix();
  camera.position.set(...pos);
  camera.lookAt(...vise);
  rendu.render(s, camera);
  return rendu.domElement.toDataURL('image/jpeg', 0.92);
};
