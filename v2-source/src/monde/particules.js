/* Poussières, embruns, bulles, fumées, flammes, pollen, pétales et lucioles. */
import * as THREE from 'three';
import { G } from '../noyau/etat.js';
import { lisse } from '../noyau/util.js';
import { U, COMMUN } from './glsl.js';
import { ile, hauteur } from './donnees.js';

const MAX = 700, quad = () => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
const r = (a, b) => a + Math.random() * (b - a);
export class Particules {
  constructor(scene) {
    this.l = []; const g = this.g = quad(); this.aP = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); this.aC = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); this.aF = new THREE.InstancedBufferAttribute(new Float32Array(MAX), 1); for (const a of [this.aP, this.aC, this.aF]) a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aP', this.aP); g.setAttribute('aC', this.aC); g.setAttribute('aF', this.aF); g.instanceCount = 0;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: U, vertexShader: 'attribute vec4 aP; attribute vec4 aC; attribute float aF; varying vec4 vC; varying vec2 v; varying vec3 vM; varying float vF; void main(){ v = position.xy; vC = aC; vF = aF; vec4 q = viewMatrix * vec4(aP.xyz, 1.); if (aF < 1.5) vC.a *= smoothstep(.45, 1.5, -q.z); q.xy += position.xy * aP.w; vM = aP.xyz; gl_Position = projectionMatrix * q; }',
      fragmentShader: COMMUN + 'varying vec4 vC; varying vec2 v; varying vec3 vM; varying float vF; void main(){ float d = length(v); float a; if (vF > 1.5) { a = smoothstep(1., .82, d) * (.18 + .9 * smoothstep(.55, .95, d)) + smoothstep(.34, .1, length(v - vec2(-.35, .4))) * .9; } else if (vF > .5) { a = smoothstep(1., .55, d); } else { float n = texture2D(uBruit, v * .16 + vM.xz * .07 + vM.y * .05).r; a = smoothstep(1., .1, d + (n - .5) * .9); } a *= vC.a; if (a < .004) discard; vec3 c = vC.rgb * (uSoleilCol * .75 + uMilieu * .75 + vec3(.04)); if (uSousEau > .5) c = vC.rgb * vec3(.35, .75, .85); gl_FragColor = vec4(brumer(c, vM), a); }' });
    const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 11; scene.add(o);
  }
  /** f : 0 vaporeux, 1 goutte ou grain, 2 bulle */
  ajouter(x, y, z, vx, vy, vz, vie, t0, t1, col, a = 1, { g = 0, frein = 0, vent = 0, f = 1, sol = null } = {}) { if (this.l.length >= MAX) return; this.l.push({ x, y, z, vx, vy, vz, vie, v: vie, t0, t1, c: col, a, g, frein, vent, f, sol }); }
  eclabousser(x, y, z, k = 1) { for (let i = 0; i < 26 * k + 5; i++) { const a = r(0, 6.28), q = r(0.4, 2.2) * k; this.ajouter(x + Math.cos(a) * 0.15 * k, y, z + Math.sin(a) * 0.15 * k, Math.cos(a) * q, r(1.6, 5.2) * Math.sqrt(k), Math.sin(a) * q, r(0.5, 1.1), 0.05 * Math.sqrt(k), 0.02, [1, 1, 1], 0.9, { g: 9.5 }); } for (let i = 0; i < 9 * k; i++) this.ajouter(x, y + 0.1, z, r(-1, 1) * k, r(0.4, 1.8) * k, r(-1, 1) * k, r(0.5, 1), 0.2 * k, 0.75 * k, [1, 1, 1], 0.32, { f: 0, frein: 2 }); }
  terre(x, y, z, col = [0.30, 0.20, 0.12], n = 18) { for (let i = 0; i < n; i++) this.ajouter(x + r(-0.15, 0.15), y + 0.06, z + r(-0.15, 0.15), r(-1.3, 1.3), r(1.4, 3.8), r(-1.3, 1.3), r(0.5, 0.9), r(0.02, 0.06), 0.02, col, 1, { g: 9.5 }); this.poussiere(x, y, z, col); }
  poussiere(x, y, z, col = [0.62, 0.52, 0.38], n = 5, k = 1) { for (let i = 0; i < n; i++) this.ajouter(x + r(-0.2, 0.2), y + 0.05, z + r(-0.2, 0.2), r(-0.5, 0.5), r(0.1, 0.5), r(-0.5, 0.5), r(0.6, 1.3), 0.10 * k, 0.45 * k, col, 0.28, { f: 0, frein: 1.8, vent: 0.5 }); }
  bulles(x, y, z, n = 6, e = 0.1) { for (let i = 0; i < n; i++) this.ajouter(x + r(-e, e), y + r(-e, e), z + r(-e, e), r(-0.15, 0.15), r(0.7, 1.5), r(-0.15, 0.15), r(2, 4.5), r(0.012, 0.045), r(0.03, 0.07), [1.5, 1.6, 1.6], 0.75, { f: 2, frein: 0.1 }); }
  fumee(x, y, z, k = 1) { this.ajouter(x + r(-0.1, 0.1), y, z + r(-0.1, 0.1), 0, r(0.6, 1.0), 0, r(4, 7), 0.22 * k, 1.5 * k, [0.62, 0.62, 0.66], 0.16, { f: 0, vent: 1.6, frein: 0.15 }); }
  maj(dt) {
    const l = this.l, V = G.vent; let n = 0;
    for (let i = 0; i < l.length; i++) { const p = l[i]; p.v -= dt; if (p.v <= 0) continue; const f = Math.exp(-p.frein * dt); p.vx = p.vx * f + V.x * V.force * p.vent * dt; p.vz = p.vz * f + V.z * V.force * p.vent * dt; p.vy = p.vy * (p.frein > 1 ? f : 1) - p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; l[n++] = p; }
    l.length = n; const P = this.aP.array, C = this.aC.array, F = this.aF.array; for (let i = 0; i < n; i++) { const p = l[i], k = 1 - p.v / p.vie; P[i * 4] = p.x; P[i * 4 + 1] = p.y; P[i * 4 + 2] = p.z; P[i * 4 + 3] = p.t0 + (p.t1 - p.t0) * k; C[i * 4] = p.c[0]; C[i * 4 + 1] = p.c[1]; C[i * 4 + 2] = p.c[2]; C[i * 4 + 3] = p.a * lisse(0, 0.12, k) * lisse(1, 0.45, k); F[i] = p.f; }
    this.g.instanceCount = n; for (const a of [this.aP, this.aC, this.aF]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = n > 0; }
  }
}

