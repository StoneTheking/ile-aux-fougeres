/* Collisions : volumes simplifiés des constructions dans un arbre BVH, troncs en cylindres, terrain par sa carte. */
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { hauteur } from '../monde/donnees.js';

const geos = []; let bvh = null, geo = null; const surfaces = []; // plages de triangles → matière du sol pour les bruits de pas
export function ajouterSolide(g, matrice, surface = 'bois') { const c = new THREE.BufferGeometry(); c.setAttribute('position', g.attributes.position.clone()); c.setIndex(g.index.clone()); c.applyMatrix4(matrice); c.userData.surface = surface; geos.push(c); }
export function construireSolides() { if (!geos.length) return; let n = 0; for (const g of geos) { surfaces.push([n, n + g.index.count / 3, g.userData.surface]); n += g.index.count / 3; } geo = mergeGeometries(geos); const table = new Uint8Array(n); surfaces.forEach(([a, b, s]) => table.fill(['bois', 'roche', 'sable'].indexOf(s), a, b)); bvh = new MeshBVH(geo, { maxLeafTris: 6, indirect: true }); construireSolides.table = table; }

const rayon = new THREE.Ray(), bas = new THREE.Vector3(0, -1, 0), boite = new THREE.Box3(), seg = new THREE.Line3(), pt = new THREE.Vector3(), pc = new THREE.Vector3(), dir = new THREE.Vector3(), nt = new THREE.Vector3();
const NOMS = ['bois', 'roche', 'sable'];
/** hauteur du sol sous un point : terrain, plancher ou rocher ; `res.surface` nomme la matière construite, null sur le terrain */
export function solSous(x, y, z, res, extra) {
  let h = hauteur(x, z), s = null; if (bvh) { rayon.origin.set(x, y + 0.6, z); rayon.direction.copy(bas); const r = bvh.raycastFirst(rayon, THREE.DoubleSide); if (r && r.point.y > h) { h = r.point.y; s = NOMS[construireSolides.table[r.faceIndex]] || 'bois'; } }
  if (extra) { const e = extra(x, y, z); if (e > h) { h = e; s = 'roche'; } }
  if (res) { res.y = h; res.surface = s; } return h;
}
/** repousse une capsule verticale (pieds en p.y, hauteur haut, rayon r) hors des constructions ; ne touche pas à ce qui est franchissable (< marche) */
export function repousser(p, r, haut, marche, vit) {
  let touche = false; if (!bvh) return touche;
  for (let k = 0; k < 3; k++) {
    seg.start.set(p.x, p.y + marche + r, p.z); seg.end.set(p.x, p.y + Math.max(haut - r, marche + r + 0.01), p.z); boite.setFromPoints([seg.start, seg.end]).expandByScalar(r); let mieux = 0; dir.set(0, 0, 0);
    bvh.shapecast({ intersectsBounds: b => b.intersectsBox(boite), intersectsTriangle: t => { const d = t.closestPointToSegment(seg, pt, pc); if (d < r) { const e = r - d; nt.subVectors(pc, pt); if (d < 1e-5) { t.getNormal(nt); } else nt.divideScalar(d); if (Math.abs(nt.y) > 0.75) { if (nt.y < 0 && vit && vit.y > 0) vit.y = 0; return; } nt.y = 0; nt.normalize(); p.x += nt.x * e; p.z += nt.z * e; seg.start.x += nt.x * e; seg.start.z += nt.z * e; seg.end.x += nt.x * e; seg.end.z += nt.z * e; mieux++; if (vit) { const v = vit.x * nt.x + vit.z * nt.z; if (v < 0) { vit.x -= nt.x * v; vit.z -= nt.z * v; } } } } });
    if (!mieux) break; touche = true;
  }
  return touche;
}
/** premier obstacle construit le long d'un segment : distance ou null */
export function obstacle(o, d, max) { if (!bvh) return null; rayon.origin.copy(o); rayon.direction.copy(d); const r = bvh.raycastFirst(rayon, THREE.DoubleSide); return r && r.distance < max ? r : null; }
