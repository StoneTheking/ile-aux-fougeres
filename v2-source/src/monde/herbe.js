/* Herbe dense autour du joueur : une grille qui se replace en avançant, posée et teintée dans le shader. */
import * as THREE from 'three';
import { matiere } from './matiere.js';
import { SOL } from './glsl.js';
import { alea, ecartAngle } from '../noyau/util.js';
import { hauteur, biome, pente } from './donnees.js';

function brins(nb, larg, haut, seg, g, epars = 1) {
  const r = alea(g), p = [], h = [], idx = [], n = [];
  for (let b = 0; b < nb; b++) { const a = r() * 6.28, x = Math.cos(a) * r() * 0.16 * epars, z = Math.sin(a) * r() * 0.16 * epars, o = r() * 6.28, L = haut * (0.6 + 0.65 * r()), cx = Math.cos(o), cz = Math.sin(o), pl = 0.25 + 0.5 * r(), v0 = p.length / 3;
    for (let s = 0; s <= seg; s++) { const t = s / seg, w = larg * (1 - t ** 1.6) * (s === seg ? 0 : 1), y = L * t * (1 - 0.18 * pl * t), c = pl * L * t * t; for (const e of s === seg ? [0] : [-1, 1]) { p.push(x + cx * c - cz * w * e, y, z + cz * c + cx * w * e); h.push(t, r()); n.push(cx * 0.35 - cz * e * 0.45, 0.9, cz * 0.35 + cx * e * 0.45); } }
    for (let s = 0; s < seg; s++) { const q = v0 + s * 2; if (s === seg - 1) idx.push(q, q + 1, q + 2); else idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } }
  const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); geo.setAttribute('aH', new THREE.Float32BufferAttribute(h, 2)); geo.setIndex(idx); return geo;
}
export class Herbe {
  constructor(scene, densite) { this.groupe = new THREE.Group(); scene.add(this.groupe); this.regler(densite); }
  regler(d) {
    for (const m of [...this.groupe.children]) { this.groupe.remove(m); m.geometry.dispose(); m.material.dispose(); }
    const n1 = Math.round(50 + 62 * d), n2 = Math.round(60 + 74 * d); this.a = this.couche(brins(6, 0.017, 0.40, 3, 3), n1, 0.33 + 0.10 * (1 - d), 0, n1 * (0.33 + 0.10 * (1 - d)) * 0.5); const r1 = n1 * (0.33 + 0.10 * (1 - d)) * 0.5; this.b = this.couche(brins(6, 0.044, 0.50, 2, 5), n2, 0.72, r1, n2 * 0.36);
    const n3 = Math.round(50 + 70 * d); if (d > 0.3) this.c = this.couche(brins(6, 0.13, 0.62, 1, 9, 3.4), n3, 1.75, n2 * 0.36, n3 * 0.875);
  }
  couche(geo, n, pas, interieur, exterieur) {
    const cases = new THREE.InstancedBufferAttribute(new Float32Array(n * n * 2), 2); cases.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('aCase', cases); geo.instanceCount = 0;
    const uni = { uCentreH: { value: new THREE.Vector2() } };
    const mat = matiere({ couleurs: false, double: true, trans: 0.55, douce: 0.5, uniformes: uni,
      parsV: SOL + `uniform sampler2D uRelief; uniform vec2 uCentreH; uniform vec3 uJoueur; attribute vec2 aH, aCase; varying vec3 vCol; varying float vHau; float hs(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }`,
      normaleV: '\n vec3 nSol;',
      debutV: `
        const float N_ = ${n.toFixed(1)}, P_ = ${pas.toFixed(3)}; vec2 cel = aCase + floor((uCentreH / P_ - aCase) / N_ + .5) * N_; vec2 al = vec2(hs(cel), hs(cel + 17.3)); vec2 pie = (cel + (al - .5) * .95) * P_;
        vec2 uvm = pie / 1200. + .5; vec4 rl = texture2D(uRelief, uvm); vec4 bi = texture2D(uBiome, uvm); float n_ = texture2D(uBruit, pie * .027).g, n2_ = texture2D(uBruit, pie * .0083).r; float raide = length(rl.gb);
        float dens = (1. - smoothstep(.18, .5, bi.r)) * (1. - smoothstep(.12, .42, bi.b + (al.x - .5) * .2)) * (1. - smoothstep(.50, .74, raide)) * smoothstep(1.7, 2.4, rl.r) * (1. - smoothstep(.45, .95, bi.a) * .72) * (1. - smoothstep(82., 118., rl.r) * .85);
        float d_ = length(pie - uCentreH); float app = smoothstep(${exterieur.toFixed(2)}, ${(exterieur * 0.72).toFixed(2)}, d_) * ${interieur > 0 ? `smoothstep(${(interieur * 0.80).toFixed(2)}, ${(interieur * 0.98).toFixed(2)}, d_)` : '1.'};
        float hau = mix(.60, 1.75, smoothstep(.25, .75, n_ * .6 + n2_ * .4)) * (.75 + .5 * al.y); hau *= smoothstep(al.x * .85, al.x * .85 + .22, dens) * app;
        float ca = cos(al.x * 6.28), sa = sin(al.x * 6.28); vec3 loc = vec3(ca * position.x - sa * position.z, position.y, sa * position.x + ca * position.z); loc.y *= hau; loc.xz *= mix(.6, 1.15, sat(hau)) * step(.02, hau);
        vec3 bas = vec3(pie.x, rl.r - .03, pie.y); transformed = bas + loc; float t_ = aH.x; transformed.y -= dot(loc.xz, rl.gb) * -1.;
        float g_ = rafale(pie); float f_ = uVent.z; float bal = (g_ * 1.5 - .15) * f_ + .22 * f_ * sin(uT * 2.6 + dot(pie, vec2(.8, 1.1)) + al.x * 3.); vec2 dv = uVent.xy * bal * t_ * t_ * hau * .42; transformed.xz += dv; transformed.y -= length(dv) * .38;
        vec2 pj = transformed.xz - uJoueur.xz; float pr = 1. - smoothstep(.25, .95, length(pj)); pr *= 1. - smoothstep(.4, 1.4, abs(rl.r - uJoueur.y)); transformed.xz += normalize(pj + 1e-3) * pr * t_ * .34; transformed.y -= pr * t_ * hau * .20;
        vec3 th = teinteHerbe(pie, bi); vCol = mix(th * .62, th * vec3(1.42, 1.34, 1.05), t_ * t_ * .8 + t_ * .2) * (.90 + .2 * aH.y); vCol += vec3(.10, .11, .03) * smoothstep(.50, .85, g_) * f_ * t_; vCol = mix(vCol, vCol * vec3(1.5, 1.22, .55), step(.90, al.y) * t_ * .6); vHau = t_;
        nSol = normalize(vec3(-rl.g, 1., -rl.b)); vec3 nr = vec3(ca * normal.x - sa * normal.z, normal.y, sa * normal.x + ca * normal.z); vNormal = normalize((viewMatrix * vec4(normalize(nSol * 1.1 + nr * .55), 0.)).xyz);`,
      parsF: 'varying vec3 vCol; varying float vHau;', fragment: 'diffuseColor.rgb = vCol; gOcc = mix(.48, 1., vHau);', couvert: '1.' });
    // la normale calculée ci-dessus ne doit pas être inversée au dos des brins
    const o = mat.onBeforeCompile; mat.onBeforeCompile = s => { o(s); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;'); };
    const cle = `herbe${n}_${pas}_${interieur}`; mat.customProgramCacheKey = () => cle;
    const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.receiveShadow = true; m.matrixAutoUpdate = false; m.uni = uni; m.cases = cases; m.n = n; m.pas = pas; m.r0 = interieur; m.r1 = exterieur; this.der = null; this.groupe.add(m); return m;
  }
  maj(cam) {
    const x = cam.position.x, z = cam.position.z; for (const m of this.groupe.children) m.uni.uCentreH.value.set(x, z); this.groupe.visible = cam.position.y < 175; if (!this.groupe.visible) return;
    const e = cam.matrixWorld.elements, cap = Math.atan2(-e[8], -e[10]), site = Math.asin(Math.min(1, Math.max(-1, -e[9]))), D = this.der; if (D && Math.abs(ecartAngle(cap, D.cap)) < 0.13 && Math.abs(site - D.site) < 0.13 && Math.hypot(x - D.x, z - D.z) < 0.6 && cam.fov === D.fov) return; this.der = { cap, site, x, z, fov: cam.fov };
    // seules les touffes devant le regard, et là où l'herbe pousse, sont envoyées à la carte graphique
    const th = Math.tan(cam.fov * Math.PI / 360) * cam.aspect, plonge = Math.min(Math.abs(site) + cam.fov * Math.PI / 360, 1.5), demi = Math.atan(th / Math.max(0.08, Math.cos(plonge))) + 0.24, cs = Math.cos(Math.min(demi, Math.PI)), dx0 = Math.sin(cap), dz0 = Math.cos(cap);
    for (const m of this.groupe.children) {
      const { n, pas, r0, r1 } = m, a = m.cases.array, i0 = Math.ceil(x / pas - n / 2), j0 = Math.ceil(z / pas - n / 2), ri = Math.max(0, r0 * 0.8 - pas - 0.7), re = r1 + pas + 0.7; let k = 0;
      for (let j = j0; j < j0 + n; j++) for (let i = i0; i < i0 + n; i++) {
        const px = i * pas - x, pz = j * pas - z, d = Math.hypot(px, pz); if (d < ri || d > re) continue; if (d > 2.6 && px * dx0 + pz * dz0 < d * cs) continue;
        const X = i * pas, Z = j * pas; if (biome(X, Z, 0) > 0.62 && biome(X + 1, Z + 1, 0) > 0.62) continue; const h = hauteur(X, Z); if (h < 1.3) continue; if (biome(X, Z, 2) > 0.75) continue; if (h > 60 && pente(X, Z) > 0.95) continue;
        a[k * 2] = ((i % n) + n) % n; a[k * 2 + 1] = ((j % n) + n) % n; k++;
      }
      m.geometry.instanceCount = k; m.visible = k > 0; m.cases.clearUpdateRanges(); m.cases.addUpdateRange(0, k * 2); m.cases.needsUpdate = true;
    }
  }
}
