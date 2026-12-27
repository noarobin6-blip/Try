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
function boite(w, h, d) {
  const r = Math.min(0.11, Math.min(w, h, d) * 0.28);
  if (Math.max(w, h, d) > 3 || r < 0.03) return new THREE.BoxGeometry(w, h, d);
  const g = new THREE.BoxGeometry(w, h, d, 3, 3, 3), p = g.attributes.position, n = g.attributes.normal;
  const v = new THREE.Vector3(), coeur = new THREE.Vector3(), demi = [w / 2, h / 2, d / 2];
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    ['x', 'y', 'z'].forEach((a, k) => {
      const bord = Math.abs(v[a]) > demi[k] - 1e-4;
      coeur[a] = Math.sign(v[a]) * (demi[k] - r);
      v[a] = Math.sign(v[a]) * (bord ? demi[k] : demi[k] - r);
    });
    v.sub(coeur).normalize();
    n.setXYZ(i, v.x, v.y, v.z);
    v.multiplyScalar(r).add(coeur);
    p.setXYZ(i, v.x, v.y, v.z);
  }
  return g;
}
function bloc(parent, w, h, d, c, x = 0, y = 0, z = 0, rz = 0) {
  const m = new THREE.Mesh(boite(w, h, d), mat(c));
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

/* ---------- textures dessinées par le code ---------- */
function alea(n) { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); }
const textures = new Map();
function texture(type, base, rx, ry) {
  const cle = [type, base, rx, ry].join();
  if (textures.has(cle)) return textures.get(cle);
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  const tache = (x, y, w, h, i) => {
    const v = alea(i);
    g.fillStyle = v > 0.5 ? `rgba(255,255,255,${(v - 0.5) * 0.28})` : `rgba(0,0,0,${(0.5 - v) * 0.28})`;
    g.fillRect(x, y, w, h);
  };
  if (type === 'herbe') for (let i = 0; i < 1400; i++) tache(alea(i + 1) * 256, alea(i + 2) * 256, 4, 10, i);
  if (type === 'bois') for (let j = 0; j < 8; j++) { tache(0, j * 32, 256, 30, j + 3); g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(0, j * 32, 256, 3); g.fillRect(alea(j) * 256, j * 32, 3, 32); }
  if (type === 'pierre' || type === 'brique') {
    const h = type === 'pierre' ? 43 : 32, w = type === 'pierre' ? 64 : 64;
    for (let j = 0; j * h < 256; j++) for (let i = -1; i < 5; i++) {
      const x = i * w + (j % 2) * w / 2;
      tache(x + 3, j * h + 3, w - 6, h - 6, i * 13 + j * 7 + 40);
      g.strokeStyle = 'rgba(0,0,0,.3)'; g.lineWidth = 4; g.strokeRect(x, j * h, w, h);
    }
  }
  if (type === 'pave') for (let j = 0; j < 8; j++) for (let i = -1; i < 8; i++) {
    const x = i * 32 + (j % 2) * 16;
    tache(x + 2, j * 32 + 2, 28, 28, i * 31 + j * 11 + 5);
    g.strokeStyle = 'rgba(0,0,0,.28)'; g.lineWidth = 3; g.strokeRect(x, j * 32, 32, 32);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.encoding = THREE.sRGBEncoding;
  t.anisotropy = 4;
  textures.set(cle, t);
  return t;
}
function habille(mesh, type, base, rx, ry) {
  mesh.material = new THREE.MeshLambertMaterial({ map: texture(type, base, rx, ry) });
  return mesh;
}
window.ciel = function (haut, bas) {
  const c = document.createElement('canvas');
  c.width = 4; c.height = 256;
  const g = c.getContext('2d'), d = g.createLinearGradient(0, 0, 0, 256);
  d.addColorStop(0, haut); d.addColorStop(0.75, bas);
  g.fillStyle = d; g.fillRect(0, 0, 4, 256);
  const t = new THREE.CanvasTexture(c);
  t.encoding = THREE.sRGBEncoding;
  return t;
};
function nuage(s, x, y, z) {
  const n = new THREE.Group();
  [[0, 0, 3, 1], [1.3, 0.5, 1.8, 1], [-1.2, 0.3, 1.5, 0.8]].forEach(([dx, dy, w, h]) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 1), new THREE.MeshBasicMaterial({ color: '#ffffff' }));
    m.position.set(dx, dy, 0);
    n.add(m);
  });
  n.position.set(x, y, z);
  s.add(n);
  return n;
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
  habille(bloc(s, w, h, 2, mur, x, h / 2, z), 'brique', mur, w / 2.5, h / 2.5);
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
  if (nom === 'rue') habille(bloc(s, 80, 0.2, 80, '#8b8794', 0, -0.1, 0), 'pave', '#8b8794', 28, 28);
  else habille(bloc(s, 80, 0.2, 80, '#4f9e4a', 0, -0.1, 0), 'herbe', nom === 'place_nuit' ? '#2f5a55' : '#5cb54f', 22, 22);
  if (nom !== 'rue') habille(bloc(s, 11, 0.06, 20, '#e8d3ae', 0, 0.02, 0), 'pave', nom === 'place_nuit' ? '#7a719c' : '#e3cb9f', 5, 9);
  for (let i = -5; i <= 5; i++) {  /* muret de pierre au fond */
    if (nom !== 'rue' && Math.abs(i) < 3) continue;
    habille(bloc(s, 2, 1.3, 0.8, '#9a95a0', i * 2, 0.65, -5), 'pierre', '#9a95a0', 1, 1);
  }
  [-4.4, -3.6, 3.6, 4.4].forEach((x, i) => {
    bloc(s, 0.1, 0.35, 0.1, '#2f8f3f', x, 0.18, -1 + (i % 2));
    bloc(s, 0.28, 0.18, 0.28, ['#ff2f86', '#ffe45c'][i % 2], x, 0.42, -1 + (i % 2));
  });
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
    habille(bloc(s, 7, 4.6, 2.4, '#f3d9a6', 0, 2.8, -7.6), 'pierre', '#f3d9a6', 3, 2);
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
  habille(bloc(s, 40, 0.2, 40, '#a5653a', 0, -0.1), 'bois', '#b06f42', 9, 9);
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
  const degrade = { place: ['#2f86e6', '#cdeeff'], place_nuit: ['#080524', '#4a3a86'], bureau: ['#ff9cc4', '#ff9cc4'], rue: ['#ff9d5c', '#ffe6a8'] }[nom];
  s.background = window.ciel(...degrade);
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
  const nuages = nom === 'bureau' ? [] : [nuage(s, -8, 13, -20), nuage(s, 6, 16, -22), nuage(s, 14, 11, -24)];
  if (nuit) nuages.forEach((n) => { n.visible = false; });
  const ballon = new THREE.Group();
  bloc(ballon, 0.6, 0.6, 0.6, '#ffffff');
  [0.31, -0.31].forEach((z) => bloc(ballon, 0.24, 0.24, 0.02, '#1c1420', 0, 0, z));
  s.add(ballon);
  const panneau = new THREE.Group();
  [-0.9, 0.9].forEach((x) => bloc(panneau, 0.18, 1.8, 0.18, '#6b3b22', x, 0.9, 0));
  bloc(panneau, 2.7, 1.7, 0.16, '#8a5230', 0, 2.3, 0);
  pancarte(panneau, 'INTERDIT', 2.4, 0.6, 0, 2.75, 0.1, '#fff6e0', '#d0102f');
  pancarte(panneau, 'DE MARCHER', 2.4, 0.42, 0, 2.2, 0.1, '#fff6e0', '#1c1420');
  pancarte(panneau, 'DERRIÈRE ELLE', 2.4, 0.42, 0, 1.75, 0.1, '#fff6e0', '#1c1420');
  panneau.position.set(0, 0, 3);
  s.add(panneau);
  const horloge = new THREE.Group();
  bloc(horloge, 2.6, 2.6, 0.3, '#e0b266');
  bloc(horloge, 2.2, 2.2, 0.32, '#fffaf0');
  [[0, 0.85], [0.85, 0], [0, -0.85], [-0.85, 0]].forEach(([x, y]) => bloc(horloge, 0.16, 0.16, 0.36, '#1c1420', x, y, 0));
  const aiguilles = [[0.6, 0.16], [0.95, 0.09]].map(([long, large]) => {
    const pivot = new THREE.Group();
    bloc(pivot, large, long, 0.1, '#1c1420', 0, long / 2, 0);
    pivot.position.z = 0.24;
    horloge.add(pivot);
    return pivot;
  });
  horloge.position.set(0, 3, 3);
  s.add(horloge);
  const v = { s, acteurs, foule, confettis, nuages, ballon, panneau, horloge, aiguilles };
  scenes.set(nom, v);
  return v;
}

