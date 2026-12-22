/* La petite barque : une voile, un gouvernail, deux rames, et la mer qui la porte. */
import * as THREE from 'three';
import { G, emettre } from '../noyau/etat.js';
import { E, presse, tenu, vibrer } from '../noyau/entrees.js';
import { clamp, lerp, lisse, amorti, amortiAngle, ecartAngle } from '../noyau/util.js';
import { recette } from '../noyau/modeles.js';
import { hauteur, cote, pente } from '../monde/donnees.js';
import { niveauMer } from '../monde/mer.js';
import { solSous } from '../noyau/solides.js';
import { son } from '../noyau/son.js';

const DL = 1.95, DB = 0.72, HAUT = new THREE.Vector3(0, 1, 0);
/** rendement de la voile selon l'angle entre le cap et le sens du vent (0 : vent arrière, π : vent debout) */
export const allure = a => { a = Math.abs(a); return lerp(0.14, 1, lisse(Math.PI * 0.93, Math.PI * 0.62, a)) * lerp(0.80, 1, lisse(0.1, 1.1, a)); };
const nomAllure = a => { a = Math.abs(a); return a > 2.7 ? 'Vent debout' : a > 2.05 ? 'Au près' : a > 1.15 ? 'Vent de travers' : a > 0.45 ? 'Grand largue' : 'Vent arrière'; };
/** modèle complet, réutilisé par le bateau du passeur */
export function monterBarque(m, pompe = true) {
  const g = new THREE.Group(); g.rotation.order = 'YXZ'; const coque = m.copie('barque'), greement = new THREE.Group(), etoffe = new THREE.Group(); greement.position.set(0, 0.85, 0.80); const u = { uCreux: { value: 0.3 }, uFaseye: { value: 0 } }; const mat = recette('voile', { uniformes: u, parsV: 'uniform float uCreux, uFaseye;', debutV: 'transformed.x += uv.x * uCreux + uv.x * uFaseye * .22 * sin(uT * 13. + position.y * 4. + position.z * 3.);', cle: 'voilebarque' });
  const v = m.copie('voile'), t = m.copie('toile'); t.traverse(o => { if (o.isMesh) o.material = mat; }); etoffe.add(v, t); greement.add(etoffe); const saf = m.copie('safran'); saf.position.set(0, 0.42, -2.36); g.add(coque, greement, saf); if (pompe) { const p = m.copie('pompe'); p.position.set(0.30, -0.09, 0.42); g.add(p); } g.traverse(o => { if (o.isMesh) { o.frustumCulled = false; } }); return { g, greement, etoffe, saf, u };
}
export class Barque {
  constructor(J) {
    this.J = J; Object.assign(this, monterBarque(J.cap.m)); J.R.scene.add(this.g); this.q = J.village.quai; const a = this.q.rep.amarre; this.mouillage = { x: a.x, z: a.z, cap: this.q.cap + Math.PI / 2 };
    this.trouver(); this.v = 0; this.lat = 0; this.hisse = 0; this.voulu = 0; this.bome = 0.2; this.gite = 0; this.tang = 0; this.y = 0; this.barre = 0; this.rame = 0; this.amarree = true; this.regard = { cap: Math.PI, site: -0.05 }; this.creak = 3;
  }
  trouver() { const m = this.mouillage; this.x = m.x; this.z = m.z; this.cap = m.cap; }
  rentrer() { this.trouver(); this.v = this.lat = this.hisse = this.voulu = 0; this.amarree = true; }
  monde(x, y, z, out = new THREE.Vector3()) { return out.set(x, y, z).applyMatrix4(this.g.matrixWorld); }
  /** vent relatif : angle entre le cap et le sens du vent, signe du côté sous le vent */
  relatif() { return ecartAngle(Math.atan2(G.vent.x, G.vent.z), this.cap); }
  bloque(x, z) { if (hauteur(x, z) > -0.42) return true; if (this.J.joueur.roche(x, z) > -0.35) return true; const c = Math.cos(this.q.cap), s = Math.sin(this.q.cap), dx = x - this.q.x, dz = z - this.q.z, lx = dx * c - dz * s, lz = dx * s + dz * c; return Math.abs(lx) < (lz > this.q.L - 0.6 ? 2.95 : 1.65) && lz > -1 && lz < this.q.L + 1.75; }
  maj(dt, pilote) {
    const V = G.vent, a = this.relatif(), sx = Math.sin(this.cap), sz = Math.cos(this.cap);
    if (pilote) {
      const vh = tenu('haut') || E.y > 0.4, vb = tenu('bas') || E.y < -0.4; const av = this.voulu; if (vh) this.voulu = Math.min(1, this.voulu + dt * 0.75); if (vb) this.voulu = Math.max(0, this.voulu - dt * 0.75); if (av < 0.05 && this.voulu >= 0.05) son.voile(true); if (av > 0.05 && this.voulu <= 0.05) son.voile(false); if (this.voulu > 0.05) this.amarree = false;
      this.barre = amorti(this.barre, clamp(E.x, -1, 1), 4, dt); if (presse('sauter') && this.rame <= 0) { this.rame = 0.95; this.amarree = false; son.rame(); vibrer(0.2, 90); }
    } else this.barre = amorti(this.barre, 0, 3, dt);
    this.hisse = amorti(this.hisse, this.voulu, 2.6, dt); const gain = allure(a) * this.hisse; this.gain = allure(a); const vmax = 8.2 * (0.42 + 0.58 * V.force);
    this.rame -= dt; const pousse = this.rame > 0.15 && this.rame < 0.65 ? 3.2 * (1 - clamp(this.v / 3.4, 0, 1)) : 0; this.v += (gain * vmax * 0.42 + pousse - this.v * (0.42 + 0.02 * Math.abs(this.v))) * dt; if (this.amarree) { this.v *= Math.exp(-3 * dt); }
    this.cap -= this.barre * dt * (0.26 + 0.66 * clamp(Math.abs(this.v) / 5, 0, 1)) * (this.amarree ? 0.0 : 1); if (this.amarree) this.cap = amortiAngle(this.cap, this.mouillage.cap + 0.05 * Math.sin(G.t * 0.4), 1.2, dt);
    this.lat = amorti(this.lat, this.hisse * V.force * 0.35 * Math.sin(a) + this.barre * this.v * 0.06, 1.5, dt); let dx = (sx * this.v + sz * this.lat) * dt, dz = (sz * this.v - sx * this.lat) * dt; if (!pilote && !this.amarree) { dx += V.x * 0.03 * dt; dz += V.z * 0.03 * dt; } if (this.amarree) { dx += (this.mouillage.x - this.x) * dt * 0.7; dz += (this.mouillage.z - this.z) * dt * 0.7; }
    const R = Math.hypot(this.x, this.z); if (R > 590) { const k = clamp((R - 590) / 60, 0, 1); dx -= this.x / R * k * 9 * dt; dz -= this.z / R * k * 9 * dt; if (pilote) this.cap = amortiAngle(this.cap, Math.atan2(-this.x, -this.z), k * 0.9, dt); }
    // coque contre fonds, rochers et ponton
    if (!this.amarree) { let nx = this.x + dx, nz = this.z + dz; const pts = [[0, DL * 1.1], [DB, DL * 0.4], [-DB, DL * 0.4], [DB, -DL * 0.7], [-DB, -DL * 0.7]]; let rx = 0, rz = 0; for (const [px, pz] of pts) { const wx = sz * px + sx * pz, wz = -sx * px + sz * pz; if (this.bloque(nx + wx, nz + wz)) { rx -= wx; rz -= wz; } } if (rx || rz) { const l = Math.hypot(rx, rz) || 1; rx /= l; rz /= l; if (Math.abs(this.v) > 1.4) { son.bois(); vibrer(0.7, 160); } const av = sx * rx + sz * rz; this.v = av > 0 ? Math.max(this.v, 0.25) : Math.min(-0.25, -this.v * 0.18); nx = this.x + rx * 1.1 * dt; nz = this.z + rz * 1.1 * dt; if (cote(nx, nz) > cote(this.x, this.z) + 0.3 && hauteur(nx, nz) > -0.4) { nx = this.x; nz = this.z; } } this.x = nx; this.z = nz; } else { this.x += dx; this.z += dz; }
    // flottaison : quatre points de coque sur la houle
    const n = (px, pz) => niveauMer(this.x + sz * px + sx * pz, this.z - sx * px + sz * pz), av = n(0, DL), ar = n(0, -DL), g = n(DB, 0), d = n(-DB, 0), y = (av + ar + g + d) / 4; this.y = amorti(this.y, y, 5, dt); const gi = this.hisse * V.force * 0.30 * Math.sin(a) * (0.5 + 0.5 * this.gain); this.tang = amorti(this.tang, clamp(Math.atan2(ar - av, 2 * DL) - 0.012 * this.v, -0.35, 0.35), 4, dt); this.gite = amorti(this.gite, clamp(Math.atan2(g - d, 2 * DB) * 0.55, -0.3, 0.3) - gi - this.barre * this.v * 0.012, 3.4, dt);
    this.g.position.set(this.x, this.y - 0.02, this.z); this.g.rotation.set(this.tang, this.cap, this.gite, 'YXZ'); this.g.updateMatrixWorld();
    // gréement : la bôme part sous le vent, plus ouverte au portant
    const cot = Math.sin(a) >= 0 ? 1 : -1, ouv = lerp(0.16, 1.25, (1 + Math.cos(a)) / 2); this.bome = amorti(this.bome, -cot * ouv * (0.25 + 0.75 * this.hisse), 2.2, dt); this.greement.rotation.y = this.bome + 0.02 * Math.sin(G.t * 1.3); this.etoffe.scale.y = lerp(0.13, 1, lisse(0, 1, this.hisse)); this.u.uCreux.value = amorti(this.u.uCreux.value, cot * (0.12 + 0.62 * this.gain * V.force) * this.hisse, 2.5, dt); this.u.uFaseye.value = this.hisse * (1 - lisse(0.18, 0.45, this.gain)); this.saf.rotation.y = this.barre * 0.55; this.cotV = cot;
    this.J.mer.trou(this.x, this.z, this.cap, 0.80, 2.35);
    if (this.v > 1.6 && this.J.R.cam.position.distanceTo(this.g.position) < 90) { this.sil = (this.sil || 0) + dt * this.v; if (this.sil > 0.5) { this.sil = 0; for (const s of [-1, 1]) { const x = this.x + sz * s * 0.45 + sx * 2.1, z = this.z - sx * s * 0.45 + sz * 2.1, q = niveauMer(x, z); this.J.part.ajouter(x, q + 0.08, z, sz * s * this.v * 0.28 + sx * this.v * 0.4, 0.5 + 0.18 * this.v, -sx * s * this.v * 0.28 + sz * this.v * 0.4, 0.8, 0.07, 0.24, [1, 1, 1], 0.5, { g: 4.5, f: 0 }); } } }
    if (pilote && (this.creak -= dt) < 0) { this.creak = 3 + Math.random() * 5; son.tonal({ f: 230 + Math.random() * 90, f1: 180, d: 0.35, a: 0.1, v: 0.012, type: 'sawtooth' }); }
  }
  /* ---------------------------------------------------------------- à bord */
  embarquer() { const J = this.J; G.mode = 'barque'; this.regard.cap = Math.PI + 0; this.regard.site = -0.06; J.joueur.v.set(0, 0, 0); son.bois(); this.entree = 0; this.depart = J.R.cam.position.clone(); emettre('embarque'); if (J.mains.id !== 'canne') J.mains.prendre('mains'); }
  /** où poser le pied : ponton, sinon plage à portée de saut */
  rive() { const Q = this.q, b = Q.rep.bout, p = new THREE.Vector3(); if (Math.hypot(this.x - this.mouillage.x, this.z - this.mouillage.z) < 6) return p.set(b.x - (b.x - Q.x) * 0.5, Q.Y, Q.z + Q.L * Math.cos(Q.cap) - 1.0); let mieux = null, dm = 7.5; for (let k = 0; k < 20; k++) { const a = k / 20 * 6.283; for (const r of [2.6, 4, 5.6, 7.2]) { const x = this.x + Math.cos(a) * r, z = this.z + Math.sin(a) * r, h = hauteur(x, z); if (h > -0.35 && pente(x, z) < 0.9 && r < dm) { dm = r; mieux = [x, h, z]; } } } return mieux ? p.set(mieux[0], Math.max(mieux[1], solSous(mieux[0], mieux[1] + 1, mieux[2])), mieux[2]) : null; }
  debarquer(p) { const J = this.J, c = J.R.cam; G.mode = 'marche'; if (Math.hypot(this.x - this.mouillage.x, this.z - this.mouillage.z) < 6) { this.amarree = true; } this.voulu = 0; this.v *= 0.2; const e = new THREE.Euler().setFromQuaternion(c.quaternion, 'YXZ'); J.joueur.placer(p.x, p.z, e.y, p.y + 0.02); J.joueur.site = e.x; son.bois(); J.ui.etatVoile(null); }
  profondeur() { return this.y - hauteur(this.x, this.z); }
  camera(cam, dt) {
    this.regard.cap += E.rx; this.regard.site = clamp(this.regard.site + E.ry, -1.1, 1.2); this.entree = Math.min(1, this.entree + dt / 0.7); const J = this.J.joueur; J.dx = amorti(J.dx, E.rx / Math.max(dt, 0.004), 10, dt); J.dy = amorti(J.dy, E.ry / Math.max(dt, 0.004), 10, dt);
    const p = this.monde(0, 1.28, -1.62), k = lisse(0, 1, this.entree); cam.position.copy(this.depart).lerp(p, k); if (k < 1) cam.position.y += 0.35 * Math.sin(k * Math.PI); q1.setFromEuler(eu.set(this.regard.site, this.regard.cap, 0, 'YXZ')); q2.setFromAxisAngle(HAUT, this.cap); q3.copy(this.g.quaternion); q4.copy(q2).slerp(q3, 0.55).multiply(q1); cam.quaternion.copy(q4); J.p.set(cam.position.x, this.y, cam.position.z); J.cap = this.cap + this.regard.cap; J.site = this.regard.site; J.bob = 0; J.amp = 0; J.vitesse = 0; J.auSol = true; J.nage = false; J.air = 0; J.course = 0;
  }
  jauge(ui) { const a = this.relatif(), rel = -(this.regard.cap - Math.PI) * 0; ui.etatVoile({ voile: this.hisse, gain: this.gain * Math.min(1, this.hisse * 1.4), vent: -a * 180 / Math.PI + rel, bome: this.bome * 180 / Math.PI * -1, cote: this.cotV > 0 ? -1 : 1, texte: this.hisse < 0.05 ? 'Voile baissée' : nomAllure(a) }); }
}
const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), q3 = new THREE.Quaternion(), q4 = new THREE.Quaternion(), eu = new THREE.Euler();