/** flammes dessinées en couches qui montent et se déchirent */
export function flamme(scene, x, y, z, e = 1) {
  const g = new THREE.PlaneGeometry(1.5 * e, 2.1 * e); g.translate(0, 0.85 * e, 0); const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { ...U, uPh: { value: x } }, vertexShader: 'varying vec2 v; varying vec3 vM; uniform vec3 uVent; void main(){ v = uv; vec4 p = modelMatrix * vec4(0., position.y, 0., 1.); vec3 c = normalize(vec3(cameraPosition.x - p.x, 0., cameraPosition.z - p.z)); p.xyz += vec3(c.z, 0., -c.x) * position.x; p.xz += uVent.xy * uVent.z * uv.y * uv.y * .5; vM = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: COMMUN + 'varying vec2 v; varying vec3 vM; uniform float uPh; float fl(vec2 q, float k){ float n = texture2D(uBruit, vec2(q.x * .55 + k, q.y * .32 - uT * (.42 + k * .1) + uPh)).r * .65 + texture2D(uBruit, vec2(q.x * 1.3 + k * 3., q.y * .8 - uT * .95)).r * .35; float x = (q.x - .5) * 2.; float l = mix(.52, .02, pow(q.y, .8)); return smoothstep(.0, .22, l - abs(x + (n - .5) * .55 * q.y) + (n - .56) * .75 * (.35 + q.y)) * smoothstep(.0, .07, q.y); } void main(){ float a = fl(v, .1), b = fl(vec2((v.x - .5) * 1.35 + .5, v.y * 1.35), .4), c = fl(vec2((v.x - .5) * 2.1 + .5, v.y * 2.), .7); vec3 k = vec3(1.7, .34, .05) * a + vec3(1.5, .95, .12) * b + vec3(1.1, 1.2, .8) * c; if (dot(k, k) < .001) discard; gl_FragColor = vec4(k * (.75 + .6 * uNuit), 1.); }' });
  const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.renderOrder = 10; o.frustumCulled = false; scene.add(o); return o;
}

