/* Heure, vent, astres, nuages et lumière. */
import * as THREE from 'three';
import { G } from '../noyau/etat.js';
import { lerp, lisse, clamp } from '../noyau/util.js';
import { U, COMMUN } from './glsl.js';

export const DUREE_JOUR = 22 * 60; // secondes réelles pour 24 h
const LEVER = 6.0, COUCHER = 18.9;

/* zen, mil, hor : ciel ; lum : couleur et force de l'astre ; amb/sol : lumière d'ambiance haut/bas ; lueur : halo ; nc/no : nuage éclairé / à l'ombre ; bb : brume basse ; expo */
const E = (h, o) => ({ h, ...o });
const NUIT = { zen: '#040d26', mil: '#0a1f45', hor: '#19375f', lum: '#93aef2', li: 0.86, amb: '#4670bd', sol: '#22355a', ai: 0.98, lueur: '#000000', nc: '#5a6c9c', no: '#18223f', bb: 0.55, expo: 1.22, nuit: 1 };
const ETAPES = [
  E(0, NUIT), E(4.7, NUIT),
  E(5.7, { zen: '#243a78', mil: '#8a7fb4', hor: '#f0a88c', lum: '#ff9a62', li: 0.5, amb: '#8791cf', sol: '#5c4a58', ai: 0.8, lueur: '#ff7a48', nc: '#ffab92', no: '#5f5a92', bb: 1.25, expo: 1.1, nuit: 0.35 }),
  E(6.7, { zen: '#3f6fb8', mil: '#a9bfdc', hor: '#ffd3a0', lum: '#ffbe84', li: 2.3, amb: '#9fb4e4', sol: '#84705c', ai: 0.95, lueur: '#ffa35c', nc: '#ffe0bd', no: '#8d92bf', bb: 1.3, expo: 1.0, nuit: 0 }),
  E(8.6, { zen: '#246bc0', mil: '#72b6e6', hor: '#d3e8e4', lum: '#ffe6bd', li: 3.3, amb: '#a4c6ef', sol: '#948662', ai: 1.0, lueur: '#ffe2b0', nc: '#fff8ea', no: '#9db4d8', bb: 0.62, expo: 0.96, nuit: 0 }),
  E(12.5, { zen: '#1a5db4', mil: '#5aabe6', hor: '#bfe3ec', lum: '#fff1d6', li: 3.7, amb: '#a9ccf2', sol: '#9c9068', ai: 1.02, lueur: '#fff0d0', nc: '#ffffff', no: '#a4bbdc', bb: 0.34, expo: 0.92, nuit: 0 }),
  E(16.2, { zen: '#2a66b4', mil: '#7fb8e2', hor: '#e2e6d4', lum: '#ffdda4', li: 3.4, amb: '#a5bce8', sol: '#9a7f58', ai: 0.98, lueur: '#ffd08c', nc: '#fff0d6', no: '#9ca8d0', bb: 0.5, expo: 0.96, nuit: 0 }),
  E(17.8, { zen: '#3c5ea8', mil: '#c9a9b4', hor: '#ffbe74', lum: '#ffab5c', li: 2.9, amb: '#9c9ede', sol: '#96663f', ai: 0.92, lueur: '#ff9440', nc: '#ffd3a0', no: '#8378ae', bb: 0.85, expo: 1.0, nuit: 0 }),
  E(18.7, { zen: '#2f3c86', mil: '#c06a86', hor: '#ff8a4c', lum: '#ff7a3c', li: 1.25, amb: '#8a80cc', sol: '#784654', ai: 0.85, lueur: '#ff5a24', nc: '#ff9c78', no: '#5a4a86', bb: 1.0, expo: 1.08, nuit: 0.12 }),
  E(19.7, { zen: '#141f56', mil: '#4c4482', hor: '#b0668a', lum: '#93aef2', li: 0.3, amb: '#5f68b4', sol: '#33304f', ai: 0.72, lueur: '#7a3458', nc: '#8a6a9c', no: '#2c2c5a', bb: 0.9, expo: 1.15, nuit: 0.62 }),
  E(21, NUIT), E(24, NUIT)
];
const COULEURS = ['zen', 'mil', 'hor', 'lum', 'amb', 'sol', 'lueur', 'nc', 'no'], NOMBRES = ['li', 'ai', 'bb', 'expo', 'nuit'];
for (const e of ETAPES) for (const c of COULEURS) if (typeof e[c] === 'string') e[c] = new THREE.Color(e[c]);

