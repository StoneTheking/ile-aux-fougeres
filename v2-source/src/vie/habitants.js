/* Où vivent les habitants, à quelle heure, et ce qu'ils y font. */
import * as THREE from 'three';
import { G } from '../noyau/etat.js';
import { hauteur } from '../monde/donnees.js';
import { Personne, chargerPersonnes } from './personne.js';
import { PAROLES, marquer } from './paroles.js';
import { corde } from '../noyau/son.js';
import { clamp } from '../noyau/util.js';

const NOMS = ['barbe_grise', 'lila', 'mado', 'firmin', 'nour', 'ulysse', 'anselme', 'balthazar'];
export class Habitants {
  async charger(avance) { await chargerPersonnes([...NOMS, 'passeur'], avance); }
  construire(scene, village, cap, mains) {
    this.l = {}; const T = village.taverne, TD = village.poses.taverne_dedans[0], dans = (p, x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(p.M), sol = (x, z) => new THREE.Vector3(x, hauteur(x, z), z), bancs = village.poses.banc, feu = village.poses.feu[0], q = village.quai, can = village.poses.canon[0], M = cap.maison, tr = cap.tremplin;
    const assis = (b, dx = 0) => { const p = dans(b, dx, 0, 0.02); return [p, b.cap, 'assis']; }, t = a => T.cap + a, vers = (p, o) => Math.atan2(o.x - p.x, o.z - p.z), autour = (r, a) => { const p = sol(feu.x + Math.sin(a) * r, feu.z + Math.cos(a) * r); return [p, vers(p, feu), 'debout']; };
    /* [heure de début, [position, cap, pose], …] */
    const po = (x, z, c, pose) => { const p = dans(M, x, 0, z); p.y = hauteur(p.x, p.z); return [p, M.cap + c, pose]; }, bout = q.rep.bout.clone();
    this.plan = {
      barbe_grise: [[6, assis(bancs[0], -0.2)], [20.5, [dans(T, 1.6, 0.42, 1.2), t(-2.6), 'chope']]],
      lila: [[6, [dans(q, 0.6, 1.55, 9), 2.2, 'debout']], [13, [sol(120.6, 226.4), -2.4, 'hanches']], [20, autour(2.3, 1.0)]],
      mado: [[0, [TD.rep.comptoir.clone(), t(0), 'essuie']]],
      firmin: [[6, [sol(115.2, 227.6), 0.6, 'banjo']], [17, [TD.rep.scene.clone(), t(-0.35), 'banjo']]],
      nour: [[4.5, [new THREE.Vector3(bout.x, 1.55, bout.z + 1.0), 0.1, 'peche']], [20.5, autour(2.4, 2.9)]],
      balthazar: [[6, [sol(can.x + 1.7, can.z - 0.6), 0.5, 'bras_croises']], [21, autour(2.3, -1.2)]],
      anselme: [[6, po(4.65, -0.55, Math.PI, 'bricole')], [20, [new THREE.Vector3(cap.telescope.x - 0.9, 0, cap.telescope.z + 0.5), 0.6, 'debout']]],
      ulysse: [[0, [dans(tr, 1.75, 0, -1.2), tr.cap + 0.35, 'debout']]],
    };
    for (const [n, l] of Object.entries(this.plan)) for (const e of l) { const p = e[1][0]; if (n === 'anselme' || n === 'ulysse') p.y = hauteur(p.x, p.z); }
    for (const n of NOMS) { const p = this.l[n] = new Personne(n, scene); p.sol = 0; this.poser(p, this.lieu(n)); Object.assign(p, { voix: PAROLES[n].voix }); }
    const bj = this.bj = mains.m.copie('banjo'); this.l.firmin.tient(bj, 'poitrine', [-0.02, -0.12, 0.20], [0, 0, -1.22]); bj.scale.setScalar(0.95); this.l.firmin.mainsPrises = true; this.l.nour.mainsPrises = true; const cn = new THREE.Group(); let par = cn; for (let k = 0; k < 7; k++) { const s = mains.m.copie('canne' + k); s.position.set(0, k === 0 ? 0 : k === 1 ? 0.38 : 0.3, 0); s.rotation.x = k ? 0.03 : 0; par.add(s); par = s; } this.canneNour = this.l.nour.tient(cn, 'mainD', [-0.03, -0.09, 0.05], [1.75, 0, 0.1]); this.tFir = 0; this.kFir = 0; this.f = new THREE.Frustum(); this.fm = new THREE.Matrix4();
  }
  lieu(n) { const l = this.plan[n]; let r = l[l.length - 1]; for (const e of l) if (G.heure >= e[0]) r = e; return r; }
  poser(p, e) { const [v, cap, pose] = e[1]; p.lieu = e; p.place(v.x, v.y, v.z, cap); p.capRepos = cap; p.pose = p.poseRepos = pose; if (p.nom === 'nour') this.canneNour && (this.canneNour.visible = pose === 'peche'); }
  maj(dt, joueur, cam, enDialogue) {
    this.f.setFromProjectionMatrix(this.fm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const j = joueur.p;
    for (const n of NOMS) {
      const p = this.l[n], d = p.pos.distanceTo(cam.position), e = this.lieu(n); if (p.scene) continue;
      if (p.partir > 0) { p.partir -= dt; p.allure = 1.5; const x = p.pos.x + Math.sin(p.cap) * 1.5 * dt, z = p.pos.z + Math.cos(p.cap) * 1.5 * dt; p.pos.set(x, hauteur(x, z), z); p.cible = null; p.pose = p.partir > 9 ? 'salue' : 'debout'; if (p.partir <= 0) { p.allure = 0; p.lieu = null; p.capRepos = p.cap; } p.maj(dt, cam); continue; }
      if (e !== p.lieu && enDialogue !== p) { p.sphere.center.copy(p.pos); p.sphere.center.y += 0.9; const d2 = e[1][0].distanceTo(cam.position); if ((d > 45 && d2 > 45) || (d > 9 && d2 > 9 && !this.f.intersectsSphere(p.sphere) && !this.f.intersectsSphere(new THREE.Sphere(e[1][0], 1.6)))) this.poser(p, e); }
      const pres = d < 6; p.cible = pres || enDialogue === p ? cam.position : null; if (enDialogue === p && p.pose !== 'assis' && p.pose !== 'peche') p.capVoulu = Math.atan2(cam.position.x - p.pos.x, cam.position.z - p.pos.z); else p.capVoulu = p.capRepos; p.maj(dt, cam);
    }
    // Firmin gratte quelques notes quand on passe
    const F = this.l.firmin, df = F.pos.distanceTo(cam.position); if (df < 20 && G.mode === 'marche' && !G.pause && !enDialogue && (this.tFir -= dt) < 0) { const m = [57, 64, 69, 72, 64, 69, 76, 72, 60, 67, 72, 76, 67, 72, 79, 76][this.kFir++ % 16]; const v = 0.13 * clamp(1 - df / 20, 0, 1) ** 1.5; if (Math.random() < 0.9) corde(m, { v, sec: 0.9, brillant: 0.7, reverb: 0.15 }); this.tFir = this.kFir % 32 === 0 ? 5 + Math.random() * 6 : 0.21; }
    void j;
  }
  /** Firmin prête ou reprend son instrument */
  banjoF(v) { this.bj.visible = v; }
  /** gens proches, pour ne pas les traverser */
  repousser(p) { for (const n of NOMS) { const q = this.l[n]; if (!q.visible) continue; const dx = p.x - q.pos.x, dz = p.z - q.pos.z, d = Math.hypot(dx, dz); if (d < 0.62 && d > 1e-3 && Math.abs(p.y - q.pos.y) < 1.8) { p.x += dx / d * (0.62 - d); p.z += dz / d * (0.62 - d); } } }
  noeud(n) { const f = PAROLES[n]; const r = f.noeud(); marquer(n); return r; }
}
export { NOMS };
