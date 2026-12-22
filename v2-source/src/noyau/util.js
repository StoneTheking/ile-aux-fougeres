export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const lisse = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const amorti = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const ecartAngle = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));
export const amortiAngle = (a, b, k, dt) => a + ecartAngle(b, a) * (1 - Math.exp(-k * dt));
export function alea(graine) {
  let a = graine | 0;
  return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export const choix = (l, r = Math.random) => l[Math.floor(r() * l.length)];
export const sortieDouce = t => 1 - (1 - t) ** 3;
export const elan = t => { const c = 1.70158; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; };
