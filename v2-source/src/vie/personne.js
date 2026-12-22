/* Un habitant : squelette animé par poses mêlées, respiration, regard, clignement, parole. */
import * as THREE from 'three';
import { modele } from '../noyau/modeles.js';
import { amorti, amortiAngle, ecartAngle, clamp, lisse } from '../noyau/util.js';

const OS = ['bassin', 'torse', 'poitrine', 'cou', 'tete', 'machoire', 'brasG', 'avantG', 'mainG', 'brasD', 'avantD', 'mainD', 'cuisseG', 'tibiaG', 'piedG', 'cuisseD', 'tibiaD', 'piedD'];
/* Chaque pose écrit des angles [x, y, z] par os ; b : descente du bassin. G = gauche (+x), avancer un membre = x négatif. */
const s = Math.sin, c = Math.cos;
const POSES = {
  debout: (t, p) => ({ brasG: [0.04 + 0.02 * s(t * 0.9), 0, -0.24], brasD: [0.04 + 0.02 * s(t * 0.9 + 1), 0, 0.24], avantG: [-0.28, 0, 0], avantD: [-0.28, 0, 0], bassin: [0, 0.05 * s(t * 0.31 + p), 0.025 * s(t * 0.43 + p)], torse: [0, 0, -0.02 * s(t * 0.43 + p)], cuisseG: [-0.04, 0.12, 0.03], cuisseD: [-0.04, -0.12, -0.03], tibiaG: [0.06, 0, 0], tibiaD: [0.06, 0, 0] }),
  hanches: (t, p) => ({ ...POSES.debout(t, p), brasG: [0.42, 0, 0.42], brasD: [0.42, 0, -0.42], avantG: [-0.6, 0.9, -1.5], avantD: [-0.6, -0.9, 1.5], mainG: [0, 0, -0.3], mainD: [0, 0, 0.3] }),
  bras_croises: (t, p) => ({ ...POSES.debout(t, p), brasG: [-0.62, 0.2, -0.1], brasD: [-0.55, -0.2, 0.1], avantG: [-0.9, -0.5, -1.35], avantD: [-0.75, 0.5, 1.35] }),
  assis: (t, p) => ({ b: 0.47, cuisseG: [-1.48, 0.18, 0.05], cuisseD: [-1.48, -0.18, -0.05], tibiaG: [1.42, 0, 0], tibiaD: [1.38, 0, 0], brasG: [-0.42, 0, -0.16], brasD: [-0.42, 0, 0.16], avantG: [-0.75, 0, -0.2], avantD: [-0.75, 0, 0.2], torse: [0.05 + 0.01 * s(t), 0, 0], bassin: [0, 0, 0] }),
  chope: (t, p) => { const k = lisse(0.72, 0.86, (t * 0.07 + p) % 1) * lisse(1, 0.95, (t * 0.07 + p) % 1); return { ...POSES.debout(t, p), brasD: [-0.5 - 0.75 * k, -0.1, 0.18 - 0.1 * k], avantD: [-1.15 - 0.75 * k, 0, 0.35 * k], mainD: [0.1, 0, 0], tete: [-0.16 * k, 0, 0] }; },
  essuie: (t, p) => ({ ...POSES.debout(t, p), brasG: [-0.55, 0, -0.12], brasD: [-0.62, 0, 0.12], avantG: [-1.05, -0.5, -0.5], avantD: [-1.0 + 0.10 * c(t * 4), 0.55 + 0.12 * s(t * 4), 0.5], torse: [0.05, 0.02 * s(t * 4), 0], tete: [0.12, 0, 0] }),
  banjo: (t, p) => ({ ...POSES.debout(t, p), brasG: [-0.45, 0.1, 0.18], avantG: [-1.35, 0.35 + 0.06 * s(t * 2.2), -0.35], brasD: [-0.12, 0, 0.1], avantD: [-1.45, 0.75, 0.55 + 0.1 * s(t * 9)], mainD: [0.35 * s(t * 9), 0, 0.2], torse: [0.03 * s(t * 4.5), 0.05 * s(t * 2.2), 0], tete: [0.05 * s(t * 4.5), 0, 0.05 * s(t * 2.2)], bassin: [0, 0.06 * s(t * 2.2), 0.03 * s(t * 2.2)] }),
  peche: (t, p) => ({ ...POSES.assis(t, p), b: 0.86, cuisseG: [-1.35, 0.2, 0.1], cuisseD: [-1.3, -0.2, -0.1], tibiaG: [1.15 + 0.12 * s(t * 0.8), 0, 0], tibiaD: [1.12 + 0.12 * s(t * 0.8 + 1.4), 0, 0], brasG: [-0.6, 0, -0.1], brasD: [-0.5, 0, 0.1], avantG: [-0.75, -0.4, -0.3], avantD: [-0.75, 0.2, 0.2] }),
  bricole: (t, p) => ({ ...POSES.debout(t, p), torse: [0.22, 0, 0], poitrine: [0.12, 0.05 * s(t * 1.3), 0], tete: [0.18, 0.08 * s(t * 0.7), 0], brasG: [-0.6, 0, -0.1], brasD: [-0.7 + 0.08 * s(t * 5), 0, 0.12], avantG: [-0.9, -0.3, -0.25], avantD: [-0.85 + 0.16 * s(t * 5), 0.3, 0.3], mainD: [0.25 * s(t * 5), 0, 0] }),
  barre: (t, p) => ({ ...POSES.assis(t, p), b: 0.50, brasD: [-0.35, 0, -0.35], avantD: [-0.65, 0, 0.1], brasG: [-0.3, 0, -0.1], avantG: [-0.9, 0, -0.3] }),
  salue: (t, p) => ({ ...POSES.debout(t, p), brasD: [-0.3, 0, -2.15], avantD: [-0.3, 0, -0.45 + 0.38 * s(t * 9)], mainD: [0, 0, 0.18 * s(t * 9)], torse: [0, 0, 0.05] }),
  lance: (t, p) => { const k = clamp(t, 0, 1), arme = lisse(0, 0.45, k) * (1 - lisse(0.5, 0.68, k)), jet = lisse(0.5, 0.68, k) * (1 - lisse(0.78, 1, k)); return { ...POSES.debout(t, p), brasD: [0.6 * arme - 1.5 * jet, 0, -0.5 * arme], avantD: [-1.8 * arme - 0.2, 0, 0], torse: [-0.06 * arme + 0.16 * jet, -0.3 * arme + 0.3 * jet, 0] }; },
  accroupi: (t, p) => ({ b: 0.44, torse: [0.24, 0, 0], poitrine: [0.1, 0, 0], tete: [-0.24, 0, 0], cuisseG: [-1.65, 0.3, 0.1], cuisseD: [-0.95, -0.2, 0], tibiaG: [2.0, 0, 0], tibiaD: [2.15, 0, 0], piedG: [-0.35, 0, 0], piedD: [0.35, 0, 0], brasG: [-0.75, 0, -0.1], brasD: [-0.55, 0, 0.1], avantG: [-0.6, 0, -0.35], avantD: [-0.75, 0, 0.35] }),
};
export const modelesPersonnes = {};
export async function chargerPersonnes(noms, avance) { await Promise.all(noms.map(async n => { modelesPersonnes[n] = await modele('p_' + n, avance); })); }
const tmp = new THREE.Vector3();
export class Personne {
  constructor(nom, scene, pose = 'debout') {
    const m = modelesPersonnes[nom]; this.nom = nom; this.racine = m.scene; this.par = m.par; const r = m.par[nom]; this.taille = r?.userData.taille || 1; this.racine.scale.setScalar(this.taille); scene.add(this.racine);
    this.os = {}; for (const n of OS) { const o = m.par[n]; o.rotation.order = 'YXZ'; this.os[n] = o; o.userData.repos = o.position.clone(); } this.pau = m.par.paupieres; this.a = {}; for (const n of OS) this.a[n] = [0, 0, 0]; this.b = 0;
    this.racine.traverse(o => { if (o.isMesh) o.frustumCulled = false; }); this.sphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.25);
    this.pose = pose; this.t = Math.random() * 60; this.ph = Math.random() * 6; this.cligne = 1 + Math.random() * 3; this.regard = { x: 0, y: 0 }; this.cible = null; this.parle = 0; this.marche = 0; this.pas = 0; this.cap = 0; this.capVoulu = 0; this.yeux = 0; this.maxRegard = 1.15; this.vif = 6; this.geste = 0; this.visible = true;
  }
  place(x, y, z, cap) { this.racine.position.set(x, y, z); this.cap = this.capVoulu = cap; this.racine.rotation.y = cap; return this; }
  get pos() { return this.racine.position; }
  /** accroche un objet à un os */
  tient(objet, os, p = [0, 0, 0], r = [0, 0, 0]) { objet.position.set(...p); objet.rotation.set(...r); this.os[os].add(objet); return objet; }
  tete(cible = new THREE.Vector3()) { return this.os.tete.getWorldPosition(cible); }
  maj(dt, cam) {
    const d = cam ? this.pos.distanceTo(cam.position) : 0; this.racine.visible = this.visible && d < 170; if (!this.racine.visible) return; this.t += dt; if (d > 60 && (this.saute = !this.saute)) return; // au loin, une image sur deux
    const t = this.tPose ?? this.t, P = (POSES[this.pose] || POSES.debout)(t, this.ph), k = this.vif; this.marche = amorti(this.marche, this.allure ? 1 : 0, 7, dt); const m = this.marche; if (this.allure) this.pas += dt * this.allure * 2.15 / this.taille;
    const w = this.pas, S = s(w), C = c(w), M = m > 0.01 ? { cuisseG: [-0.52 * S, 0.04, 0], cuisseD: [0.52 * S, -0.04, 0], tibiaG: [0.12 + 0.75 * Math.max(0, C), 0, 0], tibiaD: [0.12 + 0.75 * Math.max(0, -C), 0, 0], piedG: [0.18 * S, 0, 0], piedD: [-0.18 * S, 0, 0], brasG: [0.42 * S, 0, -0.2], brasD: [-0.42 * S, 0, 0.2], avantG: [-0.45 - 0.2 * Math.max(0, -S), 0, 0], avantD: [-0.45 - 0.2 * Math.max(0, S), 0, 0], bassin: [0, -0.09 * S, 0.03 * C], torse: [0.05, 0.12 * S, -0.03 * C] } : null;
    const Z = [0, 0, 0]; for (const n of OS) { const a = this.a[n], v = P[n] || Z, q = M ? M[n] || Z : Z; for (let i = 0; i < 3; i++) { const but = M ? v[i] * (1 - m) + q[i] * m : v[i]; a[i] = this.direct ? but : amorti(a[i], but, k, dt); } }
    this.b = this.direct ? P.b || 0 : amorti(this.b, (P.b || 0) * (1 - m) - 0.012 * m * Math.abs(C), k, dt);
    // corps tourné vers son cap, tête vers sa cible
    this.cap = amortiAngle(this.cap, this.capVoulu, 5, dt); this.racine.rotation.y = this.cap; let rx = 0, ry = 0; const cib = this.cible; if (cib) { this.tete(tmp); const dx = cib.x - tmp.x, dy = cib.y - tmp.y - 0.08, dz = cib.z - tmp.z; ry = ecartAngle(Math.atan2(dx, dz), this.cap + (this.capPorteur || 0)); if (Math.abs(ry) < 2.1) { ry = clamp(ry, -this.maxRegard, this.maxRegard); rx = -clamp(Math.atan2(dy, Math.hypot(dx, dz)), -0.6, 0.6); } else ry = 0; } else { ry = 0.28 * s(this.t * 0.23 + this.ph) * s(this.t * 0.11); rx = 0.05 * s(this.t * 0.31 + this.ph * 2); }
    this.regard.x = amorti(this.regard.x, rx, 5, dt); this.regard.y = amorti(this.regard.y, ry, 5, dt); const res = s(this.t * 1.55 + this.ph), pa = this.parle = Math.max(0, this.parle - dt), voix = pa > 0 ? 1 : 0; this.geste = amorti(this.geste, voix, 5, dt); const g = this.geste, tp = this.t;
    for (const n of OS) { const a = this.a[n]; this.os[n].rotation.set(a[0], a[1], a[2]); }
    const O = this.os; O.poitrine.rotation.x += 0.018 * res; O.poitrine.scale.setScalar(1 + 0.008 * res); O.brasG.rotation.z += 0.014 * res; O.brasD.rotation.z -= 0.014 * res; O.cou.rotation.y += this.regard.y * 0.38; O.tete.rotation.y += this.regard.y * 0.55; O.poitrine.rotation.y += this.regard.y * 0.07; O.cou.rotation.x += this.regard.x * 0.35; O.tete.rotation.x += this.regard.x * 0.65 + g * 0.05 * s(tp * 4.1); O.tete.rotation.z += g * 0.05 * s(tp * 2.7);
    if (!this.mainsPrises) { O.brasD.rotation.x -= g * (0.38 + 0.12 * s(tp * 3.1)); O.avantD.rotation.x -= g * (0.65 + 0.25 * s(tp * 3.7 + 1)); O.avantD.rotation.y += g * 0.3 * s(tp * 2.3); O.brasG.rotation.x -= g * 0.12 * (1 + s(tp * 2.6 + 2)); O.avantG.rotation.x -= g * 0.22 * (1 + s(tp * 2.9)); }
    O.machoire.rotation.x = g * (0.10 + 0.13 * s(tp * 17) * s(tp * 7.3 + 1)); O.bassin.position.y = O.bassin.userData.repos.y - this.b;
    // clignement
    this.cligne -= dt; if (this.cligne < -0.16) this.cligne = 1.6 + Math.random() * 3.6; const f = this.cligne < 0 ? s(clamp(-this.cligne / 0.16, 0, 1) * Math.PI) : 0; this.pau.rotation.x = this.ferme ? 0 : -1.42 + 1.42 * f;
  }
}
