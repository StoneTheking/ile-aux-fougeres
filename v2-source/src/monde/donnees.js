/* Chargement des cartes calculées hors ligne (outils/ile.py) et questions posées au terrain. */
import * as THREE from 'three';
import { clamp, lerp, lisse } from '../noyau/util.js';

export const N = 1025, TAILLE = 1200, MAILLE = TAILLE / (N - 1), DEMI = TAILLE / 2;
export const ile = { info: null, H: null, cote: null, biome: null, tex: {}, bruit: null };
const base = import.meta.env.BASE_URL;
export const chemin = p => base + p;

async function binaire(nom) {
  const r = await fetch(chemin('monde/' + nom));
  if (!r.ok) throw new Error('Fichier du monde introuvable : ' + nom);
  return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

export function texture(nom, { repete = true, couleur = false, aniso = 4, flipY = false } = {}) {
  return new Promise((ok, ko) => new THREE.TextureLoader().load(chemin('textures/' + nom), t => {
    t.wrapS = t.wrapT = repete ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.flipY = flipY;
    t.colorSpace = couleur ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; ok(t);
  }, undefined, () => ko(new Error('Texture introuvable : ' + nom))));
}

export async function chargerIle(avance) {
  const f = p => p.then(v => { avance(); return v; });
  const [info, rel, cot, bio, ouv, nat, bruit, sol, objet, eau, ecume, nuages, cumulus, feuillage] = await Promise.all([
    f(fetch(chemin('monde/ile.json')).then(r => r.json())), f(binaire('relief.binz')), f(binaire('cote.binz')), f(binaire('biome.binz')), f(binaire('ouvert.binz')), f(binaire('nature.binz')),
    f(texture('bruit.webp')), f(texture('sol.webp', { aniso: 8 })), f(texture('objet.webp')), f(texture('eau.webp', { aniso: 8 })), f(texture('ecume.webp', { aniso: 8 })), f(texture('nuages.webp')), f(texture('cumulus.webp')), f(texture('feuillage.webp', { repete: false, couleur: true, aniso: 4 }))
  ]);
  ile.info = info;
  const q = new Uint16Array(rel), H = ile.H = new Float32Array(N * N), e = (info.hmax - info.hmin) / 65535;
  for (let i = 0; i < H.length; i++) H[i] = q[i] * e + info.hmin;
  const c = new Int16Array(cot); ile.cote = new Float32Array(c.length); for (let i = 0; i < c.length; i++) ile.cote[i] = c[i] / 100;
  ile.biome = new Uint8Array(bio);
  const tex = ile.tex = { bruit, sol, objet, eau, ecume, nuages, cumulus, feuillage };
  // hauteur + normale (demi-flottants, filtrables partout) : R hauteur, G B pente, A ouverture du ciel
  const demi = THREE.DataUtils.toHalfFloat, R = new Uint16Array(N * N * 4), ov = new Uint8Array(ouv);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = j * N + i, dx = (H[j * N + Math.min(i + 1, N - 1)] - H[j * N + Math.max(i - 1, 0)]) / (2 * MAILLE), dz = (H[Math.min(j + 1, N - 1) * N + i] - H[Math.max(j - 1, 0) * N + i]) / (2 * MAILLE);
    R[k * 4] = demi(H[k]); R[k * 4 + 1] = demi(dx); R[k * 4 + 2] = demi(dz); R[k * 4 + 3] = demi(ov[Math.min(j >> 2, 255) * 256 + Math.min(i >> 2, 255)] / 255);
  }
  const mk = (d, n, format, type) => { const t = new THREE.DataTexture(d, n, n, format, type); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true; return t; };
  tex.relief = mk(R, N, THREE.RGBAFormat, THREE.HalfFloatType);
  const nc = Math.round(Math.sqrt(ile.cote.length)), C = new Uint16Array(ile.cote.length); for (let i = 0; i < C.length; i++) C[i] = demi(ile.cote[i]);
  ile.nc = nc; tex.cote = mk(C, nc, THREE.RedFormat, THREE.HalfFloatType);
  tex.biome = mk(ile.biome, 1024, THREE.RGBAFormat, THREE.UnsignedByteType); tex.biome.generateMipmaps = true; tex.biome.minFilter = THREE.LinearMipmapLinearFilter; tex.biome.anisotropy = 4;
  // bruit lisible côté processeur, pour que les vagues calculées ici soient les mêmes que dans le shader
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d', { willReadFrequently: true }); x.drawImage(bruit.image, 0, 0); ile.bruit = x.getImageData(0, 0, 256, 256).data;
  // plantes : 4 entiers par individu
  const P = new Uint16Array(nat); ile.nature = {}; let k = 0;
  for (const [nom, nb] of info.nature) {
    const l = ile.nature[nom] = [];
    for (let i = 0; i < nb; i++, k += 4) { const px = P[k] / 65535 * 1200 - 600, pz = P[k + 1] / 65535 * 1200 - 600; l.push({ x: px, z: pz, y: hauteur(px, pz), cap: (P[k + 2] >> 8) / 255 * Math.PI * 2, e: (P[k + 2] & 255) / 60, v: P[k + 3] >> 8, a: (P[k + 3] & 255) / 255 }); }
  }
}

