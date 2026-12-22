/* Plantes et rochers : instances triées par distance, trois niveaux de détail, fruits accrochés aux touffes. */
import * as THREE from 'three';
import { ile, hauteur, normale } from './donnees.js';
import { recette, profondeurPlante, modele } from '../noyau/modeles.js';
import { alea, lisse, lerp } from '../noyau/util.js';
import { G } from '../noyau/etat.js';
import { chemin } from './donnees.js';
import { Lointains } from './lointains.js';

/* n : variantes, d : bascules L0→L1→L2→disparition, ombre, tronc : rayon de collision, enf : enfoncement, pente : s'incline avec le sol */
const FICHES = {
  palmier: { n: 3, d: [34, 105, 1500], ombre: 1, tronc: 0.24 }, jungle: { n: 3, d: [40, 125, 1500], ombre: 1, tronc: 0.75 }, feuillu: { n: 3, d: [34, 100, 1300], ombre: 1, tronc: 0.34 }, pin: { n: 3, d: [36, 115, 1500], ombre: 1, tronc: 0.32 },
  cerisier: { n: 2, d: [34, 100, 1200], ombre: 1, tronc: 0.26, fruit: 'cerise' }, pommier: { n: 2, d: [30, 90, 900], ombre: 1, tronc: 0.26, fruit: 'pomme' }, oranger: { n: 2, d: [30, 90, 900], ombre: 1, tronc: 0.26, fruit: 'orange' }, citronnier: { n: 2, d: [30, 90, 900], ombre: 1, tronc: 0.24, fruit: 'citron' },
  fougere_arbre: { n: 2, d: [28, 80, 700], ombre: 1, tronc: 0.22 }, bananier: { n: 2, d: [24, 70, 500], ombre: 1, tronc: 0.3 }, bambou: { n: 3, d: [26, 75, 800], ombre: 1, tronc: 0.6 },
  buisson: { n: 3, d: [15, 42, 230], ombre: 1, enf: 0.06 }, buisson_jungle: { n: 2, d: [15, 42, 200], ombre: 1, enf: 0.06 }, buisson_baies: { n: 1, d: [18, 45, 230], ombre: 1, enf: 0.06, fruit: 'baie' }, hibiscus: { n: 2, d: [15, 40, 200], ombre: 1, enf: 0.05 },
  fougere: { n: 2, d: [11, 28, 95], ombre: 1 }, fougere_bleue: { n: 1, d: [11, 28, 95], ombre: 1 }, grandes_feuilles: { n: 2, d: [11, 30, 100], ombre: 1 }, herbe: { n: 2, d: [10, 24, 80] }, herbe_seche: { n: 1, d: [12, 30, 95] }, marguerites: { n: 1, d: [9, 24, 85] }, lupins: { n: 1, d: [12, 32, 120] },
  rocher: { n: 4, d: [26, 85, 1000], ombre: 1, enf: 0.18, mineral: 1, pente: 0.6 }, rocher_mer: { n: 4, d: [40, 120, 1500], ombre: 1, enf: 0.4, mineral: 1 }, bois_flotte: { n: 2, d: [16, 45, 200], ombre: 1, mineral: 1, pente: 1 },
  galet: { n: 3, d: [7, 18, 55], mineral: 1, pente: 1, ramasse: 'galet' }, coquillage: { n: 1, d: [7, 16, 50], mineral: 1, pente: 1, ramasse: 'coquillage' }, coquille: { n: 1, d: [7, 16, 50], mineral: 1, pente: 1, ramasse: 'coquille' }, etoile: { n: 2, d: [8, 18, 55], mineral: 1, pente: 1, ramasse: 'etoile' },
};
export const FRUITS = ['pomme', 'orange', 'citron', 'cerise', 'baie'];
const LOINTAINS = ['jungle', 'feuillu', 'pin', 'cerisier', 'pommier', 'oranger', 'citronnier']; // au-delà de d[1] × 1,2 : une image
const TUILE = 48, REPOUSSE = 240;

