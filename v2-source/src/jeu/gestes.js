/* Ce que font les mains dans le monde : viser une chose, la cueillir, la lancer, creuser. */
import * as THREE from 'three';
import { G, sauver, emettre } from '../noyau/etat.js';
import { presse, consommer, vibrer } from '../noyau/entrees.js';
import { clamp, lisse } from '../noyau/util.js';
import { hauteur, normale, ile, biome } from '../monde/donnees.js';
import { surfaceEau } from '../monde/mer.js';
import { recette } from '../noyau/modeles.js';
import { solSous, obstacle } from '../noyau/solides.js';
import { son } from '../noyau/son.js';
import { OBJETS, ajouter, nombre } from './inventaire.js';

const d1 = new THREE.Vector3(), d2 = new THREE.Vector3(), v0 = new THREE.Vector3();
/* ------------------------------------------------------------------ viser */
export class Visee {
  constructor(J) { this.J = J; this.fixes = []; this.grille = new Map(); for (const i of J.nature.ramassables) { const k = (i.x >> 3) + ',' + (i.z >> 3); (this.grille.get(k) || this.grille.set(k, []).get(k)).push(i); } this.fruits = new Map(); for (const a of J.nature.arbresFruit) { const k = (a.x >> 3) + ',' + (a.z >> 3); (this.fruits.get(k) || this.fruits.set(k, []).get(k)).push(a); } }
  /** o : { p (vecteur ou fonction), r portée, l largeur, texte, faire, cond, note } */
  ajouter(o) { this.fixes.push(o); return o; }
  chercher(cam) {
    const o = cam.position; cam.getWorldDirection(d1); let mieux = null, note = 9; const pied = this.J.joueur.p;
    const essai = (x, y, z, r, l, c) => { const dx = x - o.x, dy = y - o.y, dz = z - o.z, t = dx * d1.x + dy * d1.y + dz * d1.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz); if (d > r || (t < 0.02 && d > 0.8)) return; const e = Math.sqrt(Math.max(0, d * d - t * t)); if (e > l + 0.10 * d) return; const n = Math.max(0, e - l * 0.5) / (d + 0.4) + d * 0.02; if (n < note) { note = n; mieux = typeof c === 'function' ? c() : c; mieux.d = d; } };
    const a = o.x >> 3, b = o.z >> 3, T = G.t;
    for (let i = a - 1; i <= a + 1; i++) for (let j = b - 1; j <= b + 1; j++) {
      const l = this.grille.get(i + ',' + j); if (l) for (const q of l) if (q.visible) essai(q.x, q.y + 0.05, q.z, 3.4, 0.28, () => ({ texte: 'Ramasser ' + OBJETS[q.objet].un, faire: () => this.ramasser(q) }));
      const f = this.fruits.get(i + ',' + j); if (f) for (const q of f) for (let k = 0; k < q.points.length; k++) { if (T - q.cueilli[k] < 150) continue; const p = q.points[k]; essai(p.x, p.y, p.z, 4, 0.20, () => ({ texte: 'Cueillir ' + OBJETS[q.fruit].un, faire: () => this.cueillir(q, k) })); }
    }
    for (const q of this.J.lances.l) if (q.etat !== 'air' && q.id) essai(q.m.position.x, q.m.position.y, q.m.position.z, 3.6, 0.30, () => ({ texte: 'Ramasser ' + OBJETS[q.id].un, faire: () => this.J.lances.reprendre(q) }));
    for (const q of this.fixes) { if (q.cond && !q.cond()) continue; const p = typeof q.p === 'function' ? q.p() : q.p; if (!p) continue; essai(p.x, p.y, p.z, q.r || 3, q.l || 0.6, q); }
    void pied; return mieux;
  }
  ramasser(i) { i.visible = false; this.J.nature.invalider(); ajouter(i.objet); son.cueillir(); this.J.mains.jouer('saisir', 0.3); }
  cueillir(a, k) { a.cueilli[k] = G.t; ajouter(a.fruit, a.fruit === 'cerise' || a.fruit === 'baie' ? 3 : 1); son.cueillir(); const p = a.points[k]; for (let i = 0; i < 4; i++) this.J.part.ajouter(p.x, p.y, p.z, (Math.random() - 0.5) * 0.8, 0.3, (Math.random() - 0.5) * 0.8, 1.4, 0.035, 0.02, [0.16, 0.30, 0.07], 1, { g: 1.6, frein: 1.4, vent: 0.5 }); this.J.nature.majFruits(this.J.R.cam); }
}
/* ------------------------------------------------------------------ lancer */
const MAX = 48;
export class Lances {
  constructor(J) { this.J = J; this.l = []; this.mat = recette('uni'); }
  jeter() {
    const J = this.J, id = J.mains.id, d = OBJETS[id]; if (!nombre(id)) return; const cam = J.R.cam; ajouter(id, -1); const src = J.mains.o[id].g.children[0], m = new THREE.Mesh(src.geometry, this.mat); m.scale.setScalar(d.e || 1); m.castShadow = true; m.receiveShadow = true; m.layers.enable(1); m.position.set(0.16, -0.10, -0.55).applyMatrix4(cam.matrixWorld); m.quaternion.copy(cam.quaternion); J.R.scene.add(m);
    cam.getWorldDirection(d1); const v = new THREE.Vector3().copy(d1).multiplyScalar(15); v.y += 1.6; v.x += J.joueur.v.x; v.z += J.joueur.v.z; const w = new THREE.Vector3((Math.random() - 0.5) * 6, (Math.random() - 0.5) * 6, (Math.random() - 0.5) * 6).addScaledVector(d2.set(1, 0, 0).applyQuaternion(cam.quaternion), -7);
    this.poser({ id, m, v, w, r: d.r, flotte: d.flotte, poisson: d.poisson, etat: 'air', t: 0 }); son.lancer(); vibrer(0.25, 80); emettre('lance', id);
  }
  poser(o) { this.l.push(o); if (this.l.length > MAX) { const x = this.l.shift(); this.J.R.scene.remove(x.m); } return o; }
  reprendre(q) { ajouter(q.id); son.cueillir(); this.J.R.scene.remove(q.m); this.l.splice(this.l.indexOf(q), 1); }
  maj(dt) {
    const J = this.J; for (let i = this.l.length - 1; i >= 0; i--) {
      const q = this.l[i], p = q.m.position, v = q.v; q.t += dt; if (q.etat === 'repos') continue; const eau = surfaceEau(p.x, p.z);
      if (q.etat === 'eau') { // flotte et dérive, ou coule doucement
        const n = eau ?? p.y; if (q.poisson) { q.fuite = (q.fuite || 0) + dt; const c = q.cap ??= Math.random() * 6.28; p.x += Math.sin(c) * 2.4 * dt; p.z += Math.cos(c) * 2.4 * dt; p.y = n - 0.25 - q.fuite * 0.5; q.m.rotation.set(0.2, c + 0.4 * Math.sin(q.t * 14), 0, 'YXZ'); if (q.fuite > 3 || hauteur(p.x, p.z) > p.y) { J.R.scene.remove(q.m); this.l.splice(i, 1); } continue; }
        const h = hauteur(p.x, p.z); if (q.flotte) { const V = G.vent; v.x += (V.x * (0.15 + 0.7 * V.force) - v.x) * dt * 0.7; v.z += (V.z * (0.15 + 0.7 * V.force) - v.z) * dt * 0.7; p.x += v.x * dt; p.z += v.z * dt; p.y += (n - q.r * 0.2 - p.y) * Math.min(1, dt * 6); q.m.rotation.z += v.x * dt * 2; q.m.rotation.x += v.z * dt * 2; if (eau === null || h > n - q.r * 0.6) { v.multiplyScalar(0.9); if (eau === null || h > n) { p.y = Math.max(h + q.r * 0.7, p.y - dt); if (v.lengthSq() < 0.02) q.etat = 'repos'; } } }
        else { v.multiplyScalar(1 - Math.min(1, dt * 3)); v.y = -0.9; p.addScaledVector(v, dt); q.m.rotation.x += dt; if (p.y <= h + q.r) { p.y = h + q.r; q.etat = 'repos'; } } continue;
      }
      v.y -= 11 * dt; const l = v.length() * dt; if (l > 0) { v0.copy(v).normalize(); const o = obstacle(p, v0, l + q.r); if (o) { const n = d2.copy(o.face.normal); if (n.dot(v0) > 0) n.negate(); const vn = v.dot(n); v.addScaledVector(n, -1.42 * vn); v.multiplyScalar(0.72); p.copy(o.point).addScaledVector(n, q.r + 0.005); this.bruit(q, Math.abs(vn)); } else p.addScaledVector(v, dt); }
      J.nature.autour(p.x, p.z, t => { if (p.y > t.haut) return; const dx = p.x - t.x, dz = p.z - t.z, d = Math.hypot(dx, dz), m = t.r + q.r; if (d < m && d > 1e-3) { const nx = dx / d, nz = dz / d, vn = v.x * nx + v.z * nz; p.x += nx * (m - d); p.z += nz * (m - d); if (vn < 0) { v.x -= 1.4 * vn * nx; v.z -= 1.4 * vn * nz; this.bruit(q, -vn); } } });
      q.m.rotateOnWorldAxis(d2.copy(q.w).normalize(), q.w.length() * dt); if (eau !== null && p.y < eau) { q.etat = 'eau'; const f = clamp(v.length() / 14, 0.15, 1); J.part.eclabousser(p.x, eau, p.z, 0.25 + 0.3 * f); son.plouf(0.35 * f + 0.1, p.distanceTo(J.R.cam.position)); v.multiplyScalar(0.25); continue; }
      const h = Math.max(solSous(p.x, p.y, p.z), J.joueur.roche(p.x, p.z) < p.y + 0.4 ? J.joueur.roche(p.x, p.z) : -99); if (p.y < h + q.r) { p.y = h + q.r; const n = normale(p.x, p.z, d2); if (h > hauteur(p.x, p.z) + 0.05) n.set(0, 1, 0); const vn = v.dot(n); if (vn < 0) { v.addScaledVector(n, -(1 + (biome(p.x, p.z, 0) > 0.5 ? 0.22 : 0.42)) * vn); if (vn < -1.2) this.bruit(q, -vn); } v.multiplyScalar(Math.exp(-3.2 * dt) * (vn < -0.8 ? 0.86 : 1)); q.w.set(v.z / q.r, 0, -v.x / q.r).multiplyScalar(0.7); if (v.lengthSq() < 0.09 && q.t > 0.4) { q.etat = 'repos'; if (q.id === 'etoile' || q.id === 'coquille' || q.poisson) q.m.rotation.set(q.poisson ? 0 : 0, q.m.rotation.y, q.poisson ? Math.PI / 2 : 0); } }
    }
  }
  bruit(q, f) { const d = q.m.position.distanceTo(this.J.R.cam.position); (q.id === 'galet' || q.id === 'coquillage' ? son.caillou : son.choc)(clamp(f / 9, 0.1, 1) / (q.id === 'galet' ? 1 + d * 0.12 : 1), d); emettre('choc', q); }
}
/* ------------------------------------------------------------------ creuser */
export class Pelle {
  constructor(J) {
    this.J = J; const g = new THREE.SphereGeometry(0.5, 18, 9, 0, 6.2832, 0, 1.5), P = g.attributes.position, C = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), y = P.getY(i), b = 0.06 * Math.sin(x * 17 + z * 9) + 0.05 * Math.sin(z * 23 - x * 5), r = Math.hypot(x, z) * 2, cr = lisse(0.55, 0, r); P.setXYZ(i, x * (1 + b), Math.max(-0.05, y * 0.46 * (1 + b * 2) - cr * 0.22), z * (1 + b)); const k = 0.75 + b * 2 - cr * 0.35; C[i * 3] = 0.235 * k; C[i * 3 + 1] = 0.150 * k; C[i * 3 + 2] = 0.085 * k; } g.computeVertexNormals(); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); this.geo = g; const s = g.clone(), D = s.attributes.color; for (let i = 0; i < D.count; i++) D.setXYZ(i, D.getX(i) * 2.7, D.getY(i) * 3.2, D.getZ(i) * 3.6); this.geoSable = s; this.mat = recette('pierre'); this.tas = [];
    // une petite pierre gravée d'une fougère veille sur chaque cachette
    this.pierres = ile.info.cachettes.map((c, i) => { const a = i * 2.4 + 0.6, x = c.x + Math.cos(a) * 0.95, z = c.z + Math.sin(a) * 0.95, m = J.cap.m.copie('menhir_' + i % 3); m.position.set(x, hauteur(x, z) - 0.06, z); m.rotation.set(0.06 * Math.sin(i), Math.atan2(c.x - x, c.z - z), 0.10 * Math.cos(i * 3)); m.scale.setScalar(0.24); J.R.scene.add(m); J.nature.obstacle(x, z, 0.12, m.position.y + 0.6); return m; });
    for (const i of G.sauvegarde.vers) this.monticule(ile.info.cachettes[i].x, ile.info.cachettes[i].z, 1.5, true);
  }
  monticule(x, z, e = 1, garde = false) { const y = hauteur(x, z), sable = biome(x, z, 0) > 0.45, m = new THREE.Mesh(sable ? this.geoSable : this.geo, this.mat); m.position.set(x, y - 0.01, z); m.quaternion.setFromUnitVectors(d1.set(0, 1, 0), normale(x, z, d2)); m.rotateY(Math.random() * 6); m.scale.set(e, e * 0.8, e); m.receiveShadow = true; m.castShadow = true; m.layers.enable(1); this.J.R.scene.add(m); if (!garde) { this.tas.push(m); if (this.tas.length > 26) this.J.R.scene.remove(this.tas.shift()); } return m; }
  creuser() {
    const J = this.J; if (J.mains.occupe || J.joueur.nage) return; J.mains.jouer('creuser', 0.95, { 0.18: () => son.pelleAir(), 0.44: () => this.coup() });
  }
  coup() {
    const J = this.J, cam = J.R.cam; cam.getWorldDirection(d1); const pied = J.joueur.p, site = clamp(-d1.y, 0.25, 1), h = cam.position.y - pied.y, dist = clamp(h / site * Math.sqrt(1 - Math.min(site, 0.98) ** 2), 0.75, 2.1), l = Math.hypot(d1.x, d1.z) || 1, x = pied.x + d1.x / l * dist, z = pied.z + d1.z / l * dist; const res = {}; const y = solSous(x, pied.y + 0.4, z, res), roc = J.joueur.roche(x, z);
    if (Math.abs(y - pied.y) > 1.5) return; vibrer(0.6, 90); J.joueur.choc = 0.22; if (res.surface) { son.choc(1.3); J.part.poussiere(x, y, z, undefined, 3, 0.6); return; } if (roc > y + 0.03) { son.caillou(1.4); J.part.poussiere(x, roc, z, [0.5, 0.5, 0.5], 4, 0.6); return; }
    const eau = surfaceEau(x, z); if (eau !== null && eau > y + 0.05) { son.plouf(0.35); J.part.eclabousser(x, eau, z, 0.4); return; }
    son.pelleTerre(); const sable = biome(x, z, 0) > 0.45; J.part.terre(x, y, z, sable ? [0.66, 0.50, 0.30] : [0.24, 0.155, 0.09]); let k = -1; ile.info.cachettes.forEach((c, i) => { if (!G.sauvegarde.vers.includes(i) && Math.hypot(c.x - x, c.z - z) < 1.7) k = i; }); this.monticule(x, z, k >= 0 ? 1.5 : 0.75 + Math.random() * 0.25, k >= 0);
    if (k >= 0) { G.sauvegarde.vers.push(k); sauver(); setTimeout(() => { son.decouverte(); J.lireVers(k); }, 420); emettre('vers', k); }
    consommer('clic'); void presse;
  }
}