/** grains portés par le vent autour de la caméra, entièrement animés par la carte graphique */
export class Air {
  constructor(scene) {
    const mk = (n, type, boite, haut) => {
      const g = quad(), s = new Float32Array(n * 4); for (let i = 0; i < s.length; i++) s[i] = Math.random(); g.setAttribute('aS', new THREE.InstancedBufferAttribute(s, 4)); g.instanceCount = n; const C = ile.info.lieux.cerisaie;
      const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: type === 1 ? THREE.NormalBlending : THREE.AdditiveBlending, uniforms: { ...U, uCam: { value: new THREE.Vector3() }, uDer: { value: new THREE.Vector3() }, uK: { value: 1 } }, defines: { TYPE: type },
        vertexShader: COMMUN + `uniform sampler2D uRelief; attribute vec4 aS; uniform vec3 uCam, uDer; varying vec2 v; varying float vA; varying vec3 vM; void main(){ v = position.xy; float B = ${boite.toFixed(1)}; vec3 p; vec2 o = aS.xz * B + uDer.xz * (.6 + .8 * aS.w); p.xz = mod(o - uCam.xz, B) - B * .5 + uCam.xz; float s = texture2D(uRelief, p.xz / 1200. + .5).r; float d = length(p.xz - uCam.xz); vA = smoothstep(B * .5, B * .3, d); float t = uT;
          #if TYPE == 0
            p.y = max(s, 0.) + .3 + aS.y * ${haut.toFixed(1)} + .3 * sin(t * .5 + aS.w * 30.); p.x += .4 * sin(t * .4 + aS.y * 20.); float e = .010 + .012 * aS.w; vA *= .55 * (1. - uNuit) * (.4 + .6 * step(.5, s)) * (.5 + .5 * sin(t * (1. + aS.w) + aS.x * 40.));
          #elif TYPE == 1
            float c = fract(aS.y - t * .055 * (.7 + .6 * aS.w)); p.y = s + c * ${haut.toFixed(1)}; p.xz += vec2(sin(t * 1.3 + aS.w * 40.), cos(t * 1.1 + aS.x * 40.)) * .35; float e = .038 + .02 * aS.w; vA *= smoothstep(52., 30., length(p.xz - vec2(${C[0].toFixed(1)}, ${C[2].toFixed(1)}))) * smoothstep(.0, .04, c);
          #else
            p.y = s + .35 + aS.y * ${haut.toFixed(1)} + .35 * sin(t * .7 + aS.w * 25.); p.xz += vec2(sin(t * .5 + aS.w * 50.), cos(t * .43 + aS.x * 50.)) * 1.1; float e = .05 + .03 * aS.w; vA *= uNuit * step(1.2, s) * smoothstep(95., 60., s) * pow(max(0., sin(t * (.7 + .5 * aS.x) + aS.y * 30.)), 3.);
          #endif
          vA *= smoothstep(.5, 2.4, length(p - uCam)); vec4 q = viewMatrix * vec4(p, 1.); vec2 k = position.xy * e;
          #if TYPE == 1
            float a = t * (1.2 + aS.w * 2.) + aS.x * 20.; k = mat2(cos(a), -sin(a), sin(a), cos(a)) * (position.xy * vec2(1., .25 + .6 * abs(sin(a * 1.3)))) * e;
          #endif
          q.xy += k; vM = p; gl_Position = projectionMatrix * q; }`,
        fragmentShader: COMMUN + `varying vec2 v; varying float vA; varying vec3 vM; uniform float uK; void main(){ float d = length(v); if (d > 1. || vA < .01) discard;
          #if TYPE == 0
            gl_FragColor = vec4((uSoleilCol * 1.1 + uMilieu * .3) * smoothstep(1., .2, d) * vA * uK, 1.);
          #elif TYPE == 1
            vec3 c = vec3(.95, .50, .62) * (uSoleilCol * .8 + uMilieu * .8); gl_FragColor = vec4(brumer(c, vM), smoothstep(1., .85, d) * vA * uK);
          #else
            gl_FragColor = vec4(vec3(.75, 1.25, .25) * (smoothstep(1., .0, d) * .25 + smoothstep(.35, .1, d) * 1.6) * vA * uK, 1.);
          #endif
        }` });
      const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 9; scene.add(o); return o;
    };
    this.pollen = mk(260, 0, 26, 3.2); this.petales = mk(380, 1, 34, 7); this.lucioles = mk(90, 2, 34, 1.8); this.der = new THREE.Vector3(); const C = ile.info.lieux.cerisaie; this.c = C;
  }
  maj(dt, cam, dedans) { const V = G.vent, q = dt * (0.25 + 1.7 * V.force); this.der.x += V.x * q; this.der.z += V.z * q; const p = cam.position, vis = !dedans && U.uSousEau.value < 0.5; for (const o of [this.pollen, this.petales, this.lucioles]) { o.material.uniforms.uCam.value.copy(p); o.material.uniforms.uDer.value.copy(this.der); o.visible = vis; } if (vis) { this.petales.visible = Math.hypot(p.x - this.c[0], p.z - this.c[2]) < 75; this.lucioles.visible = U.uNuit.value > 0.05; this.pollen.visible = U.uNuit.value < 0.95; } }
}
export { hauteur };
