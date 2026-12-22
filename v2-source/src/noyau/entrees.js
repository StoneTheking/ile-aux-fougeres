/* Clavier (positions physiques, donc ZQSD sur AZERTY), souris et manette, réunis en actions. */
import { G, emettre } from './etat.js';
import { clamp } from './util.js';

const CLAVIER = { KeyW: 'haut', ArrowUp: 'haut', KeyS: 'bas', ArrowDown: 'bas', KeyA: 'gauche', ArrowLeft: 'gauche', KeyD: 'droite', ArrowRight: 'droite', ShiftLeft: 'courir', ShiftRight: 'courir', Space: 'sauter', KeyE: 'agir', Tab: 'roue', Semicolon: 'montre', KeyM: 'montre', KeyL: 'lanterne', Enter: 'valider', NumpadEnter: 'valider', Escape: 'pause', KeyP: 'pause' };
for (let i = 1; i <= 9; i++) CLAVIER['Digit' + i] = 'n' + i;
/* manette standard : numéro de bouton → action */
const MANETTE = { 0: 'sauter', 1: 'annuler', 2: 'agir', 3: 'roue', 4: 'precedent', 5: 'suivant', 6: 'viser', 7: 'clic', 8: 'montre', 9: 'pause', 10: 'courir', 12: 'haut', 13: 'bas', 14: 'gauche', 15: 'droite', 11: 'lanterne' };
const PISTES = { KeyD: 0, KeyF: 1, KeyJ: 2, KeyK: 3 }, PISTES_M = { 14: 0, 12: 1, 3: 2, 1: 3 };
const NOMS = { clavier: { agir: 'E', clic: 'Clic', sauter: 'Espace', pause: 'Échap', roue: 'Tab', courir: 'Maj', valider: 'Entrée', pistes: ['D', 'F', 'J', 'K'], cote: 'Q D', avant: 'Z S' }, manette: { agir: 'X', clic: 'RT', sauter: 'A', pause: 'Start', roue: 'Y', courir: 'L3', valider: 'A', pistes: ['◀', '▲', 'Y', 'B'], cote: '◀ ▶', avant: '▲ ▼' } };