export function hauteur(x, z) {
  const u = clamp((x + DEMI) / MAILLE, 0, N - 1.001), v = clamp((z + DEMI) / MAILLE, 0, N - 1.001), i = u | 0, j = v | 0, fx = u - i, fz = v - j, k = j * N + i, H = ile.H;
  // même découpe en triangles que le maillage affiché : pas de pied qui flotte
  if (fx + fz <= 1) return H[k] + (H[k + 1] - H[k]) * fx + (H[k + N] - H[k]) * fz;
  return H[k + N + 1] + (H[k + N] - H[k + N + 1]) * (1 - fx) + (H[k + 1] - H[k + N + 1]) * (1 - fz);
}
export function pente(x, z, out) { const e = 0.8, dx = (hauteur(x + e, z) - hauteur(x - e, z)) / (2 * e), dz = (hauteur(x, z + e) - hauteur(x, z - e)) / (2 * e); if (out) { out.x = dx; out.z = dz; } return Math.hypot(dx, dz); }
export function normale(x, z, v) { const p = {}; pente(x, z, p); return v.set(-p.x, 1, -p.z).normalize(); }
/** distance à la mer : positive dans les terres, négative au large */
export function cote(x, z) {
  const n = ile.nc, m = TAILLE / (n - 1), u = clamp((x + DEMI) / m, 0, n - 1.001), v = clamp((z + DEMI) / m, 0, n - 1.001), i = u | 0, j = v | 0, fx = u - i, fz = v - j, k = j * n + i, C = ile.cote;
  return lerp(lerp(C[k], C[k + 1], fx), lerp(C[k + n], C[k + n + 1], fx), fz);
}
/** canal : 0 sable, 1 humidité, 2 chemin, 3 ombre des arbres */
export function biome(x, z, canal) { const i = clamp((x + DEMI) / MAILLE, 0, 1023) | 0, j = clamp((z + DEMI) / MAILLE, 0, 1023) | 0; return ile.biome[(j * 1024 + i) * 4 + canal] / 255; }
export function bruitCPU(u, v, c = 0) {
  u = (u - Math.floor(u)) * 256 - 0.5; v = (v - Math.floor(v)) * 256 - 0.5; const i = Math.floor(u), j = Math.floor(v), fx = u - i, fz = v - j, B = ile.bruit, g = (a, b) => B[(((b + 256) & 255) * 256 + ((a + 256) & 255)) * 4 + c] / 255;
  return lerp(lerp(g(i, j), g(i + 1, j), fx), lerp(g(i, j + 1), g(i + 1, j + 1), fx), fz);
}

/** eau douce sous (x, z) : lac, rivière ou torrent ; renvoie sa hauteur ou null */
export function eauDouce(x, z) {
  const L = ile.info.lieux.lac, a = ile.info.altLac;
  if (Math.hypot(x - L[0], z - L[2]) < 82 && hauteur(x, z) < a) return a;
  for (const nom of ['riviere', 'torrent']) {
    const r = ile.info[nom], larg = nom === 'riviere' ? 5 : 3; let best = 99, y = null;
    for (let i = 0; i < r.length; i++) { const d = Math.hypot(r[i][0] - x, r[i][2] - z); if (d < best) { best = d; y = r[i][1]; } }
    if (best < larg && y > hauteur(x, z) && y > 0.3) return y;
  }
  return null;
}
export { clamp, lerp, lisse };
