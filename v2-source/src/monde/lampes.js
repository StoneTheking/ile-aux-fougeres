/* Lanternes du décor : les six plus proches éclairent vraiment, les autres se contentent de luire. */
import { U } from './glsl.js';
import { G } from '../noyau/etat.js';
import { lisse } from '../noyau/util.js';

export const lampes = []; // { x, y, z, f, dedans }
export const ajouterLampe = (x, y, z, f, dedans = false) => { const l = { x, y, z, f, dedans, ph: lampes.length * 1.7, d: 0 }; lampes.push(l); return l; };
const proches = [];
export function majLampes(cam) {
  const p = cam.position, nuit = Math.min(1, U.uNuit.value * 2.2); proches.length = 0;
  for (const l of lampes) { const f = l.f * (l.dedans ? 0.55 + 0.45 * nuit : nuit); if (f < 0.02) continue; const d = Math.hypot(l.x - p.x, l.y - p.y, l.z - p.z); if (d > 70) continue; l.d = d; l.c = f; proches.push(l); }
  proches.sort((a, b) => a.d - b.d); const n = Math.min(6, proches.length), lim = proches.length > 6 ? proches[6].d : 1e3; U.uNbLampes.value = n;
  // une lampe s'éteint en douceur avant de céder sa place à une plus proche
  for (let i = 0; i < n; i++) { const l = proches[i], v = 0.93 + 0.05 * Math.sin(G.t * 7 + l.ph) + 0.03 * Math.sin(G.t * 17.3 + l.ph * 3); U.uLampes.value[i].set(l.x, l.y, l.z, 1.55 * l.c * v * lisse(0, 3, lim - l.d) * lisse(70, 52, l.d)); }
}