export class Nature {
  async charger(avance) {
    const [v, m, a] = await Promise.all([modele('vegetation', avance), modele('mineraux', avance), fetch(chemin('monde/ancres.json')).then(r => r.json())]); this.mv = v; this.mm = m; this.ancres = a;
  }
  construire(scene, gl) {
    this.scene = scene; this.groupe = new THREE.Group(); scene.add(this.groupe); this.tuiles = new Map(); this.lots = []; this.arbresFruit = []; this.ramassables = []; this.troncs = new Map(); this.rochers = [];
    const q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), n = new THREE.Vector3(), p = new THREE.Vector3(), s = new THREE.Vector3(), M = new THREE.Matrix4(), c = new THREE.Color(), r = alea(99);
    for (const [nom, f] of Object.entries(FICHES)) {
      const src = f.mineral ? this.mm : this.mv, liste = ile.nature[nom] || [], lots = [];
      for (let v = 0; v < f.n; v++) lots.push([0, 1, 2].map(L => ({ nom, f, L, geo: src.geo(`${nom}_${v}_L${L}`), n: 0, nO: 0, cap: 0, mesh: null })));
      for (const o of liste) {
        const lot = lots[o.v % f.n]; q.setFromAxisAngle(up, nom === 'palmier' ? o.cap : o.cap); if (f.pente) { normale(o.x, o.z, n).lerp(up, 1 - f.pente).normalize(); q.premultiply(q2.setFromUnitVectors(up, n)); }
        const e = o.e * (nom === 'rocher' ? 1.15 : 1), y = o.y - (f.enf || 0) * e; p.set(o.x, y, o.z); s.set(e, e * (0.92 + 0.16 * o.a), e); M.compose(p, q, s);
        if (nom === 'galet' || nom === 'etoile' || nom === 'coquillage' || nom === 'coquille') c.setRGB(1, 1, 1); else { const t = o.a - 0.5; c.setRGB(1 + t * 0.30, 1 + t * 0.10, 1 - t * 0.22).multiplyScalar(0.90 + 0.22 * r()); }
        const i = { x: o.x, y, z: o.z, e, m: M.toArray(), c: [c.r, c.g, c.b], lot, visible: true, nom, cap: o.cap, v: o.v % f.n };
        const k = Math.floor(o.x / TUILE) + ',' + Math.floor(o.z / TUILE); let t = this.tuiles.get(k); if (!t) this.tuiles.set(k, t = { x: (Math.floor(o.x / TUILE) + 0.5) * TUILE, z: (Math.floor(o.z / TUILE) + 0.5) * TUILE, y0: y, y1: y, l: [] }); t.l.push(i); t.y0 = Math.min(t.y0, y); t.y1 = Math.max(t.y1, y + (f.tronc ? 14 : 2));
        if (f.tronc) this.obstacle(o.x, o.z, f.tronc * e, y + 8); if (nom === 'rocher' || nom === 'rocher_mer') this.rochers.push(i); if (f.ramasse) { i.objet = f.ramasse; this.ramassables.push(i); }
        if (f.fruit) { const an = this.ancres[`${nom}_${i.v}`] || []; i.fruit = f.fruit; i.points = an.map(a => new THREE.Vector3(...a).applyMatrix4(M)); i.cueilli = new Float32Array(an.length).fill(-1e9); this.arbresFruit.push(i); }
      }
      this.lots.push(...lots.flat());
    }
    for (const t of this.tuiles.values()) t.r = Math.hypot(TUILE * 0.72, (t.y1 - t.y0) / 2);
    // capacité de chaque lot : le nombre total de la variante, plafonné par la densité possible à cette distance
    const compte = new Map(); for (const t of this.tuiles.values()) for (const i of t.l) compte.set(i.lot, (compte.get(i.lot) || 0) + 1);
    const mp = recette('plante'), prof = profondeurPlante();
    for (const [lot, nb] of compte) for (const o of lot) {
      o.cap = nb; const mesh = o.mesh = new THREE.InstancedMesh(o.geo, o.f.mineral ? recette(o.nom.startsWith('rocher') ? 'pierre' : o.nom === 'bois_flotte' ? 'bois' : 'uni') : mp, nb); mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(nb * 3), 3); mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
      mesh.frustumCulled = false; mesh.count = 0; mesh.receiveShadow = o.L < 2; mesh.castShadow = !!o.f.ombre; mesh.matrixAutoUpdate = false; if (o.f.ombre) mesh.layers.enable(1); if (!o.f.mineral) mesh.customDepthMaterial = prof;
      // la carte d'ombre ne dessine que les premières instances, rangées du plus proche au plus lointain
      mesh.onBeforeShadow = () => { mesh.count = o.nO; }; mesh.onAfterShadow = () => { mesh.count = o.n; }; this.groupe.add(mesh);
    }
    this.fruits = {}; for (const f of FRUITS) {
      const mat = recette('uni', { vent: 'plante', parsV: 'attribute vec3 aPied;', pied: 'pied = aPied;', cle: 'fruit' }), g = this.mm.geo(f).clone(), cap = 900, m = new THREE.InstancedMesh(g, mat, cap); m.pied = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3); m.pied.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aPied', m.pied); m.count = 0; m.frustumCulled = false; m.receiveShadow = true; this.groupe.add(m); this.fruits[f] = m;
    }
    this.der = { x: 1e9, z: 1e9, lx: 0, lz: 0, ly: 0, im: -99 }; this.frustum = new THREE.Frustum(); this.camL = new THREE.PerspectiveCamera(); this.sph = new THREE.Sphere(); this.dir = new THREE.Vector3(); this.echelle = 1; this.lointain = []; this.images = new Lointains(gl, LOINTAINS.flatMap(nom => Array.from({ length: FICHES[nom].n }, (_, v) => ({ nom, v, geo: this.mv.geo(`${nom}_${v}_L1`) }))), 4200); this.groupe.add(this.images.mesh);
    for (const t of this.tuiles.values()) for (const i of t.l) { const d = this.images.index.get(i.nom + i.v); if (d) i.im = [(d[0] + 1) * (i.m[12] * 7.3 % 1 > 0 && Math.floor(i.x * 3.7) % 2 ? -1 : 1), d[1], d[2], d[3]]; }
  }
  obstacle(x, z, r, haut) { const k = (x >> 2) + ',' + (z >> 2); let l = this.troncs.get(k); if (!l) this.troncs.set(k, l = []); l.push({ x, z, r, haut }); }
  /** troncs proches, pour les collisions */
  autour(x, z, f) { const a = x >> 2, b = z >> 2; for (let i = a - 1; i <= a + 1; i++) for (let j = b - 1; j <= b + 1; j++) { const l = this.troncs.get(i + ',' + j); if (l) for (const t of l) f(t); } }
  maj(cam, rayonOmbre, force = false) {
    const d = this.der; cam.getWorldDirection(this.dir); const bouge = Math.hypot(cam.position.x - d.x, cam.position.z - d.z), tourne = 1 - (this.dir.x * d.lx + this.dir.y * d.ly + this.dir.z * d.lz);
    if (!force && G.image - d.im < 4) return; if (!force && bouge < 1.6 && tourne < 0.004 && G.image - d.im < 90) return;
    d.x = cam.position.x; d.z = cam.position.z; d.lx = this.dir.x; d.ly = this.dir.y; d.lz = this.dir.z; d.im = G.image;
    const cl = this.camL; cl.fov = Math.min(cam.fov + 16, 120); cl.aspect = cam.aspect * 1.12; cl.near = 0.1; cl.far = 3000; cl.position.copy(cam.position); cl.quaternion.copy(cam.quaternion); cl.updateProjectionMatrix(); cl.updateMatrixWorld(); this.frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cl.projectionMatrix, cl.matrixWorldInverse));
    const zoom = Math.max(1, Math.tan(36 * Math.PI / 180) / Math.tan(cam.fov * Math.PI / 360)), ec = this.echelle * zoom;
    this.images.debut(); for (const l of this.lots) l.n = 0; const X = cam.position.x, Y = cam.position.y, Z = cam.position.z, loin = this.lointain; loin.length = 0;
    const poser = (i, o, k) => { const n = o.n++, a = o.mesh.instanceMatrix.array, b = n * 16, m = i.m; for (let q = 0; q < 16; q++) a[b + q] = m[q]; if (k < 1) for (let q = 0; q < 11; q++) if (q % 4 < 3) a[b + q] *= k; const c = o.mesh.instanceColor.array; c[n * 3] = i.c[0]; c[n * 3 + 1] = i.c[1]; c[n * 3 + 2] = i.c[2]; };
    for (const t of this.tuiles.values()) {
      const dt = Math.max(0, Math.hypot(t.x - X, t.z - Z) - TUILE * 0.72); this.sph.center.set(t.x, (t.y0 + t.y1) / 2, t.z); this.sph.radius = t.r; const vu = this.frustum.intersectsSphere(this.sph); if (!vu && dt > rayonOmbre * 0.8) continue;
      for (const i of t.l) {
        const f = i.lot[0].f; if (dt > f.d[2] * ec || !i.visible) continue; const dx = i.x - X, dz = i.z - Z, dy = i.y - Y, r = Math.sqrt(dx * dx + dz * dz + dy * dy) / Math.max(0.75, Math.min(i.e, 1.5)), max = f.d[2] * ec; if (r > max) continue;
        const L = r < f.d[0] * ec ? 0 : r < f.d[1] * ec ? 1 : 2, k = f.d[2] < 400 ? 1 - lisse(max * 0.78, max, r) : 1; if (k < 0.05) continue;
        if (i.im && r > f.d[1] * 1.2 * ec) { if (vu) this.images.poser(i); continue; } if (r < rayonOmbre) poser(i, i.lot[L], k); else if (vu) loin.push(i, L, k);
      }
    }
    this.images.fin(); for (const l of this.lots) l.nO = l.n; for (let q = 0; q < loin.length; q += 3) poser(loin[q], loin[q].lot[loin[q + 1]], loin[q + 2]);
    for (const l of this.lots) { const m = l.mesh; if (!m) continue; m.count = l.n; m.visible = l.n > 0; if (l.n) { m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, l.n * 16); m.instanceMatrix.needsUpdate = true; m.instanceColor.clearUpdateRanges(); m.instanceColor.addUpdateRange(0, l.n * 3); m.instanceColor.needsUpdate = true; } }
    this.majFruits(cam);
  }
  majFruits(cam) {
    for (const f of FRUITS) this.fruits[f].count = 0; const M = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    for (const a of this.arbresFruit) { if (Math.hypot(a.x - cam.position.x, a.z - cam.position.z) > 75) continue; const m = this.fruits[a.fruit]; for (let k = 0; k < a.points.length && m.count < 900; k++) { const age = G.t - a.cueilli[k]; if (age < REPOUSSE) continue; const e = 1.25 * lisse(REPOUSSE, REPOUSSE + 12, age), p = a.points[k]; q.setFromAxisAngle(up, k * 2.4); s.setScalar(e); M.compose(p, q, s); m.setMatrixAt(m.count, M); m.pied.setXYZ(m.count, a.x, a.y, a.z); m.count++; } }
    for (const f of FRUITS) { const m = this.fruits[f]; m.instanceMatrix.needsUpdate = true; m.pied.needsUpdate = true; m.visible = m.count > 0; }
  }
  invalider() { this.der.im = -999; this.der.x = 1e9; }
}
