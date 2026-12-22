/* État partagé de toute la partie. Les modules s'abonnent aux événements plutôt que de se connaître entre eux :
   c'est par là que passeront les futures énigmes et l'histoire (voir `emettre('vers', …)`, `emettre('prise', …)`). */
export const G = {
  mode: 'accueil',      // accueil, marche, barque, plongee, tortue, banjo, peche, dialogue, arrivee, phare
  t: 0, dt: 0, image: 0,
  heure: 8.2, vitesseTemps: 1, heureFigee: false,
  pause: false, qualite: 'auto',
  reglages: { son: 0.8, musique: 0.6, sensibilite: 1, inverserY: false, champ: 72, ombres: true, qualite: 'auto', vent: 'auto' },
  sauvegarde: { sac: {}, prises: {}, vers: [], records: {}, canne: false, arriveeVue: false, parle: {} },
  vent: { angle: 0.6, force: 0.5, x: 1, z: 0 },
};
const ecoutes = {};
export const ecouter = (nom, f) => { (ecoutes[nom] ||= []).push(f); };
export const emettre = (nom, donnees) => { for (const f of ecoutes[nom] || []) f(donnees); };

const CLE = 'fougeres-v2';
export function charger() {
  try { const s = JSON.parse(localStorage.getItem(CLE) || '{}'); Object.assign(G.sauvegarde, s.partie || {}); Object.assign(G.reglages, s.reglages || {}); } catch { /* stockage indisponible : on joue sans sauvegarde */ }
}
let attente = 0;
export function sauver() {
  clearTimeout(attente);
  attente = setTimeout(() => { try { localStorage.setItem(CLE, JSON.stringify({ partie: G.sauvegarde, reglages: G.reglages })); } catch { /* idem */ } }, 200);
}
export function effacerPartie() { G.sauvegarde = { sac: {}, prises: {}, vers: [], records: {}, canne: false, arriveeVue: true, parle: {} }; sauver(); emettre('partieEffacee'); }
