/* Petites scènes qui racontent quelque chose : chaloupe échouée, campement, cairn du sommet, bancs face à la vue ; et ce qui tombe des palmiers. */
import * as THREE from 'three';
import plan from '../../outils/decor.json';
import { ile, hauteur, normale } from './donnees.js';
import { modele, recette } from '../noyau/modeles.js';
import { Chantier } from './chantier.js';
import { alea } from '../noyau/util.js';

const rad = d => d * Math.PI / 180;
export class Decor {
  async charger(avance) { this.m = await modele('decor', avance); }
  construire(scene, village) {
    const C = new Chantier({ par: { ...village.m.par, ...this.m.par } }); this.poses = C.poses; this.scenes = plan.scenes;
    for (const s of plan.scenes) for (const [nom, dx, dz, cap, o = {}] of s.poses) { const x = s.x + dx, z = s.z + dz; C.poser(nom, x, hauteur(x, z) - (o.h ?? 0.03), z, rad(cap), { groupe: 'decor', roulis: o.r || 0, tangage: o.t || 0, e: o.e || 1, surface: nom === 'cairn' ? 'roche' : 'bois' }); }
    this.groupes = C.finir(scene); const h = this.poses.cairn[0].rep.hampe; village.pavillon(scene, h.clone(), 2.1, 1.3);
    this.semerPalmes(scene);
  }
  /** palmes sèches et noix de coco au pied des palmiers, par carrés de 90 m */
  semerPalmes(scene) {
    const r = alea(77), lots = new Map(), M = new THREE.Matrix4(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), n = new THREE.Vector3(), p = new THREE.Vector3(), s = new THREE.Vector3(), c = new THREE.Color(); this.lots = [];
    const mettre = (nom, x, z, e) => { const y = hauteur(x, z); if (y < 1) return; normale(x, z, n); if (n.y < 0.9) return; q.setFromUnitVectors(up, n).multiply(q2.setFromAxisAngle(up, r() * 6.283)); M.compose(p.set(x, y - 0.01, z), q, s.setScalar(e)); const k = nom + '|' + Math.floor(x / 90) + ',' + Math.floor(z / 90); let l = lots.get(k); if (!l) lots.set(k, l = []); l.push([M.clone(), 0.75 + 0.45 * r()]); };
    for (const t of ile.nature.palmier) { if (t.e < 0.72) continue; const a = r() * 6.283, d = 1.1 + r() * 2.4; if (r() < 0.55) mettre('palme', t.x + Math.cos(a) * d, t.z + Math.sin(a) * d, 0.8 + r() * 0.5); if (r() < 0.34) mettre('noix', t.x + Math.cos(a + 2) * d * 0.7, t.z + Math.sin(a + 2) * d * 0.7, 0.85 + r() * 0.35); }
    const mp = recette('uni', { double: true, cle: 'palme' }); for (const [k, l] of lots) { const nom = k.split('|')[0], me = new THREE.InstancedMesh(this.m.geo(nom), nom === 'palme' ? mp : recette('uni'), l.length); l.forEach(([m, v], i) => { me.setMatrixAt(i, m); me.setColorAt(i, c.setRGB(v, v * 0.98, v * 0.94)); }); me.computeBoundingSphere(); me.castShadow = me.receiveShadow = true; me.layers.enable(1); scene.add(me); this.lots.push(me); }
  }
  maj(cam) { for (const m of this.groupes.decor.children) { const b = m.geometry.boundingSphere; m.visible = b.center.distanceTo(cam.position) < b.radius + 190; }
    for (const m of this.lots) { const b = m.boundingSphere; m.visible = b.center.distanceTo(cam.position) < b.radius + 85; } }
}
