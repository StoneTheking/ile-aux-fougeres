/* Petites choses à faire ici et là : bancs, puits, vigie, canon, longue-vue d'Anselme, feu de camp. */
import * as THREE from 'three';
import { G, emettre } from '../noyau/etat.js';
import { E, presse, consommer, vibrer } from '../noyau/entrees.js';
import { clamp, amorti, lisse } from '../noyau/util.js';
import { hauteur } from '../monde/donnees.js';
import { niveauMer } from '../monde/mer.js';
import { U } from '../monde/glsl.js';
import { flamme } from '../monde/particules.js';
import { son } from '../noyau/son.js';
import { nombre, ajouter } from './inventaire.js';

export class Lieux {
  constructor(J) {
    this.J = J; const V = J.village, C = J.cap, P = V.poses, vis = J.visee, dans = (p, x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(p.M); this.fondu = 0;
    // bancs : s'asseoir et laisser filer les heures
    [...P.banc, ...J.decor.poses.banc].forEach((b, i) => { const dx = i === 0 ? 0.45 : 0, p = dans(b, dx, 0.5, 0); vis.ajouter({ p, r: 3, l: 0.6, texte: 'S’asseoir', cond: () => G.mode === 'marche' && !(i === 0 && J.habitants.l.barbe_grise.pose === 'assis' && false), faire: () => this.asseoir(dans(b, dx, 0, 0.12), b.cap) }); });
    const puits = P.puits?.[0] || P.puits_fleurs?.[0]; if (puits) vis.ajouter({ p: new THREE.Vector3(puits.x, puits.y + 0.9, puits.z), r: 3, l: 0.8, get texte() { return nombre('galet') ? 'Jeter un galet dans le puits' : 'Écouter le puits'; }, faire: () => this.puits() });
    const vg = P.vigie[0]; vis.ajouter({ p: () => v.copy(vg.rep.echelleBas).setY(vg.rep.echelleBas.y + 1.2), r: 3, l: 0.8, texte: 'Grimper à la vigie', cond: () => J.joueur.p.y < vg.rep.echelleHaut.y - 2, faire: () => this.passage(() => { const h = vg.rep.echelleHaut; J.joueur.placer(h.x, h.z, Math.atan2(-(140 - h.x), -(330 - h.z)), h.y); }) }); vis.ajouter({ p: () => v.copy(vg.rep.echelleHaut).setY(vg.rep.echelleHaut.y + 0.4), r: 2.6, l: 0.9, texte: 'Redescendre', cond: () => J.joueur.p.y > vg.rep.echelleHaut.y - 1.5 && J.joueur.site < -0.45, faire: () => this.passage(() => { const b = vg.rep.echelleBas, d = dans(vg, 0, 0, 3.6); J.joueur.placer(d.x, d.z, Math.atan2(-(b.x - d.x), -(b.z - d.z)) + Math.PI); }) });
    // échelle du ponton : remonter de l'eau
    const ec = V.quai.rep.echelle; vis.ajouter({ p: () => v.set(ec.x - 0.6, Math.max(0.3, J.joueur.p.y + 1.5), ec.z), r: 3.6, l: 1.1, texte: 'Grimper à l’échelle', cond: () => J.joueur.p.y < 0.4 && J.joueur.p.x > ec.x - 0.7, faire: () => this.passage(() => J.joueur.placer(ec.x - 1.7, ec.z, J.joueur.cap, V.quai.Y + 0.02)) });
    // canon tourné vers le large
    const ca = P.canon[0]; this.boulets = []; this.meche = 0; vis.ajouter({ p: dans(ca, 0, 0.75, -0.7), r: 3, l: 0.6, texte: 'Allumer la mèche', cond: () => this.meche <= 0, faire: () => { this.meche = 1.7; son.lanterne(true); this.J.habitants.l.balthazar.parle = 1.4; } }); this.ca = ca; this.bouche = dans(ca, 0, 0.95, 1.25); this.bm = new THREE.Mesh(new THREE.SphereGeometry(0.12, 14, 10), new THREE.MeshBasicMaterial({ color: 0x0c0e10 }));
    // lunette du professeur
    const te = C.telescope; vis.ajouter({ p: new THREE.Vector3(te.x, te.y + 1.35, te.z), r: 2.8, l: 0.7, texte: 'Regarder dans le télescope', faire: () => this.telescope(te) });
    this.feux = [P.feu[0], ...J.decor.poses.feu].map(f => { flamme(J.R.scene, f.x, f.y + 0.18, f.z, 0.85); return { x: f.x, y: f.y, z: f.z }; }); this.tf = 0; const ci = V.taverne.rep.fumee; this.fumees = [ci];
    vis.ajouter({ p: () => C.autel && v.set(C.autel.x, C.autel.y + 0.6, C.autel.z), r: 3, l: 0.8, texte: 'Poser la main sur la pierre', faire: () => this.pierre() });
  }
  passage(f) { this.fondu = 1; this.fF = f; son.bois(); }
  asseoir(p, cap) { G.mode = 'assis'; this.siege = p; this.capS = cap + Math.PI; this.kS = 0; this.c0 = this.J.R.cam.position.clone(); son.reception('bois', 0.4); this.J.joueur.v.set(0, 0, 0); this.J.mains.prendre('mains'); emettre('assis'); }
  puits() { if (nombre('galet')) { ajouter('galet', -1); son.lancer(); setTimeout(() => { son.plouf(0.35, 6); son.tonal({ f: 330, f1: 220, d: 1.2, v: 0.03, reverb: 1.2 }); }, 1350); } else { son.goutte(0.8); setTimeout(() => son.goutte(0.5), 900); son.tonal({ f: 196, d: 1.8, a: 0.4, v: 0.03, reverb: 1.2 }); } }
  pierre() { const nb = G.sauvegarde.vers.length; [0, 7, 12, 14, 19, 24, 26, 31, 36].slice(0, Math.max(1, nb)).forEach((k, i) => son.tonal({ t: i * 0.22, f: 174.6 * 2 ** (k / 12), d: 2.4, a: 0.25, v: 0.05, type: 'triangle', reverb: 1 })); vibrer(0.4, 600); const a = this.J.cap.autel; for (let i = 0; i < 9 + nb * 3; i++) this.J.part.ajouter(a.x + (Math.random() - 0.5) * 1.6, a.y + 0.7, a.z + (Math.random() - 0.5) * 1.6, 0, 0.3 + Math.random() * 0.5, 0, 2.6, 0.03, 0.01, [0.6, 1.5, 0.5], 0.9, { f: 0, vent: 0.2 }); emettre('pierre', nb); }
  telescope(te) { G.mode = 'telescope'; const J = this.J; this.te = new THREE.Vector3(te.x, te.y + 1.75, te.z); this.fovT = 14; J.joueur.site = Math.max(0.16, J.joueur.site); if (G.heure > 19.5 || G.heure < 5) { const l = U.uDirLune.value; if (l && l.y > 0.08) { J.joueur.cap = Math.atan2(-l.x, -l.z); J.joueur.site = Math.asin(Math.min(0.95, l.y)); } else J.joueur.site = 0.5; } son.ouvrir(); J.mains.cacher = true; }
  maj(dt) {
    const J = this.J, cam = J.R.cam, u = J.R.uFin;
    if (this.fondu > 0) { const a = this.fondu; this.fondu = Math.max(0, a - dt * 1.7); if (a > 0.5 && this.fondu <= 0.5) { this.fF(); J.nature.invalider(); } u.noir.value = 1 - Math.abs(this.fondu * 2 - 1); if (!this.fondu) u.noir.value = 0; }
    // mèche, coup, boulet
    if (this.meche > 0) { this.meche -= dt; const p = v.set(0, 1.02, -0.75).applyMatrix4(this.ca.M); J.part.ajouter(p.x, p.y, p.z, (Math.random() - 0.5) * 1.6, 1.4 * Math.random(), (Math.random() - 0.5) * 1.6, 0.35, 0.02, 0.005, [3, 1.8, 0.6], 1, { g: 5 }); if (this.meche <= 0) { const b = this.bouche, d = new THREE.Vector3(Math.sin(this.ca.cap), 0.36, Math.cos(this.ca.cap)).normalize(), di = b.distanceTo(cam.position); son.tonal({ f: 92, f1: 28, d: 0.9, v: 0.75 / (1 + di * 0.03), type: 'triangle', reverb: 0.7 }); son.brut({ d: 0.8, f: 620, f1: 90, v: 0.9 / (1 + di * 0.03), brun: true, reverb: 0.8 }); vibrer(1, 380); J.joueur.choc = 0.5; for (let i = 0; i < 26; i++) J.part.ajouter(b.x, b.y, b.z, d.x * (3 + Math.random() * 9) + (Math.random() - 0.5) * 2, d.y * 6 * Math.random() + 0.3, d.z * (3 + Math.random() * 9) + (Math.random() - 0.5) * 2, 1.6 + Math.random() * 1.6, 0.25, 1.6, [0.75, 0.75, 0.78], 0.42, { f: 0, frein: 2.2, vent: 0.9 }); const m = this.bm.clone(); m.position.copy(b); J.R.scene.add(m); this.boulets.push({ m, v: d.multiplyScalar(58), t: 0 }); } }
    this.boulets = this.boulets.filter(b => { b.t += dt; b.v.y -= 11 * dt; b.m.position.addScaledVector(b.v, dt); const p = b.m.position, n = niveauMer(p.x, p.z), h = hauteur(p.x, p.z); if (p.y < Math.max(n, h)) { if (h < n) { J.part.eclabousser(p.x, n, p.z, 4); setTimeout(() => son.plouf(1.5, p.distanceTo(cam.position) * 0.4), p.distanceTo(cam.position) * 2.9); } J.R.scene.remove(b.m); return false; } return b.t < 12; });
    this.tf -= dt; if (this.tf < 0) { this.tf = 0.5; for (const f of this.fumees) if (Math.hypot(f.x - cam.position.x, f.z - cam.position.z) < 150) J.part.fumee(f.x, f.y, f.z, 1); for (const f of this.feux) if (Math.hypot(f.x - cam.position.x, f.z - cam.position.z) < 60) { J.part.fumee(f.x, f.y + 1.4, f.z, 0.6); J.part.ajouter(f.x, f.y + 0.5, f.z, (Math.random() - 0.5) * 0.6, 1.6 + Math.random(), (Math.random() - 0.5) * 0.6, 1.6, 0.018, 0.004, [3.2, 1.3, 0.3], 1, { vent: 0.7, frein: 0.4 }); } }
    if (G.mode === 'assis') { const j = J.joueur, S = this.siege; this.kS = Math.min(1, this.kS + dt / 0.7); const k = lisse(0, 1, this.kS); if (this.kS < 0.9) { j.cap = j.cap + Math.atan2(Math.sin(this.capS - j.cap), Math.cos(this.capS - j.cap)) * Math.min(1, dt * 7); } j.regarder(dt); G.vitesseTemps = amorti(G.vitesseTemps, 26, 0.7, dt); cam.position.lerpVectors(this.c0, v.set(S.x, S.y + 1.18, S.z), k); cam.rotation.set(j.site + 0.004 * Math.sin(G.t), j.cap, 0, 'YXZ'); if (this.kS >= 1 && (presse('agir') || Math.hypot(E.x, E.y) > 0.5 || presse('sauter'))) { consommer('agir'); consommer('sauter'); G.mode = 'marche'; const c = this.capS; j.placer(S.x - Math.sin(c) * 0.75, S.z - Math.cos(c) * 0.75, j.cap); } } else G.vitesseTemps = amorti(G.vitesseTemps, 1, 3, dt);
    if (G.mode === 'telescope') { const j = J.joueur; this.fovT = clamp(this.fovT + (presse('suivant') ? 2 : 0) - (presse('precedent') ? 2 : 0) - E.y * dt * 9, 3.5, 20); j.regarder(dt, this.fovT / 60); cam.position.copy(this.te); cam.rotation.set(j.site, j.cap, 0, 'YXZ'); u.lunette.value = amorti(u.lunette.value, 1, 14, dt); if (presse('agir') || presse('annuler') || Math.abs(E.x) > 0.6) { consommer('agir'); G.mode = 'marche'; J.mains.cacher = false; } } void U;
  }
}
const v = new THREE.Vector3();
