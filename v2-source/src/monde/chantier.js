/* Pose de modèles fixes : réunit les mailles par matière, déclare collisions et lanternes. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { recette } from '../noyau/modeles.js';
import { ajouterSolide } from '../noyau/solides.js';
import { ajouterLampe } from './lampes.js';

const SANS_OMBRE = ['verre', 'lumiere', 'braise', 'vitre', 'jour'];
export class Chantier {
  constructor(modele, sansOmbre = []) { this.m = modele; this.lots = new Map(); this.poses = {}; this.sansOmbre = sansOmbre; this.O = new THREE.Object3D(); }
  poser(nom, x, y, z, cap, { groupe = 'fixe', e = 1, tangage = 0, roulis = 0, long = 1, surface = 'bois', dedans = false } = {}) {
    const O = this.O; O.position.set(x, y, z); O.rotation.set(-tangage, cap, roulis, 'YXZ'); O.scale.set(e, e, e * long); O.updateMatrix(); const M = O.matrix.clone(), src = this.m.par[nom]; if (!src) throw new Error('Modèle absent : ' + nom);
    for (const c of src.isMesh ? [src] : src.children.filter(c => c.isMesh)) { const k = groupe + '|' + c.userData.mat + '|' + Math.floor(x / 44) + ',' + Math.floor(z / 44); if (!this.lots.has(k)) this.lots.set(k, []); this.lots.get(k).push(c.geometry.clone().applyMatrix4(M)); }
    const col = this.m.par['COL_' + nom]; if (col) ajouterSolide(col.isMesh ? col.geometry : col.children[0].geometry, M, surface);
    for (const l of src.userData.lampes || []) { const p = new THREE.Vector3(l[0], l[1], l[2]).applyMatrix4(M); ajouterLampe(p.x, p.y, p.z, l[3], dedans); }
    const pose = { nom, M, x, y, z, cap, rep: {} }; src.children.forEach(c => { if (!c.isMesh && c.name.startsWith(nom + '_')) pose.rep[c.name.slice(nom.length + 1)] = c.position.clone().applyMatrix4(M); }); (this.poses[nom] ||= []).push(pose); return pose;
  }
  finir(scene) {
    const groupes = {}; for (const [k, l] of this.lots) { const [g, mat] = k.split('|'); if (!groupes[g]) { groupes[g] = new THREE.Group(); scene.add(groupes[g]); } const m = new THREE.Mesh(l.length > 1 ? mergeGeometries(l) : l[0], recette(mat)); m.castShadow = !SANS_OMBRE.includes(mat) && !this.sansOmbre.includes(g); m.receiveShadow = true; m.matrixAutoUpdate = false; if (m.castShadow) m.layers.enable(1); if (mat === 'verre') m.renderOrder = 12; m.geometry.computeBoundingSphere(); groupes[g].add(m); }
    this.lots.clear(); return groupes;
  }
}
/** étoffe, enseigne : matières partagées */
export { SANS_OMBRE };
