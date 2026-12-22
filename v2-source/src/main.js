/* L'Île aux Fougères : mise en place, boucle, passage d'un mode à l'autre. */
import * as THREE from 'three';
import { G, charger, sauver, ecouter, emettre } from './noyau/etat.js';
import { E, installer, lire, finir, presse, tenu, relache, consommer, demanderVerrou, simuler } from './noyau/entrees.js';
import { eveiller, regler, suspendre, majAmbiance, son, S } from './noyau/son.js';
import { Rendu } from './noyau/rendu.js';
import { modele } from './noyau/modeles.js';
import { construireSolides, obstacle } from './noyau/solides.js';
import { clamp, lisse, amorti } from './noyau/util.js';
import { chargerIle, ile, hauteur, cote, biome } from './monde/donnees.js';
import { U } from './monde/glsl.js';
import { Terrain, OmbreRelief } from './monde/terrain.js';
import { Ciel } from './monde/ciel.js';
import { Mer, niveauMer, ressac } from './monde/mer.js';
import { Nature } from './monde/nature.js';
import { Herbe } from './monde/herbe.js';
import { Village } from './monde/village.js';
import { Cap } from './monde/cap.js';
import { Decor } from './monde/decor.js';
import { Particules, Air } from './monde/particules.js';
import { Recif } from './monde/recif.js';
import { majLampes } from './monde/lampes.js';
import { Faune } from './vie/faune.js';
import { Habitants, NOMS } from './vie/habitants.js';
import { PAROLES, CHANSONS_ } from './vie/paroles.js';
import { Joueur } from './jeu/joueur.js';
import { Mains } from './jeu/mains.js';
import { Visee, Lances, Pelle } from './jeu/gestes.js';
import { Barque } from './jeu/barque.js';
import { Peche } from './jeu/peche.js';
import { Plongee } from './jeu/plongee.js';
import { Tortue } from './jeu/tortue.js';
import { Banjo } from './jeu/banjo.js';
import { Arrivee } from './jeu/arrivee.js';
import { Lieux } from './jeu/lieux.js';
import { OBJETS, nombre } from './jeu/inventaire.js';
import { UI } from './ui/ui.js';