export class Ciel {
  constructor(scene) {
    this.scene = scene; this.et = {}; for (const c of COULEURS) this.et[c] = new THREE.Color(); this.expo = 1; this.calculer = this.calculer.bind(this);
    this.soleil = new THREE.DirectionalLight(0xffffff, 3); this.soleil.castShadow = true; const o = this.soleil.shadow; o.mapSize.set(2048, 2048); o.bias = -0.0004; o.normalBias = 0.06; o.radius = 2.2; o.camera.near = 1; o.camera.far = 420; o.camera.layers.set(1); scene.add(this.soleil, this.soleil.target);
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x888888, 1); scene.add(this.hemi); this.regler(52);
    this.uNc = { value: new THREE.Color() }; this.uNo = { value: new THREE.Color() };
    // dôme
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, depthTest: true, uniforms: { ...U, uNc: this.uNc, uNo: this.uNo },
      vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position * 100., 1.); gl_Position = p.xyww; }',
      fragmentShader: COMMUN + /* glsl */`
        varying vec3 d; uniform sampler2D uNuages, uCumulus; uniform vec3 uNc, uNo;
        void main(){
          vec3 v = normalize(d);
          if (uSousEau > .5) { float h = max(v.y, 0.); vec3 c = fondMarin(cameraPosition.y) * (1. + .55 * h); c += uSoleilCol * vec3(.10, .34, .36) * pow(max(dot(v, uSoleil), 0.), 5.) * .22 * exp(-uProfEau * .05); gl_FragColor = vec4(c, 1.); return; }
          vec3 c = couleurCiel(v);
          float s = dot(v, uDirSoleil), a = acos(clamp(s, -1., 1.));
          float disque = smoothstep(.0305, .0265, a) * step(-.05, v.y); vec3 cs = mix(vec3(1., .93, .78), uLueur * 1.4 + .25, smoothstep(.35, .02, uDirSoleil.y));
          float voile = 0.;
          if (v.y > -.02) {
            float y = v.y + .055; float contre = pow(max(s, 0.), 7.);
            /* couche haute : voiles étirés */
            vec2 p2 = v.xz / (y + .16) * .13 + uDecalNuage.zw; float v2 = texture2D(uNuages, p2).g * smoothstep(.02, .22, v.y) * .62; vec3 c2 = mix(uNo, uNc, .72) + uLueur * contre * .7; c = mix(c, c2, v2); voile = v2;
            /* cumulus de profil, posés sur l'horizon et éclairés en volume */
            float az = atan(v.z, v.x) / 6.28318; float el = asin(clamp(v.y, -1., 1.));
            for (int k = 0; k < 2; k++) {
              float ec = k == 0 ? .235 : .50; vec2 q = vec2(az * (k == 0 ? 4. : 2.) + uDecalNuage.x * (k == 0 ? 1.1 : 2.2) + float(k) * .37, 1. - (el + .012) / ec); if (q.y < .0 || q.y > 1.) continue;
              float per = k == 0 ? 4. : 2.; vec2 gx = dFdx(q), gy = dFdy(q); gx.x -= per * floor(gx.x / per + .5); gy.x -= per * floor(gy.x / per + .5); vec3 t = textureGrad(uCumulus, q, gx, gy).rgb; float a = t.r * (k == 0 ? .92 : .97); if (a < .01) continue;
              vec2 n2 = t.gb * 2. - 1.; vec3 dr = normalize(vec3(-v.z, 0., v.x)), av = normalize(vec3(v.x, 0., v.z)); vec3 nn = normalize(dr * n2.x + vec3(0., 1., 0.) * (n2.y + .12) - av * sqrt(max(1. - dot(n2, n2), .05)) * .75);
              float ecl2 = sat(dot(nn, uSoleil) * .62 + .42 + n2.y * .16); ecl2 = mix(ecl2, floor(ecl2 * 5. + .5) / 5., .45) * smoothstep(1.02, .72, q.y + .10); vec3 cc = mix(uNo, uNc * 1.06, ecl2);
              float br = 1. - smoothstep(.35, .98, t.r + (1. - length(n2)) * .55); cc += (uLueur * 1.1 + .10 * (1. - uNuit)) * br * contre * 3.; vec3 loinC = couleurCiel(v); cc = mix(cc, loinC, (k == 0 ? .42 : .16) + .5 * smoothstep(.10, .0, el)); c = mix(c, cc, a); voile = max(voile, a); }
          }
          c += cs * disque * 9. * (1. - voile * .96);
          /* lune avec ses mers */
          float l = dot(v, uDirLune); if (l > .9985 && uNuit > .02) { vec3 t = normalize(cross(uDirLune, vec3(0., 1., 0.))), b = cross(t, uDirLune); vec2 q = vec2(dot(v, t), dot(v, b)) / .036; float r = length(q); float m = smoothstep(1., .93, r); float mers = smoothstep(.45, .62, texture2D(uBruit, q * .11 + .3).r); c = mix(c, vec3(1.25, 1.22, 1.08) * (1. - .28 * mers) * (1. - .25 * r * r), m * (1. - voile * .9) * smoothstep(.02, .4, uNuit)); }
          gl_FragColor = vec4(c, 1.);
        }`
    })); this.dome.frustumCulled = false; this.dome.renderOrder = 5; scene.add(this.dome);
    // 1 400 étoiles
    const n = 1400, p = new Float32Array(n * 3), e = new Float32Array(n * 2); let g = 7; const r = () => { g = (g * 16807) % 2147483647; return g / 2147483647; };
    for (let i = 0; i < n; i++) { const bande = r() < 0.38; let y = bande ? 0 : r() * 2 - 1, a = r() * Math.PI * 2; if (bande) y = clamp((r() + r() + r() - 1.5) * 0.35, -1, 1); const q = Math.sqrt(1 - y * y); const v = new THREE.Vector3(q * Math.cos(a), y, q * Math.sin(a)).applyAxisAngle(new THREE.Vector3(1, 0, 0), 1.0); v.toArray(p, i * 3); e[i * 2] = 0.55 + 1.9 * r() ** 5 + (bande ? 0 : 0.25); e[i * 2 + 1] = r(); }
    const gs = new THREE.BufferGeometry(); gs.setAttribute('position', new THREE.BufferAttribute(p, 3)); gs.setAttribute('e', new THREE.BufferAttribute(e, 2));
    this.uEt = { uT: U.uT, uNuit: U.uNuit, uTour: { value: 0 }, uPx: { value: 1 } };
    this.etoiles = new THREE.Points(gs, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: this.uEt,
      vertexShader: 'attribute vec2 e; uniform float uT, uNuit, uTour, uPx; varying float a; varying vec3 t; void main(){ float c = cos(uTour), s = sin(uTour); vec3 v = vec3(position.x * c - position.y * s, position.x * s + position.y * c, position.z); vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * v * 100., 1.); gl_Position = p.xyww; a = smoothstep(.25, .9, uNuit) * smoothstep(.0, .22, v.y) * (.72 + .28 * sin(uT * (1.2 + e.y * 2.6) + e.y * 60.)); t = mix(vec3(.72, .82, 1.), vec3(1., .86, .68), step(.78, e.y)); gl_PointSize = e.x * 2.1 * uPx; }',
      fragmentShader: 'varying float a; varying vec3 t; void main(){ float r = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(t * a * (exp(-r * r * 5.) * 1.5), 1.); }' })); this.etoiles.frustumCulled = false; this.etoiles.renderOrder = 6; scene.add(this.etoiles);
    this.tv = Math.random() * 4000; this.sens = new THREE.Vector3();
  }
  regler(r) { const c = this.soleil.shadow.camera; c.left = c.bottom = -r; c.right = c.top = r; c.updateProjectionMatrix(); this.rayon = r; U.uOmbreCentre.value.w = r; }
  calculer(h) {
    let i = 0; while (i < ETAPES.length - 2 && ETAPES[i + 1].h <= h) i++; const a = ETAPES[i], b = ETAPES[i + 1], t = lisse(a.h, b.h, h), e = this.et;
    for (const c of COULEURS) e[c].lerpColors(a[c], b[c], t); for (const c of NOMBRES) e[c] = lerp(a[c], b[c], t); return e;
  }
  direction(h, v) { const a = (h - LEVER) / (COUCHER - LEVER) * Math.PI; return v.set(Math.cos(a), Math.sin(a) * 0.94, 0.36 * Math.max(Math.sin(a), 0) + 0.12).normalize(); }
  maj(dt, cam) {
    if (!G.heureFigee) G.heure = (G.heure + dt * 24 / DUREE_JOUR * G.vitesseTemps) % 24;
    const h = G.heure, e = this.calculer(h);
    this.direction(h, U.uDirSoleil.value); const hl = (h + 24 - (COUCHER + 0.35)) % 24, dl = 24 - (COUCHER - LEVER) - 0.7; const al = hl / dl * Math.PI; U.uDirLune.value.set(Math.cos(al), Math.sin(al) * 0.86, 0.42).normalize();
    const ys = U.uDirSoleil.value.y, yl = U.uDirLune.value.y, fs = lisse(-0.015, 0.13, ys), fl = lisse(0.02, 0.2, yl) * lisse(0.0, -0.10, ys), jour = ys > -0.015;
    const L = U.uSoleil.value; if (jour) L.copy(U.uDirSoleil.value); else L.copy(U.uDirLune.value); if (L.y < 0.045) { L.y = 0.045; L.normalize(); }
    this.soleil.color.copy(e.lum); this.soleil.intensity = e.li * (jour ? fs : fl); U.uSoleilCol.value.copy(e.lum).multiplyScalar(this.soleil.intensity / Math.PI);
    this.hemi.color.copy(e.amb); this.hemi.groundColor.copy(e.sol); this.hemi.intensity = e.ai * 1.5;
    U.uZenith.value.copy(e.zen); U.uMilieu.value.copy(e.mil); U.uHorizon.value.copy(e.hor); U.uLueur.value.copy(e.lueur).multiplyScalar(jour ? 1 : 0.6); U.uNuit.value = e.nuit; U.uBrumeBasse.value = e.bb; this.uNc.value.copy(e.nc); this.uNo.value.copy(e.no); this.expo = e.expo;
    this.uEt.uTour.value = h / 24 * Math.PI * 2;
    // vent : cap et force dérivent lentement, avec de rares coups de vent
    const V = G.vent; this.tv += dt;
    if (G.reglages.vent === 'auto') { const t = this.tv; V.angle = 0.35 + 0.9 * Math.sin(t * 0.0061) + 0.55 * Math.sin(t * 0.0137 + 2.1) + t * 0.0009; V.force = clamp(0.46 + 0.26 * Math.sin(t * 0.0113 + 1) + 0.16 * Math.sin(t * 0.041) + 0.08 * Math.sin(t * 0.13), 0.12, 1); }
    else { V.angle = lerp(V.angle, G.reglages.vent.angle, 1 - Math.exp(-dt)); V.force = lerp(V.force, G.reglages.vent.force, 1 - Math.exp(-dt)); }
    V.x = Math.cos(V.angle); V.z = Math.sin(V.angle); U.uVent.value.set(V.x, V.z, V.force); const vv = dt * (4 + 13 * V.force); U.uVentPos.value.x += V.x * vv; U.uVentPos.value.y += V.z * vv; const vr = dt * (0.35 + 0.9 * V.force); U.uRideau.value.x += V.x * vr; U.uRideau.value.y += V.z * vr;
    const dn = U.uDecalNuage.value, q = dt * (0.35 + V.force); dn.x -= V.x * q * 0.00085; dn.y -= V.z * q * 0.00085; dn.z -= V.x * q * 0.00036; dn.w -= V.z * q * 0.00036;
    U.uHoule.value = lerp(U.uHoule.value, 0.45 + 1.0 * V.force, 1 - Math.exp(-dt * 0.4)); U.uCouverture.value = 0.5 + 0.35 * Math.sin(this.tv * 0.004 + 1);
    // ombre : la zone suit le joueur et se cale sur les pixels de la carte
    const s = this.soleil, r = this.rayon, px = 2 * r / s.shadow.mapSize.x; s.position.copy(L).multiplyScalar(200); s.target.position.set(0, 0, 0); s.updateMatrixWorld(); const m = new THREE.Matrix4().lookAt(s.position, s.target.position, THREE.Object3D.DEFAULT_UP), inv = m.clone().invert(); cam.getWorldDirection(this.sens); const c = new THREE.Vector3().copy(cam.position).addScaledVector(this.sens, r * 0.42).applyMatrix4(inv); c.x = Math.round(c.x / px) * px; c.y = Math.round(c.y / px) * px; c.applyMatrix4(m); s.target.position.copy(c); s.position.copy(c).addScaledVector(L, 200); s.target.updateMatrixWorld(); U.uOmbreCentre.value.x = c.x; U.uOmbreCentre.value.z = c.z;
  }
}
export function texteHeure(h = G.heure) { const m = Math.floor(h * 60) % 1440; return String(Math.floor(m / 60)).padStart(2, '0') + ' h ' + String(m % 60).padStart(2, '0'); }
