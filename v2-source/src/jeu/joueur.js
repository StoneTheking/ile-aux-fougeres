/* Le corps du joueur : marche, course, saut, nage, escalade des rochers, regard. */
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { G } from '../noyau/etat.js';
import { E, tenu, presse } from '../noyau/entrees.js';
import { clamp, lerp, lisse, amorti } from '../noyau/util.js';
import { hauteur, pente, cote, biome } from '../monde/donnees.js';
import { surfaceEau } from '../monde/mer.js';
import { solSous, repousser } from '../noyau/solides.js';
import { son } from '../noyau/son.js';

const MARCHE = 0.55, OEIL = 1.66, RAYON = 0.32;
export class Joueur {
  constructor(nature, particules) {
    this.nature = nature; this.part = particules; this.p = new THREE.Vector3(-186, 2, 318); this.v = new THREE.Vector3(); this.cap = 0; this.site = 0; this.auSol = false; this.nage = false; this.course = 0; this.vitesse = 0; this.pasD = 0; this.oeil = OEIL; this.yl = this.p.y; this.choc = 0; this.air = 0; this.grimpe = 0; this.surface = 'herbe'; this.eau = 0; this.bob = 0; this.essouffle = 0; this.sol = { y: 0, surface: null }; this.dx = 0; this.dy = 0; this.brasse = 0; this.fov = 0;
    // rochers : une grille et un arbre par forme, pour marcher dessus
    this.grille = new Map(); this.arbres = {}; for (const i of nature.rochers) { const k = (i.x >> 3) + ',' + (i.z >> 3); (this.grille.get(k) || this.grille.set(k, []).get(k)).push(i); i.M = new THREE.Matrix4().fromArray(i.m); i.inv = i.M.clone().invert(); const c = i.nom + i.v; if (!this.arbres[c]) { const g = nature.mm.geo(`${i.nom}_${i.v}_L1`); g.computeBoundingSphere(); this.arbres[c] = { b: new MeshBVH(g.clone()), r: g.boundingSphere.radius + g.boundingSphere.center.length() }; } i.arbre = this.arbres[c]; }
    this.rayon = new THREE.Ray(); this.q = new THREE.Vector3();
  }
  /** sommet du rocher à la verticale de (x, z), ou -Infinity */
  roche(x, z) {
    let h = -Infinity; const a = x >> 3, b = z >> 3; for (let i = a - 1; i <= a + 1; i++) for (let j = b - 1; j <= b + 1; j++) { const l = this.grille.get(i + ',' + j); if (l) for (const o of l) { if (Math.hypot(o.x - x, o.z - z) > o.arbre.r * o.e) continue; const R = this.rayon; R.origin.set(x, o.y + o.arbre.r * o.e * 1.3, z).applyMatrix4(o.inv); R.direction.set(0, -1, 0).transformDirection(o.inv); const t = o.arbre.b.raycastFirst(R, THREE.DoubleSide); if (t) h = Math.max(h, this.q.copy(t.point).applyMatrix4(o.M).y); } } return h;
  }
  solEn(x, y, z, res) { return solSous(x, y, z, res, (a, b, c) => { const h = this.roche(a, c); return h <= b + MARCHE ? h : -Infinity; }); }
  placer(x, z, cap, y) { this.p.set(x, y ?? this.solEn(x, 400, z), z); if (y === undefined) this.p.y = Math.max(hauteur(x, z), this.roche(x, z)); this.v.set(0, 0, 0); this.yl = this.p.y; if (cap !== undefined) { this.cap = cap; this.site = 0; } this.auSol = true; this.nage = false; this.choc = 0; }
  regarder(dt, k = 1) { this.cap += E.rx * k; this.site = clamp(this.site + E.ry * k, -1.45, 1.45); this.dx = amorti(this.dx, E.rx / Math.max(dt, 0.004), 10, dt); this.dy = amorti(this.dy, E.ry / Math.max(dt, 0.004), 10, dt); }
  surfaceTerrain(x, z) { if (biome(x, z, 0) > 0.45 && hauteur(x, z) < 9) return 'sable'; if (pente(x, z) > 0.85 || hauteur(x, z) > 92) return 'roche'; return 'herbe'; }
  maj(dt, actif = true) {
    const n = Math.max(1, Math.ceil(dt / 0.02)); for (let i = 0; i < n; i++) this.pas(dt / n, actif && i === 0, actif); 
  }
  pas(dt, bord, actif) {
    const p = this.p, v = this.v, ix = actif ? E.x : 0, iy = actif ? E.y : 0, s = Math.sin(this.cap), c = Math.cos(this.cap); let wx = -s * iy + c * ix, wz = -c * iy - s * ix; const veut = Math.hypot(wx, wz), courir = actif && tenu('courir') && veut > 0.1 && iy > -0.2;
    const eau = surfaceEau(p.x, p.z), fond = eau === null ? 0 : eau - this.sol.y; this.eau = eau === null ? 0 : Math.max(0, eau - p.y); const nageait = this.nage; this.nage = eau !== null && fond > 1.38 && p.y < eau - 1.15; this.niveau = eau;
    this.course = amorti(this.course, courir ? 1 : 0, 8, dt); let vmax = lerp(3.7, 6.9, this.course); if (this.nage) vmax = courir ? 3.7 : 2.5; else if (this.eau > 0.15) vmax *= lerp(1, 0.55, clamp(this.eau / 1.2, 0, 1)); if (this.epuise) vmax *= 0.45;
    if (!this.nage && this.auSol && !this.sol.surface) { const g = {}; const pe = pente(p.x, p.z, g); if (pe > 0.55 && veut > 0) { const m = (wx * g.x + wz * g.z) / (pe * veut); if (m > 0) vmax *= 1 - 0.5 * lisse(0.55, 1.25, pe) * m; } if (pe > (biome(p.x, p.z, 2) > 0.3 ? 2.4 : 1.32)) { v.x -= g.x / pe * 13 * dt; v.z -= g.z / pe * 13 * dt; const m = wx * g.x + wz * g.z; if (m > 0) { wx -= g.x * m / (pe * pe); wz -= g.z * m / (pe * pe); } } }
    const k = this.nage ? 3.2 : this.auSol ? 11 : 2.2; v.x = amorti(v.x, wx * vmax, k, dt); v.z = amorti(v.z, wz * vmax, k, dt);
    // courant qui ramène vers l'île
    const R = Math.hypot(p.x, p.z); if (this.nage && R > 520) { v.x -= p.x / R * (R - 520) * 0.05 * dt * 10; v.z -= p.z / R * (R - 520) * 0.05 * dt * 10; }
    if (bord && presse('sauter') && (this.auSol || this.air < 0.12) && !this.nage && this.grimpe <= 0) { v.y = this.eau > 0.7 ? 3.6 : 5.3; this.auSol = false; this.air = 1; this.y0 = p.y; son.saut(); }
    // déplacement horizontal, avec les rochers comme marches ou comme murs à escalader
    const ax = p.x, az = p.z; let nx = p.x + v.x * dt, nz = p.z + v.z * dt; const rh = this.roche(nx + wx * 0.28, nz + wz * 0.28), haut = rh - p.y; this.grimpe -= dt;
    if (haut > MARCHE && haut < 60) {
      if (haut < 2.7 && veut > 0.3 && !this.nage && v.y < 2.6) { if (this.grimpe <= 0) { son.saut(); } this.grimpe = 0.18; v.y = 2.5; this.auSol = false; nx = ax; nz = az; }
      else if (this.roche(nx, nz) - p.y > MARCHE) { if (this.roche(nx, az) - p.y <= MARCHE) nz = az; else if (this.roche(ax, nz) - p.y <= MARCHE) nx = ax; else { nx = ax; nz = az; } }
    }
    p.x = nx; p.z = nz; this.nature.autour(p.x, p.z, t => { if (p.y > t.haut) return; const dx = p.x - t.x, dz = p.z - t.z, d = Math.hypot(dx, dz), m = t.r + RAYON; if (d < m && d > 1e-4) { p.x += dx / d * (m - d); p.z += dz / d * (m - d); } }); repousser(p, RAYON, 1.75, 0.42, v); this.pousse?.(p);
    // vertical
    const h = this.solEn(p.x, p.y, p.z, this.sol), eau2 = eau;
    if (this.nage) { let haut = eau2; for (const [a, b] of [[.7, 0], [-.7, 0], [0, .7], [0, -.7]]) { const q = surfaceEau(p.x + a, p.z + b); if (q !== null && q > haut) haut = q; } /* garder la tête au-dessus de la vague qui arrive */ const but = haut - 1.36; v.y = 0; p.y = amorti(p.y, Math.max(but + 0.04 * Math.sin(G.t * 1.9), h), nageait ? 7 : 3.5, dt); this.auSol = false; this.air = 0; if (!nageait) { son.plouf(clamp((this.y0 ?? p.y) - p.y, 0.4, 5) * 0.25 + 0.2); this.part.eclabousser(p.x, eau2, p.z, 0.8); this.y0 = undefined; } }
    else {
      if (this.auSol) { if (h > p.y - 0.5 && v.y <= 0) { p.y = h; v.y = 0; this.air = 0; } else { this.auSol = false; this.y0 = p.y; } }
      if (!this.auSol) { this.air += dt; if (this.grimpe <= 0) v.y -= 14 * dt; if (eau !== null && p.y < eau - 0.3) v.y = Math.max(v.y, -2.4); p.y += v.y * dt; if (p.y <= h && v.y <= 0.01) { const ch = (this.y0 ?? p.y) - h; p.y = h; const vy = -v.y; v.y = 0; this.auSol = true; this.air = 0; this.y0 = undefined; if (vy > 2.5) { this.choc = Math.min(1, vy / 12); son.reception(this.surfaceIci(), clamp(vy / 7, 0.5, 1.5)); if (vy > 4 && this.eau < 0.05) this.part.poussiere(p.x, p.y, p.z, undefined, 4, clamp(ch * 0.25, 0.6, 1.4)); } } }
    }
    this.vitesse = Math.hypot(p.x - ax, p.z - az) / dt; if (this.vitesse > 25) this.vitesse = 0;
    // pas et brasses
    if (this.auSol && this.vitesse > 0.6) { this.pasD += this.vitesse * dt; const L = lerp(1.35, 2.05, this.course); if (this.pasD > L) { this.pasD -= L; const f = this.surfaceIci(); son.pas(f, 0.7 + 0.5 * this.course, this.eau); if (this.eau > 0.06) this.part.eclabousser(p.x, eau, p.z, 0.12); else if (this.course > 0.6 && f === 'sable') this.part.poussiere(p.x, p.y, p.z, [0.75, 0.62, 0.42], 2, 0.6); } this.bob += this.vitesse * dt * Math.PI / L; }
    if (this.nage) { const a = this.brasse; this.brasse = (this.brasse + dt * (veut > 0.1 ? (courir ? 0.95 : 0.68) : 0.22)) % 1; if (this.brasse < a && veut > 0.1) son.brasse(); }
    this.yl = this.auSol ? amorti(this.yl, p.y, 16, dt) : p.y; if (Math.abs(this.yl - p.y) > 0.7) this.yl = p.y; this.choc = amorti(this.choc, 0, 7, dt);
  }
  surfaceIci() { return this.eau > 0.06 ? 'eau' : this.sol.surface || this.surfaceTerrain(this.p.x, this.p.z); }
  /** place la caméra à hauteur d'yeux */
  camera(cam, dt) {
    const a = this.auSol ? clamp(this.vitesse / 5, 0, 1.2) : 0; this.amp = amorti(this.amp || 0, a, 6, dt); const b = Math.sin(this.bob), b2 = Math.sin(this.bob * 2 + 0.6); let y = this.yl + this.oeil + b2 * 0.028 * this.amp - this.choc * 0.22; if (this.nage) y = Math.max(y, (this.niveau ?? 0) + 0.12) + 0.04 * Math.sin(this.brasse * Math.PI * 2);
    cam.position.set(this.p.x + Math.cos(this.cap) * b * 0.018 * this.amp, y, this.p.z - Math.sin(this.cap) * b * 0.018 * this.amp); cam.rotation.set(this.site - this.choc * 0.05, this.cap, -b * 0.0035 * this.amp - (E.x || 0) * 0.004 * this.amp, 'YXZ');
  }
  cote() { return cote(this.p.x, this.p.z); }
}