const essai = new URLSearchParams(location.search).has('essai'), v1 = new THREE.Vector3();
class Jeu {
  async demarrer() {
    charger(); const ui = this.ui = new UI(); let fait = 0; const total = 25, avance = () => { fait++; ui.charge(Math.min(1, fait / total)); };
    if (!window.DecompressionStream || !document.createElement('canvas').getContext('webgl2')) { ui.charge(0, 'Ce navigateur ne sait pas afficher le jeu. Une version récente de Chrome, Edge, Firefox ou Safari, avec l’accélération graphique activée, devrait suffire.'); return; }
    const polices = Promise.all(['700 40px "Fraunces Variable"', '500 20px "Alegreya Sans"', '700 20px "Alegreya Sans"'].map(f => document.fonts.load(f, 'Éàœ’A'))).catch(() => {});
    const R = this.R = new Rendu(document.getElementById('vue')); await Promise.all([chargerIle(avance), polices]); const T = ile.tex; Object.entries({ uRelief: T.relief, uBiome: T.biome, uCote: T.cote, uBruit: T.bruit, uSolTex: T.sol, uObjetTex: T.objet, uEauTex: T.eau, uEcume: T.ecume, uNuages: T.nuages, uFeuillage: T.feuillage, uCumulus: T.cumulus }).forEach(([k, t]) => { U[k].value = t; });
    this.nature = new Nature(); this.village = new Village(); this.cap = new Cap(); this.decor = new Decor(); this.recif = new Recif(); this.faune = new Faune(); this.habitants = new Habitants(); this.tortue = new Tortue(); this.mains = new Mains(R); await Promise.all([this.nature.charger(avance), this.village.charger(avance), this.cap.charger(avance), this.decor.charger(avance), this.recif.charger(avance), this.faune.charger(avance), this.habitants.charger(avance), this.tortue.charger(avance), modele('objets', avance)]);
    this.ombre = new OmbreRelief(); this.ciel = new Ciel(R.scene); this.terrain = new Terrain(R.scene); this.mer = new Mer(R.scene); this.nature.construire(R.scene, R.gl); this.village.construire(R.scene); this.cap.construire(R.scene); this.decor.construire(R.scene, this.village); construireSolides(); this.part = new Particules(R.scene); this.air = new Air(R.scene); await this.mains.charger(avance, this.nature.mm);
    this.faune.construire(R.scene, this.decor, this.village); this.recif.construire(R.scene, this.faune, this.nature); this.habitants.construire(R.scene, this.village, this.cap, this.mains); this.joueur = new Joueur(this.nature, this.part); this.lances = new Lances(this); this.visee = new Visee(this); this.pelle = new Pelle(this); this.barque = new Barque(this); this.peche = new Peche(this); this.plongee = new Plongee(this); this.tortue.construire(this); this.banjo = new Banjo(this); this.arrivee = new Arrivee(this); this.lieux = new Lieux(this); this.joueur.pousse = p => this.habitants.repousser(p);
    ui.photographier(R, this.mains); ui.chansons = () => CHANSONS_; this.herbe = new Herbe(R.scene, 0.7); this.appliquerQualite(); R.surQualite = q => this.appliquerQualite(q); this.brancher(); installer(R.gl.domElement);
    this.fov = G.reglages.champ; this.enBarque = false; this.titre(); if (!essai) { let av = performance.now(); const tour = t => { requestAnimationFrame(tour); const dt = clamp((t - av) / 1000, 0.001, 0.25); av = t; this.image(dt); }; this.pas(0.016); this.rendre(true); requestAnimationFrame(tour); } else { this.pas(0.016); this.rendre(true); } ui.charge(null); window.pret = true;
  }
  appliquerQualite(q) { const v = q || (G.reglages.qualite === 'auto' ? this.autoQ || 'moyenne' : G.reglages.qualite); if (q) this.autoQ = q; this.R.qualite(v, this.ciel); this.mer.qualite?.(this.R.q); this.nature.echelle = this.R.q.veg; this.herbe.regler(this.R.q.herbe); this.nature.invalider(); }
  brancher() {
    const pauser = () => { if (!G.pause && G.mode !== 'accueil' && !this.arrivee.on) this.pauser(); }; ecouter('verrouPerdu', pauser); ecouter('veille', pauser); ecouter('passer', () => { if (this.arrivee.on) { this.arrivee.finir(true); demanderVerrou(); } }); ecouter('reglage', k => { if (k === 'qualite' || k === 'ombres') { this.autoQ = null; this.appliquerQualite(); } }); for (const e of ['pointerdown', 'keydown']) addEventListener(e, eveiller, { passive: true }); addEventListener('gamepadconnected', () => { E.dernier = 'manette'; });
    this.actions = { continuer: () => this.jouer(), arrivee: () => { G.pause = false; suspendre(false); this.ui.fermerAccueil(); this.quitterModes(); this.arrivee.commencer(); demanderVerrou(); }, titre: () => { this.quitterModes(); this.titre(); }, reprendre: () => { G.pause = false; suspendre(false); if (!this.arrivee.on) demanderVerrou(); } };
    // conversations
    for (const n of NOMS) this.visee.ajouter({ p: () => { const q = this.habitants.l[n]; if (q.scene || q.partir > 0) return null; if (q.pos.distanceToSquared(this.joueur.p) < 25) { v3.copy(q.pos).setY(q.pos.y + 1.2).sub(this.R.cam.position); const d = v3.length(); if (obstacle(this.R.cam.position, v3.divideScalar(d), d - 0.9)) return null; } return v2.copy(q.pos).setY(q.pos.y + (q.pose === 'assis' ? 0.85 : q.pose === 'accroupi' ? 0.7 : 1.35)); }, r: 3.8, l: 0.75, texte: ('Parler à ' + PAROLES[n].nom).replace(/à professeur/i, 'au professeur'), faire: () => this.parler(n) });
    this.visee.ajouter({ p: () => this.tortue.tete(), r: 3.6, l: 0.6, texte: 'Lancer Caramel', cond: () => G.mode === 'marche', faire: () => this.tortue.commencer() });
    this.visee.ajouter({ p: () => { const b = this.barque; return v3.set(b.x, b.y + 0.4, b.z); }, r: 6, l: 1.5, texte: 'Monter à bord', cond: () => Math.hypot(this.joueur.p.x - this.barque.x, this.joueur.p.z - this.barque.z) < 5.2, faire: () => this.barque.embarquer() });
  }
  parler(n) { const p = this.habitants.l[n]; G.mode = 'dialogue'; this.qui = p; this.mains.prendre(this.mains.voulu === 'canne' ? 'mains' : this.mains.voulu); this.joueur.v.set(0, 0, 0); son.choisir(); this.ui.parler({ nom: PAROLES[n].nom, voix: PAROLES[n].voix, p }, this.habitants.noeud(n), () => { this.qui = null; G.mode = 'marche'; if (G.chanson) { const c = G.chanson; G.chanson = null; this.banjo.commencer(c); } if (G.lancerTortue) { G.lancerTortue = false; this.tortue.commencer(); } }); }
  lireVers(k) { G.mode = 'vers'; this.tV = 0; son.papier(); this.ui.montrerVers(k); }
  quitterModes() { this.R.uFin.noir.value = this.R.uFin.bleu.value = this.R.uFin.flou.value = this.R.uFin.paup.value = this.R.uFin.hublot.value = this.R.uFin.lunette.value = 0; if (this.arrivee.on) this.arrivee.finir(true); if (this.tortue.phase) this.tortue.finir(); if (this.banjo.phase) this.banjo.finir(); this.peche.ranger(); this.ui.cacherVers(); this.ui.toile(false); this.ui.etatVoile(null); this.ui.invite(null); if (this.plongee.phase || G.mode === 'barque') { this.plongee.phase = null; this.plongee.tuyau.visible = false; this.barque.rentrer(); const b = this.village.quai.rep.bout; this.joueur.placer(b.x, b.z, 0, 1.6); } this.mains.special = null; this.mains.cacher = false; G.mode = 'marche'; }
  titre() { G.mode = 'accueil'; G.pause = false; this.tT = 0; G.heure = 17.35; G.vitesseTemps = 0.25; this.ui.ouvrirAccueil(this.actions); this.joueur.placer(-186, 322, 0); this.nature.invalider(); }
  jouer() { this.ui.fermerAccueil(); this.R.uFin.noir.value = 0; G.mode = 'marche'; G.heure = 8.2; const A = ile.info.lieux.arrivee, V = ile.info.lieux.village; let x = A[0], z = A[2]; while (hauteur(x, z) < 1) z -= 0.5; const s = G.sauvegarde.place; if (s && hauteur(s[0], s[1]) > 0.2) { this.joueur.placer(s[0], s[1], s[2]); G.heure = s[3]; } else this.joueur.placer(x, z, Math.atan2(-(V[0] - x), -(V[2] - z))); this.nature.invalider(); demanderVerrou(); }
  pauser() { G.pause = true; suspendre(true); G.voulu = true; document.exitPointerLock?.(); this.ui.ouvrirPause(); this.garder(); }
  garder() { const j = this.joueur; if (G.mode === 'marche' && !j.nage && j.auSol && !j.sol.surface) { G.sauvegarde.place = [j.p.x, j.p.z, j.cap, G.heure].map(v => Math.round(v * 100) / 100); sauver(); } }
  /* ---------------------------------------------------------------- une image */
  image(dtR) { const dt = Math.min(dtR, 0.05); lire(dt); G.horloge = (G.horloge || 0) + dt; if (G.pause || G.mode === 'accueil') this.ui.majMenu(); if (!G.pause) this.pas(dt); this.rendre(); this.R.surveiller(dtR, this.ciel); finir(); }
  pas(dt) {
    const R = this.R, cam = R.cam, j = this.joueur, m = G.mode, ui = this.ui, M = this.mains; G.dt = dt; G.t += dt; G.image++; U.uT.value = G.t;
    if (presse('pause') && !['accueil', 'arrivee'].includes(m)) { consommer('pause'); this.pauser(); return; }
    let mains = true, invite = null, note = ''; this.enBarque = m === 'barque'; const roue = !!this.roue;
    if (['marche', 'barque'].includes(m)) this.objets(dt); else if (this.roue) { ui.fermerRoue(); this.roue = false; }
    if (m === 'marche') {
      if (!this.roue) j.regarder(dt, this.zoom || 1); j.maj(dt, !this.peche.bloque && !roue); if (j.oeil < 1.66) j.oeil = Math.min(1.66, j.oeil + dt * 0.55); j.camera(cam, dt); cam.updateMatrixWorld(); if (!this.peche.occupe && !roue && !this.lieux.fondu) invite = this.visee.chercher(cam);
    } else if (m === 'barque') { const libre = !this.peche.bloque; this.barque.maj(dt, libre && !roue); if (roue) { E.rx = E.ry = 0; } this.barque.camera(cam, dt); this.barque.jauge(ui); if (!this.peche.occupe && !roue && this.barque.entree >= 1) { const p = Math.abs(this.barque.v) < 2.6 ? this.barque.rive() : null; if (p) invite = { texte: 'Débarquer', faire: () => this.barque.debarquer(p) }; else if (this.plongee.possible()) invite = { texte: 'Plonger', faire: () => { this.peche.ranger(); this.plongee.entrer(); } }; } }
    else if (m === 'plongee') { this.barque.maj(dt, false); this.plongee.maj(dt); invite = this.plongee.invite(); mains = this.plongee.phase === 'casque'; }
    else if (m === 'dialogue') { ui.majDialogue(dt); const p = this.qui; if (p) { p.tete(v1); const c = Math.atan2(-(v1.x - j.p.x), -(v1.z - j.p.z)), s = clamp(Math.atan2(v1.y - 0.05 - cam.position.y, Math.hypot(v1.x - cam.position.x, v1.z - cam.position.z)), -0.7, 0.5), k = 1 - Math.exp(-5 * dt); j.cap += Math.atan2(Math.sin(c - j.cap), Math.cos(c - j.cap)) * k; j.site += (s - j.site) * k; } j.maj(dt, false); j.camera(cam, dt); }
    else if (m === 'vers') { this.tV += dt; j.maj(dt, false); j.camera(cam, dt); if (this.tV > 0.8 && (presse('agir') || presse('clic') || presse('valider') || presse('sauter'))) { ui.cacherVers(); son.papier(); G.mode = 'marche'; for (const a of ['agir', 'clic', 'valider', 'sauter']) consommer(a); } }
    else if (m === 'tortue') { mains = this.tortue.phase === 'hauteur' || this.tortue.phase === 'direction' || this.tortue.phase === 'coup'; }
    else if (m === 'banjo') this.banjo.maj(dt); else if (m === 'arrivee') { this.arrivee.maj(dt); mains = this.arrivee.avecMains; } else if (m === 'accueil') { this.camTitre(dt); mains = false; } else if (m === 'telescope') mains = false; else if (m === 'assis') invite = this.lieux.kS > 0.98 ? { texte: 'Se lever' } : null;
    if (m !== 'barque' && m !== 'plongee' && m !== 'arrivee') this.barque.maj(dt, false); else if (m !== 'barque') ui.etatVoile(null); if (['marche', 'barque'].includes(G.mode)) this.peche.maj(dt); this.tortue.maj(dt); this.lieux.maj(dt); if (G.mode === 'assis' && m === 'marche') invite = null; if (m === 'arrivee' && this.arrivee.on && this.arrivee.t < 8.6) { const b = this.arrivee.b; this.mer.trou(b.x, b.z, b.cap, 0.8, 2.35); }
    if (invite && G.mode === m && !(m === 'assis')) { if (presse('agir')) { consommer('agir'); const f = invite.faire; invite = null; f?.(); } }
    if (m === 'telescope') { note = ''; ui.invite([['agir', 'Quitter le télescope']]); } else ui.invite(invite && G.mode === m ? [['agir', invite.texte]] : null, invite?.note || note);
    // la caméra est placée : le reste du monde suit
    const lun = M.id === 'lunette' ? M.vise : 0; if (m !== 'telescope') R.uFin.lunette.value = lisse(0.9, 1, lun); let f = G.reglages.champ + j.course * 5 * (m === 'marche' ? 1 : 0) + (R.fovPlus || 0); if (m === 'telescope') f = this.lieux.fovT; else if (lun > 0.01) f = f + (13 - f) * lisse(0.55, 1, lun); if (m === 'dialogue') f = Math.min(f, 58); if (m === 'plongee') f = Math.max(f, 78); this.fov = amorti(this.fov, f, m === 'telescope' || lun > 0.01 ? 16 : 6, dt); if (Math.abs(cam.fov - this.fov) > 0.01) { cam.fov = this.fov; cam.updateProjectionMatrix(); } this.zoom = clamp(cam.fov / 72, 0.12, 1.1); cam.updateMatrixWorld();
    const p = cam.position, prof = niveauMer(p.x, p.z) - p.y; U.uSousEau.value = prof > 0 && hauteur(p.x, p.z) < 0.3 ? 1 : 0; U.uProfEau.value = Math.max(0, prof); if (U.uSousEau.value && m === 'marche') R.uFin.flou.value = 0; U.uJoueur.value.copy(j.p);
    this.ciel.maj(dt, cam); R.expoCiel = this.ciel.expo; this.dedans = this.interieur(p, dt); this.terrain.maj(p); this.mer.maj(cam); this.herbe.maj(cam); this.village.maj(cam, G.vent); this.cap.maj(dt); this.decor.maj(cam); this.habitants.maj(dt, j, cam, this.qui); this.faune.maj(dt, j, this.dedans); const plonge = m === 'plongee' || (hauteur(p.x, p.z) < -1.2 && prof > -4); this.recif.maj(dt, cam, plonge, m === 'plongee' ? this.barque : null, j.p); this.lances.maj(dt); this.part.maj(dt); this.air.maj(dt, cam, this.dedans || m === 'plongee'); majLampes(cam); M.dedans = this.dedans; M.maj(dt, j, cam, this.ciel); this.avecMains = mains && !(lun > 0.93); ui.viseur(m === 'marche' && !this.peche.occupe && !roue && lun < 0.5); this.sons(dt, p, plonge); if ((this.tG = (this.tG || 0) + dt) > 10) { this.tG = 0; this.garder(); }
  }
  /** sommes-nous sous un toit ? */
  interieur(p, dt) { if ((this.tI = (this.tI || 0) - dt) < 0) { this.tI = 0.25; const o = G.mode === 'plongee' ? null : obstacle(p, HAUT, 14); const T = this.village.taverne, F = this.cap.phare; this.sousToit = Math.hypot(p.x - T.x, p.z - T.z) < 7.5 && !!o ? 'taverne' : Math.hypot(p.x - F.x, p.z - F.z) < 4.2 && p.y < F.y + 24 ? 'phare' : ''; } return !!this.sousToit; }
  /* ---------------------------------------------------------------- objets en main */
  objets(dt) {
    const M = this.mains, ui = this.ui, P = this.peche; if (P.bloque) return; if (tenu('roue') && !this.roue) { this.roue = true; ui.ouvrirRoue(M.voulu); } if (this.roue) { ui.majRoue(); E.rx = E.ry = 0; if (relache('roue') || !tenu('roue')) { this.roue = false; const id = ui.fermerRoue(); if (P.occupe && id !== 'canne') P.ranger(); M.prendre(id); } consommer('clic'); consommer('agir'); return; }
    if (presse('suivant')) { P.ranger(); M.suivant(1); } if (presse('precedent')) { P.ranger(); M.suivant(-1); } const l = Object.keys(OBJETS).filter(k => OBJETS[k].outil || nombre(k)); for (let i = 1; i <= 9; i++) if (presse('n' + i) && l[i - 1]) { P.ranger(); M.prendre(l[i - 1]); } if (presse('lanterne')) { P.ranger(); M.prendre(M.voulu === 'lanterne' ? 'mains' : 'lanterne'); }
    if (presse('clic') && !M.occupe && !this.joueur.nage) { if (M.id === 'pelle' && G.mode === 'marche') this.pelle.creuser(); else if (M.id === 'lanterne') M.allumer(!M.allumee); else if (nombre(M.id) && !OBJETS[M.id].outil && !(P.etat === 'carte')) { const id = M.id; M.jouer('lancer', 0.55, { 0.42: () => { if (M.id === id) this.lances.jeter(); } }); } } void dt;
  }
  camTitre(dt) { this.tT += dt; const c = this.R.cam, a = -0.18 + 0.05 * Math.sin(this.tT * 0.05), x = -212 + 3 * Math.sin(this.tT * 0.06), z = 338; c.position.set(x, Math.max(2.1, niveauMer(x, z) + 1.35), z); c.rotation.set(0.10 + 0.004 * Math.sin(this.tT * 0.5), a - 0.30, 0, 'YXZ'); }
  sons(dt, p, sous) {
    if (!S.pret) return; const L = ile.info.lieux, c = cote(p.x, p.z), dc = Math.hypot(p.x - L.cascade[0], p.z - L.cascade[2], p.y - hauteur(L.cascade[0], L.cascade[2])), df = Math.min(...this.lieux.feux.map(F => Math.hypot(p.x - F.x, p.z - F.z, p.y - F.y))); this.for = amorti(this.for || 0, c > 0 ? clamp(biome(p.x, p.z, 3) * 1.4 + 0.25, 0, 1) : 0, 1.5, dt);
    majAmbiance(dt, { cote: c, ressac: c > -60 ? ressac(p.x, p.z) : 0.4, foret: this.for, sousEau: G.mode === 'plongee' && U.uSousEau.value ? 1 : U.uSousEau.value ? 0.6 : 0, dedans: this.dedans, chute: clamp(1 - dc / 60, 0, 1) ** 2, feu: clamp(1 - df / 14, 0, 1), y: p.y, nuit: U.uNuit.value, voile: this.enBarque ? this.barque.hisse * G.vent.force : 0 }); void sous;
  }
  rendre(force) { const R = this.R; if (force) { this.terrain.maj(R.cam.position, true); R.ombreForcee = true; } this.ombre.maj(R.gl); this.nature.maj(R.cam, R.q.rayon, force); R.dessiner(this.ciel, this.avecMains); }
}
const v2 = new THREE.Vector3(), v3 = new THREE.Vector3(), HAUT = new THREE.Vector3(0, 1, 0);
const J = new Jeu(); window.addEventListener('beforeunload', () => J.joueur && J.garder());
if (essai) Object.assign(window, { J, G, E, U, simuler, presse, THREE, avancer: (n = 60, dt = 1 / 60) => { for (let i = 0; i < n; i++) { lire(dt); G.horloge = (G.horloge || 0) + dt; if (G.pause || G.mode === 'accueil') J.ui.majMenu(); if (!G.pause) J.pas(dt); finir(); } }, voir: () => J.rendre(true) });
J.demarrer().catch(e => { console.error(e); window.erreur = true; const p = document.querySelector('#charge p'); if (p) p.textContent = 'Le chargement s’est interrompu. Rechargez la page, et si cela recommence, vérifiez la connexion.'; }); void emettre; void regler; void eveiller;
