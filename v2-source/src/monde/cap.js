/* Phare et faisceau, maison d'Anselme, cercle de pierres, épave, tremplin de Caramel. */
import * as THREE from 'three';
import { G } from '../noyau/etat.js';
import { ile, hauteur, cote, pente } from './donnees.js';
import { U, COMMUN } from './glsl.js';
import { modele } from '../noyau/modeles.js';
import { Chantier } from './chantier.js';
import { matiereTexte } from './village.js';
import { textePeint, toile, POLICE } from '../noyau/dessin.js';

export class Cap {
  async charger(avance) { this.m = await modele('cap', avance); }
  construire(scene) {
    const C = new Chantier(this.m), L = ile.info.lieux; this.poses = C.poses;
    const [px, , pz] = L.phare, [mx, , mz] = L.maisonPhare; const cp = Math.atan2(mx - px, mz - pz) + 0.35; this.phare = C.poser('phare', px, hauteur(px, pz), pz, cp, { surface: 'roche', groupe: 'phare', dedans: true }); const cm = cp + 0.9; this.maison = C.poser('maison_anselme', mx, hauteur(mx, mz) - 0.02, mz, cm, { groupe: 'phare' });
    const loc = (p, x, z) => new THREE.Vector3(x, 0, z).applyMatrix4(p.M); const te = loc(this.maison, 5.4, 4.2); this.telescope = C.poser('telescope', te.x, hauteur(te.x, te.z), te.z, cm + 0.8, { groupe: 'phare' });
    // cercle de pierres : neuf menhirs, un autel
    const [cx, , cz] = L.cercle; for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2 + 0.2, r = 7.4 + 0.5 * Math.sin(i * 2.7), x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r; C.poser('menhir_' + (i * 2 % 3), x, hauteur(x, z) - 0.25, z, Math.atan2(cx - x, cz - z) + 0.12 * Math.sin(i * 5), { groupe: 'cercle', e: 0.85 + 0.12 * Math.sin(i * 3.1), roulis: 0.07 * Math.sin(i * 1.9), tangage: 0.05 * Math.cos(i * 2.3), surface: 'roche' }); } this.autel = C.poser('autel', cx, hauteur(cx, cz) - 0.05, cz, 0.5, { groupe: 'cercle', surface: 'roche' });
    const [ex, , ez] = L.epave; this.epave = C.poser('epave', ex, hauteur(ex, ez) - 0.9, ez, 0.7, { groupe: 'epave', roulis: 0.22, tangage: 0.12 });
    // tremplin : face à la mer, là où la falaise tombe
    const [fx, , fz] = L.falaise; let gx = cote(fx - 4, fz) - cote(fx + 4, fz), gz = cote(fx, fz - 4) - cote(fx, fz + 4); const n = Math.hypot(gx, gz); gx /= n; gz /= n; this.versMer = { x: gx, z: gz }; let d = 0; while (d < 60 && pente(fx + gx * d, fz + gz * d) < 0.7) d += 0.5; const tx = fx + gx * (d - 3.6), tz = fz + gz * (d - 3.6); this.tremplin = C.poser('tremplin', tx, hauteur(tx - gx * 1.5, tz - gz * 1.5), tz, Math.atan2(gx, gz), { groupe: 'tremplin' });
    this.groupes = C.finir(scene);
    // bannière et tableau des records de Caramel
    const plaque = (rep, w, h, carte, cap, dos) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), matiereTexte(carte)); m.position.copy(rep); m.rotation.y = cap; scene.add(m); if (dos) { const q = m.clone(); q.rotation.y += Math.PI; scene.add(q); } return m; };
    const T = this.tremplin; plaque(T.rep.banniere, 3.3, 0.72, toile(1024, 224, (x, w, h) => { x.fillStyle = '#e9dcba'; x.beginPath(); x.moveTo(0, 6); x.lineTo(w, 0); x.lineTo(w - 26, h / 2); x.lineTo(w, h); x.lineTo(0, h - 6); x.lineTo(26, h / 2); x.fill(); x.fillStyle = '#a63d30'; x.font = `700 118px ${POLICE}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('Caramel la Volante', w / 2, h / 2 + 6, w - 120); }), T.cap + Math.PI, true); this.cTableau = document.createElement('canvas'); this.cTableau.width = 512; this.cTableau.height = 320; this.tTableau = new THREE.CanvasTexture(this.cTableau); this.tTableau.colorSpace = THREE.SRGBColorSpace; plaque(T.rep.tableau, 1.4, 0.88, this.tTableau, T.cap - 0.5); this.majTableau(); 
    // optique, faisceaux, éolienne
    const len = this.lentille = this.m.copie('lentille'); len.position.copy(this.phare.rep.lentille); scene.add(len); this.helice = this.m.copie('helice'); this.helice.position.copy(this.maison.rep.eolienne); this.helice.rotation.order = 'YXZ'; scene.add(this.helice);
    const LF = 420, g = new THREE.CylinderGeometry(15, 0.55, LF, 28, 1, true); g.translate(0, LF / 2, 0); g.rotateX(Math.PI / 2); this.uF = { ...U, uForce: { value: 0 } };
    const mf = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: this.uF, vertexShader: 'varying vec3 vL; varying vec3 vP; varying vec3 vN; void main(){ vL = position; vN = normalize(mat3(modelMatrix) * normal); vec4 p = modelMatrix * vec4(position, 1.); vP = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }', fragmentShader: COMMUN + `uniform float uForce; varying vec3 vL; varying vec3 vP; varying vec3 vN; void main(){ float l = vL.z / ${LF.toFixed(1)}; vec3 v = normalize(cameraPosition - vP); float f = pow(abs(dot(v, normalize(vN))), 2.2); float n = .75 + .5 * texture2D(uBruit, vP.xz * .006 + uVentPos * .002).r; float a = uForce * f * n * pow(1. - l, 1.6) * (.30 + .9 * exp(-l * 9.)); gl_FragColor = vec4(vec3(1., .86, .58) * a, 1.); }` });
    this.faisceau = new THREE.Group(); for (const s of [0, Math.PI]) { const m = new THREE.Mesh(g, mf); m.rotation.y = s; m.frustumCulled = false; m.renderOrder = 14; this.faisceau.add(m); } this.faisceau.position.copy(len.position); scene.add(this.faisceau);
  }
  majTableau() { const x = this.cTableau.getContext('2d'), w = 512, h = 320, r = G.sauvegarde.records.tortue || []; x.fillStyle = '#26352f'; x.fillRect(0, 0, w, h); x.fillStyle = '#f0e6c8'; x.textAlign = 'center'; x.font = `700 44px ${POLICE}`; x.fillText('Meilleurs vols', w / 2, 56); x.font = `36px ${POLICE}`; for (let i = 0; i < 3; i++) x.fillText(`${i + 1}.  ${r[i] ? Math.round(r[i]) + ' m' : '…'}`, w / 2, 132 + i * 62); this.tTableau.needsUpdate = true; }
  maj(dt) {
    const a = this.lentille.rotation.y += dt * Math.PI * 2 / 16; this.faisceau.rotation.y = a; const f = this.uF.uForce.value = Math.min(1, U.uNuit.value * 1.5); this.faisceau.visible = f > 0.01;
    this.helice.rotation.y = Math.atan2(-G.vent.x, -G.vent.z); this.helice.rotation.z += dt * (0.6 + 5 * G.vent.force);
  }
}
