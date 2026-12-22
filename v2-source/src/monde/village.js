/* Village, ponton, pont : pose les bâtiments, réunit leurs mailles par matière, déclare lanternes et collisions. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import plan from '../../outils/village.json';
import quai from '../../outils/quai.json';
import { ile, hauteur } from './donnees.js';
import { matiere } from './matiere.js';
import { modele, recette } from '../noyau/modeles.js';
import { ajouterSolide } from '../noyau/solides.js';
import { ajouterLampe } from './lampes.js';
import { textePeint, pavillonIle } from '../noyau/dessin.js';

const rad = a => a * Math.PI / 180;
/** étoffe au vent : u.x = 0 au point d'attache */
export function matiereEtoffe(opts = {}) {
  return matiere({ double: true, matiere: 'tissu', forceMat: 0.3, trans: 0.5, couleurs: !opts.carte, ...opts,
    vertex: `{ float u_ = uv.x; vec2 d_ = uVent.xy; float f_ = uVent.z; float a_ = uT * (5. + 4. * f_) - u_ * ${(opts.ondes ?? 7).toFixed(1)} + pm.x * .3; vec2 n_ = vec2(-d_.y, d_.x); pm.xz += n_ * sin(a_) * u_ * ${(opts.ampl ?? 0.22).toFixed(2)} * (.35 + f_); pm.y += (sin(a_ * .7 + 1.) * .08 - (1. - f_) * ${(opts.tombe ?? 0.5).toFixed(2)} * u_) * u_; }`,
    ...(opts.carte ? { uniformes: { uCarte: { value: opts.carte } }, parsV: 'varying vec2 vU2;', debutV: 'vU2 = uv;', parsF: 'varying vec2 vU2; uniform sampler2D uCarte;', fragment: 'vec4 tc_ = texture2D(uCarte, vU2); diffuseColor.rgb *= pow(tc_.rgb, vec3(2.2));' } : {}) });
}
export class Village {
  async charger(avance) { this.m = await modele('village', avance); }
  construire(scene) {
    this.scene = scene; const lots = new Map(), O = new THREE.Object3D(); this.poses = {}; this.occupe = [];
    const poser = (nom, x, y, z, cap, groupe = 'village', e = 1, tangage = 0, long = 1) => {
      O.position.set(x, y, z); O.rotation.set(-tangage, cap, 0, 'YXZ'); O.scale.set(e, e, e * long); O.updateMatrix(); const M = O.matrix.clone(), src = this.m.par[nom]; if (!src) throw new Error('Modèle absent du village : ' + nom);
      for (const c of src.isMesh ? [src] : src.children.filter(c => c.isMesh)) { const k = groupe + '|' + c.userData.mat; if (!lots.has(k)) lots.set(k, []); lots.get(k).push(c.geometry.clone().applyMatrix4(M)); }
      const col = this.m.par['COL_' + nom]; if (col) ajouterSolide(col.isMesh ? col.geometry : col.children[0].geometry, M, 'bois');
      for (const l of src.userData.lampes || []) { const p = new THREE.Vector3(l[0], l[1], l[2]).applyMatrix4(M); ajouterLampe(p.x, p.y, p.z, l[3], groupe === 'taverne'); }
      const pose = { nom, M, x, y, z, cap, rep: {} }; src.children.forEach(c => { if (!c.isMesh && c.name.startsWith(nom + '_')) pose.rep[c.name.slice(nom.length + 1)] = c.position.clone().applyMatrix4(M); }); (this.poses[nom] ||= []).push(pose); return pose;
    };
    for (const b of plan.batiments) { const [x, z] = b.pos, y = hauteur(x, z); poser(b.modele, x, y, z, rad(b.cap)); if (b.modele === 'taverne') poser('taverne_dedans', x, y, z, rad(b.cap), 'taverne'); this.occupe.push([x, z, b.rayon]); }
    poser('dallage', 118, hauteur(118, 224), 224, 0);
    for (const [nom, x, z, cap] of plan.accessoires) { poser(nom, x, hauteur(x, z), z, rad(cap)); this.occupe.push([x, z, nom === 'lampadaire' ? 0.8 : 2]); }
    for (const [i, gx, gz, gc, , , k] of plan.jardins) { const b = plan.batiments[i], a = rad(b.cap), x = b.pos[0] + gx * Math.cos(a) + gz * Math.sin(a), z = b.pos[1] - gx * Math.sin(a) + gz * Math.cos(a); poser('jardinet_' + k, x, hauteur(x, z) - 0.02, z, a + rad(gc)); this.occupe.push([x, z, 3.2]); }
    for (const l of plan.clotures) for (let i = 0; i < l.length - 1; i++) { const [x0, z0] = l[i], [x1, z1] = l[i + 1], d = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.round(d / 2)), cap = Math.atan2(x1 - x0, z1 - z0); for (let k = 0; k < n; k++) { const f = t => [x0 + (x1 - x0) * t, z0 + (z1 - z0) * t], [ax, az] = f(k / n), [bx, bz] = f((k + 1) / n), ya = hauteur(ax, az), yb = hauteur(bx, bz); poser('cloture', (ax + bx) / 2, (ya + yb) / 2, (az + bz) / 2, cap, 'village', 1, Math.atan2(yb - ya, d / n), d / n / 2); } }
    this.quai = poser('quai', 140, 0, 298.5, 0); this.quai.Y = quai.Y; this.quai.L = quai.L; const p = ile.info.pont; this.pont = poser('pont', p.x, 14.46, p.z, p.angle, 'pont');
    for (const q of plan.panneaux) this.panneau(q, poser);
    this.groupes = {}; for (const [k, l] of lots) { const [g, mat] = k.split('|'); if (!this.groupes[g]) { this.groupes[g] = new THREE.Group(); scene.add(this.groupes[g]); } const m = new THREE.Mesh(l.length > 1 ? mergeGeometries(l) : l[0], recette(mat)); m.castShadow = !['verre', 'lumiere', 'braise', 'vitre', 'jour'].includes(mat) && g !== 'taverne'; m.receiveShadow = true; m.matrixAutoUpdate = false; if (m.castShadow) m.layers.enable(1); m.geometry.computeBoundingSphere(); this.groupes[g].add(m); }
    // enseigne de la taverne
    const T = this.taverne = this.poses.taverne[0], en = new THREE.Mesh(new THREE.PlaneGeometry(3.5, 0.52), matiere({ couleurs: false, transparent: true, opacite: 1, uniformes: { uTx: { value: textePeint('Le Kraken Assoiffé', { w: 1024, h: 152, taille: 0.8 }) } }, parsV: 'varying vec2 vU2;', debutV: 'vU2 = uv;', parsF: 'varying vec2 vU2; uniform sampler2D uTx;', fragment: 'vec4 tc_ = texture2D(uTx, vU2); diffuseColor = vec4(pow(tc_.rgb, vec3(2.2)), tc_.a);', cle: 'enseigne' })); en.position.copy(T.rep.enseigne); en.rotation.set(-0.08, T.cap, 0, 'YXZ'); scene.add(en);
    this.fanions(scene); this.pavillon(scene, this.poses.vigie[0].rep.pavillon, 2.6, 1.7);
    this.centre = new THREE.Vector3(118, 11, 224);
  }
  panneau(q, poser) {
    const [x, z] = q.pos, y = hauteur(x, z); poser('panneau', x, y, z, rad(q.cap)); this.occupe.push([x, z, 1]); const cols = ['#3f8c86', '#d8a243', '#a63d30'];
    q.fleches.forEach(([txt, cap], i) => { // chaque flèche pointe vraiment vers le lieu
      const g = new THREE.Group(); g.position.set(x, y + 1.98 - i * 0.36, z); g.rotation.y = rad(cap) - Math.PI / 2; const s = new THREE.Shape([[-0.35, -0.14], [0.85, -0.15], [1.04, 0.0], [0.85, 0.14], [-0.36, 0.13]].map(p => new THREE.Vector2(...p))), geo = new THREE.ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 1 }); geo.translate(0, 0, 0.07);
      const m = new THREE.Mesh(geo, matiere({ couleurs: false, couleur: new THREE.Color(cols[i % 3]).multiplyScalar(0.9), matiere: 'bois', forceMat: 0.6, cle: 'pan' + i })); m.castShadow = true; m.receiveShadow = true; m.layers.enable(1); g.add(m);
      for (const c of [1, -1]) { const t = new THREE.Mesh(new THREE.PlaneGeometry(1.12, 0.2), new THREE.MeshBasicMaterial()); t.material = matiere({ couleurs: false, transparent: true, opacite: 1, uniformes: { uTx: { value: textePeint(txt, { w: 512, h: 92, taille: 0.66, couleur: '#fff3d2' }) } }, parsV: 'varying vec2 vU2;', debutV: 'vU2 = uv;', parsF: 'varying vec2 vU2; uniform sampler2D uTx;', fragment: 'vec4 tc_ = texture2D(uTx, vU2); diffuseColor = vec4(pow(tc_.rgb, vec3(2.2)), tc_.a);', cle: 'enseigne' }); t.position.set(0.28, 0, c > 0 ? 0.136 : 0.052); if (c < 0) t.rotation.y = Math.PI; g.add(t); } this.scene.add(g); });
  }
  /** guirlandes de fanions tendues au-dessus de la place */
  fanions(scene) {
    const hau = (x, z, h) => new THREE.Vector3(x, hauteur(x, z) + h, z), paires = plan.fanions.map(f => [hau(f[0], f[1], f[2]), hau(f[3], f[4], f[5])]);
    const P = [], N = [], C = [], U = [], I = [], cols = ['#b2432f', '#e0b04a', '#2f847c', '#e9dcba', '#3f6d99'].map(c => new THREE.Color(c)); let k = 0;
    for (const [a, b] of paires) { const n = Math.round(a.distanceTo(b) / 0.55), lat = new THREE.Vector3().subVectors(b, a).setY(0).normalize(), nor = new THREE.Vector3(-lat.z, 0.1, lat.x), pt = t => a.clone().lerp(b, t).add(new THREE.Vector3(0, -3.2 * t * (1 - t), 0)); for (let i = 0; i < n; i++) { const p0 = pt(i / n), p1 = pt((i + 0.72) / n), p2 = pt((i + 0.36) / n).add(new THREE.Vector3(0, -0.42, 0)), c = cols[(k + i) % 5], q0 = pt(i / n), q1 = pt((i + 1) / n), o = P.length / 3; for (const [p, u] of [[p0, 0], [p1, 0], [p2, 0.55]]) { P.push(...p); N.push(...nor); C.push(c.r, c.g, c.b, 1); U.push(u, 0); } I.push(o, o + 1, o + 2); for (const p of [q0, q1, q1.clone().add(new THREE.Vector3(0, 0.03, 0)), q0.clone().add(new THREE.Vector3(0, 0.03, 0))]) { P.push(...p); N.push(...nor); C.push(0.45, 0.32, 0.18, 1); U.push(0, 0); } I.push(o + 3, o + 4, o + 5, o + 3, o + 5, o + 6); } k += 2; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); const m = new THREE.Mesh(g, matiereEtoffe({ ampl: 0.3, tombe: 0.0, cle: 'fanion' })); m.receiveShadow = true; m.castShadow = true; m.layers.enable(1); scene.add(m);
  }
  pavillon(scene, p, L, h) { const g = new THREE.PlaneGeometry(L, h, 16, 6); g.translate(L / 2, -h / 2, 0); const m = this.drapeau = new THREE.Mesh(g, matiereEtoffe({ carte: pavillonIle(), ampl: 0.55, tombe: 0.9, ondes: 8, cle: 'pavillon' })); m.position.copy(p); m.frustumCulled = false; scene.add(m); }
  maj(cam, vent) { this.drapeau.rotation.y = -Math.atan2(vent.z, vent.x); const d = Math.hypot(cam.position.x - this.taverne.x, cam.position.z - this.taverne.z); this.groupes.taverne.visible = d < 45; }
}