const tenus = new Map(), neufs = new Set(), finis = new Set(); // action → nombre de sources qui la tiennent
export const E = { x: 0, y: 0, rx: 0, ry: 0, dernier: 'clavier', verrou: false, pistes: [], sx: 0, sy: 0 };
const appuyer = a => { if (!tenus.get(a)) neufs.add(a); tenus.set(a, (tenus.get(a) || 0) + 1); };
const lacher = a => { const n = (tenus.get(a) || 0) - 1; if (n <= 0) { if (tenus.has(a)) finis.add(a); tenus.delete(a); } else tenus.set(a, n); };
export const tenu = a => tenus.has(a);
export const presse = a => neufs.has(a);
export const relache = a => finis.has(a);
export const consommer = a => neufs.delete(a);
export const touche = a => NOMS[E.dernier][a] ?? a;
/** pour le banc d'essai et les scènes automatiques */
export const simuler = (a, on) => (on ? appuyer(a) : lacher(a));
const bas = new Set(); let toile = null, molette = 0;
const enJeu = () => !['accueil'].includes(G.mode) && !G.pause;
export function demanderVerrou() { if (toile && !document.pointerLockElement) { const p = toile.requestPointerLock?.(); p?.catch?.(() => {}); } }
export function installer(canvas) {
  toile = canvas;
  addEventListener('keydown', e => { if (e.target.closest?.('input, select')) return; if (['Tab', 'Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code) && !(G.pause || G.mode === 'accueil')) e.preventDefault(); if (e.repeat || bas.has(e.code)) return; bas.add(e.code); E.dernier = 'clavier'; if (e.code in PISTES) E.pistes.push([PISTES[e.code], 1]); const a = e.key?.toLowerCase() === 'm' ? 'montre' : CLAVIER[e.code]; if (a && !(e.code === 'KeyM' && e.key?.toLowerCase() !== 'm')) { bas['a' + e.code] = a; appuyer(a); } });
  addEventListener('keyup', e => { if (!bas.delete(e.code)) return; if (e.code in PISTES) E.pistes.push([PISTES[e.code], 0]); const a = bas['a' + e.code]; if (a) { delete bas['a' + e.code]; lacher(a); } });
  const vider = () => { for (const c of bas) { const a = bas['a' + c]; if (a) delete bas['a' + c]; } bas.clear(); for (const a of tenus.keys()) finis.add(a); tenus.clear(); };
  addEventListener('blur', vider); document.addEventListener('visibilitychange', () => { if (document.hidden) { vider(); if (enJeu()) emettre('veille'); } });
  canvas.addEventListener('mousedown', e => { E.dernier = 'clavier'; if (enJeu() && !document.pointerLockElement && G.mode !== 'arrivee') { demanderVerrou(); if (!E.sansVerrou) return; } bas.add('s' + e.button); appuyer(e.button === 2 ? 'viser' : 'clic'); });
  addEventListener('mouseup', e => { if (bas.delete('s' + e.button)) lacher(e.button === 2 ? 'viser' : 'clic'); });
  canvas.addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('mousemove', e => { if (!document.pointerLockElement) return; const mx = clamp(e.movementX, -180, 180), my = clamp(e.movementY, -180, 180); E.sx += mx; E.sy += my; });
  addEventListener('wheel', e => { molette += e.deltaY; }, { passive: true });
  document.addEventListener('pointerlockchange', () => { const v = !!document.pointerLockElement; if (E.verrou && !v && enJeu() && !G.voulu) emettre('verrouPerdu'); E.verrou = v; G.voulu = false; });
}
const bm = [];
/** à appeler au début de chaque image */
export function lire(dt) {
  if (Math.abs(molette) > 20) { const a = molette > 0 ? 'suivant' : 'precedent'; neufs.add(a); molette = 0; }
  let x = (tenu('droite') ? 1 : 0) - (tenu('gauche') ? 1 : 0), y = (tenu('haut') ? 1 : 0) - (tenu('bas') ? 1 : 0); const s = 0.0021 * G.reglages.sensibilite, inv = G.reglages.inverserY ? -1 : 1; E.rx = -E.sx * s; E.ry = -E.sy * s * inv; E.bx = E.sx; E.by = E.sy; E.sx = E.sy = 0; E.jx = 0; E.jy = 0;
  let p = null; try { for (const q of navigator.getGamepads?.() || []) if (q?.connected && (q.mapping === 'standard' || !p)) { p = q; if (q.mapping === 'standard') break; } } catch { /* manette refusée par le navigateur */ }
  if (p) {
    const mort = v => (Math.abs(v) < 0.16 ? 0 : (v - Math.sign(v) * 0.16) / 0.84), [a, b, c, d] = [0, 1, 2, 3].map(i => mort(p.axes[i] || 0)); if (a || b || c || d) E.dernier = 'manette';
    x += a; y -= b; const k = 2.7 * dt * G.reglages.sensibilite; E.rx -= c * Math.abs(c) * k + c * k * 0.25; E.ry -= (d * Math.abs(d) * k * 0.75 + d * k * 0.2) * inv; E.jx = c; E.jy = d;
    p.buttons.forEach((q, i) => { const on = q.pressed || q.value > 0.45; if (on === !!bm[i]) return; bm[i] = on; if (on) E.dernier = 'manette'; if (i in PISTES_M) E.pistes.push([PISTES_M[i], on ? 1 : 0]); const act = MANETTE[i]; if (act) (on ? appuyer : lacher)(act); if (i === 0) (on ? appuyer : lacher)('valider'); });
  }
  const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n; } E.x = x; E.y = y;
}
/** à appeler en fin d'image */
export function finir() { neufs.clear(); finis.clear(); E.pistes.length = 0; }
export function vibrer(force = 0.5, ms = 120) { try { const p = [...navigator.getGamepads()].find(q => q?.vibrationActuator); if (E.dernier === 'manette') p?.vibrationActuator.playEffect('dual-rumble', { duration: ms, strongMagnitude: force, weakMagnitude: force * 0.6 }); } catch { /* sans vibration */ } }
