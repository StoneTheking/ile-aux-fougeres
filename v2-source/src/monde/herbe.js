/* Herbe dense autour du joueur : une grille qui se replace en avançant, posée et teintée dans le shader. */
import * as THREE from 'three';
import { matiere } from './matiere.js';
import { SOL } from './glsl.js';
import { alea } from '../noyau/util.js';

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
    const c = new Float32Array(n * n * 2); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { c[(j * n + i) * 2] = i; c[(j * n + i) * 2 + 1] = j; } geo.setAttribute('aCase', new THREE.InstancedBufferAttribute(c, 2)); geo.instanceCount = n * n;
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
    const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.receiveShadow = true; m.matrixAutoUpdate = false; m.uni = uni; this.groupe.add(m); return m;
  }
  maj(cam) { const x = cam.position.x, z = cam.position.z, d = cam.matrixWorld.elements; for (const m of this.groupe.children) m.uni.uCentreH.value.set(x - d[8] * 0, z - d[10] * 0); this.groupe.visible = cam.position.y < 175; }
}