/* compteur flottant au-dessus des têtes : aura = {nom: [avant, après]} */
const etiquettes = new Map();
function etiquette(valeur) {
  if (!etiquettes.has(valeur)) {
    const c = document.createElement('canvas');
    c.width = 512; c.height = 160;
    const g = c.getContext('2d');
    g.font = 'bold 84px "DejaVu Sans"'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = 18; g.strokeStyle = '#140a1e'; g.lineJoin = 'round';
    const texte = `${valeur.toLocaleString('fr-FR')} aura`;
    let corps = 84;
    while (g.measureText(texte).width > 480) g.font = `bold ${corps -= 4}px "DejaVu Sans"`;
    g.strokeText(texte, 256, 80);
    g.fillStyle = valeur <= 0 ? '#ff3b4f' : valeur > 5000 ? '#ffd83d' : '#66f08a';
    g.fillText(texte, 256, 80);
    const t = new THREE.CanvasTexture(c);
    t.encoding = THREE.sRGBEncoding;
    etiquettes.set(valeur, new THREE.SpriteMaterial({ map: t, depthTest: false }));
  }
  return etiquettes.get(valeur);
}

/* ---------- mise en scène ---------- */
/* Un personnage peut grandir pendant une scène : tailles = {nom: [avant, après]}. */
function taille(e, nom) {
  const [de, a] = (e.tailles && e.tailles[nom]) || [1, 1];
  const p = Math.min(e.t / 0.6, 1);
  return de + (a - de) * p * p * (3 - 2 * p);
}
window.rendre = (e) => {
  const { s, acteurs, foule, confettis, nuages, ballon, panneau, horloge, aiguilles } = monde(e.decor);
  panneau.visible = e.insert === 'panneau';
  horloge.visible = e.insert === 'horloge';
  const tic = e.fige ? 0 : Math.floor(e.t * 4);
  aiguilles[0].rotation.z = -Math.PI;
  aiguilles[1].rotation.z = -tic * 0.21 + 0.63;
  nuages.forEach((n, i) => { n.position.x = [-8, 6, 14][i] + (e.temps * 0.35) % 12; });
  const avance = Math.min(e.t / Math.max(e.duree * 0.85, 0.1), 1);
  ballon.visible = e.objet === 'ballon';
  ballon.position.set(-0.3 + 1.2 * avance, 0.32 + Math.abs(Math.sin(avance * 9)) * 0.9 * (1 - avance), 2.4 - 1.6 * avance);
  ballon.rotation.set(avance * 9, 0, -avance * 9);
  const places = [[], [0], [-1.25, 1.25], [-2.1, 0, 2.1]][e.persos.length];
  for (const [nom, a] of Object.entries(acteurs)) {
    const rang = e.persos.indexOf(nom);
    a.g.visible = rang >= 0;
    if (rang < 0) { if (a.compteur) a.compteur.visible = false; continue; }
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
    /* marche : arrive depuis un décalage [dx, dz] */
    const depart = e.marche[nom];
    let pas = 0;
    if (depart) {
      const reste = e.fige ? 0 : 1 - avance;
      a.g.position.x += depart[0] * reste;
      a.g.position.z += depart[1] * reste;
      if (reste > 0.02) {
        pas = Math.sin(e.t * 9 + rang);
        a.g.position.y += Math.abs(pas) * 0.12;
        if (!dos) a.g.rotation.y = Math.atan2(-depart[0], -depart[1]) * reste;
      }
    }
    a.jambes.forEach((j, i) => { j.rotation.x = pas * (i ? -0.7 : 0.7); });
    a.bras.forEach((b, i) => { b.rotation.x = pas * (i ? 0.7 : -0.7); });
    const geste = e.action[nom];
    if (geste === 'sursaut') {
      a.g.position.y += Math.sin(Math.min(e.t / 0.45, 1) * Math.PI) * 0.9;
      a.bras.forEach((b, i) => { b.rotation.z = (i ? 1 : -1) * 2.5; });
    }
    if (geste === 'pointe') { a.bras[1].rotation.set(-1.5 + Math.sin(e.t * 6) * 0.1, 0, 0.15); }
    if (geste === 'tourne_cle') a.bras.forEach((b, i) => { b.rotation.set(-1.45 + Math.sin(e.t * 12 + i * Math.PI) * 0.45, 0, Math.cos(e.t * 12 + i * Math.PI) * 0.4); });
    if (geste === 'penche') a.corps.rotation.x = 0.35 * Math.sin(Math.min(e.t / 0.8, 1) * Math.PI / 2);
    else a.corps.rotation.x = 0;
    if (geste === 'hoche') a.tete.rotation.x = Math.sin(e.t * 7) * 0.3;
    const aura = e.aura[nom];
    if (!a.compteur) { a.compteur = new THREE.Sprite(etiquette(0)); a.compteur.scale.set(2.3, 0.72, 1); s.add(a.compteur); }
    a.compteur.visible = !!aura;
    if (aura) {
      const p = Math.min(Math.max((e.t - 0.25) / 0.8, 0), 1);
      const brut = aura[0] + (aura[1] - aura[0]) * p;
      a.compteur.material = etiquette(p > 0 && p < 1 ? Math.round(brut / 100) * 100 : Math.round(brut));
      a.compteur.position.set(a.g.position.x, a.haut + 0.55, a.g.position.z);
    }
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
  if (e.insert === 'panneau') { pos = [0.9 - 0.9 * u, 2.3, 9 - 1.2 * u]; vise = [0, 2.1, 3]; }
  if (e.insert === 'horloge') { pos = [-0.7 + 0.7 * u, 2.9, 10.5 - 1.5 * u]; vise = [0, 3, 3]; }
  if (e.insert === 'cle' && a) { pos = [a.g.position.x + 1.1 - 0.5 * u, 2.3, 5.2 - 0.9 * u]; vise = [a.g.position.x + 0.1, 1.75, 0.4]; }
  camera.fov = 46 - (e.effet === 'zoom' || e.effet === 'boom' ? 12 * Math.max(0, 1 - e.t / 0.5) : 0);
  camera.updateProjectionMatrix();
  camera.position.set(...pos);
  camera.lookAt(...vise);
  rendu.render(s, camera);
  return rendu.domElement.toDataURL('image/jpeg', 0.92);
};
