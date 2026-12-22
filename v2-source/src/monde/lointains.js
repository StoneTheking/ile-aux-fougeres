/* Arbres du lointain : chaque espèce est photographiée une fois au démarrage (couleur, relief, creux), puis dessinée
   comme une image tournée vers le regard. Elle garde l'éclairage, le contre-jour et la brume des vrais arbres. */
import * as THREE from 'three';
import { matiere } from './matiere.js';
import { U } from './glsl.js';

const COL = 8, T = 160, HAUTE = 0.87; // tuiles par rangée, côté d'une tuile, inclinaison de la vue plongeante
export class Lointains {
  /** modeles : [{ nom, v, geo }] */
  constructor(gl, modeles, cap) {
    this.n = 0; this.cap = cap; this.index = new Map(); const N = modeles.length * 2, L = Math.ceil(N / COL), W = COL * T, H = L * T;
    const rt = this.rt = new THREE.WebGLRenderTarget(W, H, { count: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true }); rt.textures[1].generateMipmaps = true; rt.textures[1].minFilter = THREE.LinearMipmapLinearFilter; rt.textures.forEach(t => { t.anisotropy = 2; });
    const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { f: { value: U.uFeuillage.value } },
      vertexShader: 'precision highp float; uniform mat4 projectionMatrix, viewMatrix, modelMatrix; in vec3 position, normal; in vec4 color; in vec2 uv; out vec4 c; out vec3 n; out vec2 u; void main(){ c = color; n = normal; u = uv; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.); }',
      fragmentShader: 'precision highp float; uniform sampler2D f; in vec4 c; in vec3 n; in vec2 u; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; void main(){ vec4 t = texture(f, u); if (u.x < -.5) t = vec4(1.); else if (u.x < 0. || t.a < .4) discard; o0 = vec4(sqrt(clamp(c.rgb * t.rgb, 0., 1.)), 1.); o1 = vec4(normalize(n) * .5 + .5, c.a); }' });
    const fond = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { m: { value: new THREE.Color() } }, vertexShader: 'precision highp float; in vec3 position; void main(){ gl_Position = vec4(position.xy * 2., 0., 1.); }', fragmentShader: 'precision highp float; uniform vec3 m; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; void main(){ o0 = vec4(sqrt(m), 0.); o1 = vec4(.5, .85, .8, .8); }' });
    const sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(), toile = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), fond), sujet = new THREE.Mesh(modeles[0].geo, mat); toile.renderOrder = -1; toile.frustumCulled = sujet.frustumCulled = false; sc.add(toile, sujet);
    const av = gl.getRenderTarget(), auto = gl.autoClear, om = gl.shadowMap.enabled; gl.shadowMap.enabled = false; gl.setRenderTarget(rt); gl.setClearColor(0, 0); gl.clear(); gl.autoClear = false; rt.scissorTest = true;
    modeles.forEach((m, k) => {
      const g = m.geo; g.computeBoundingBox(); const b = g.boundingBox, R = Math.max(-b.min.x, b.max.x, -b.min.z, b.max.z), h = b.max.y - b.min.y, yc = (b.max.y + b.min.y) / 2, S = [Math.max(2 * R, h) * 1.03, Math.max(2 * R, h * Math.cos(HAUTE) + 2 * R * Math.sin(HAUTE)) * 1.03]; sujet.geometry = g;
      const c = g.attributes.color, moy = [0, 0, 0]; for (let i = 0; i < c.count; i++) { moy[0] += c.getX(i); moy[1] += c.getY(i); moy[2] += c.getZ(i); } fond.uniforms.m.value.setRGB(moy[0] / c.count * 0.8, moy[1] / c.count * 0.8, moy[2] / c.count * 0.8);
      for (let q = 0; q < 2; q++) { const t = k * 2 + q, x = (t % COL) * T, y = Math.floor(t / COL) * T, s = S[q] / 2, a = q ? HAUTE : 0; cam.left = cam.bottom = -s; cam.right = cam.top = s; cam.near = 0.1; cam.far = 200; cam.position.set(0, yc + Math.sin(a) * 100, Math.cos(a) * 100); cam.up.set(0, 1, 0); cam.lookAt(0, yc, 0); cam.updateProjectionMatrix(); rt.viewport.set(x, y, T, T); rt.scissor.set(x, y, T, T); gl.setRenderTarget(rt); gl.clearDepth(); gl.render(sc, cam); }
      this.index.set(m.nom + m.v, [k, S[0], S[1], yc]);
    });
    rt.scissorTest = false; rt.viewport.set(0, 0, W, H); gl.setRenderTarget(av); gl.autoClear = auto; gl.shadowMap.enabled = om; mat.dispose(); fond.dispose();
    const g = new THREE.InstancedBufferGeometry(), p = new THREE.PlaneGeometry(1, 1); g.setAttribute('position', p.attributes.position); g.setAttribute('normal', p.attributes.normal); g.setIndex(p.index);
    this.A = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); this.B = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); this.C = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); for (const [n, a] of [['aA', this.A], ['aB', this.B], ['aC', this.C]]) { a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); } g.instanceCount = 0;
    const grille = `vec2(${COL.toFixed(1)}, ${L.toFixed(1)})`;
    const me = matiere({ couleurs: false, double: true, trans: 0.75, douce: 0.42, cle: 'lointains', uniformes: { uImgC: { value: rt.textures[0] }, uImgN: { value: rt.textures[1] } },
      parsV: 'attribute vec4 aA, aB, aC; varying vec2 vIm; varying vec3 vTon, vDr, vAv;',
      debutV: `
        vec3 cen = aA.xyz + vec3(0., aC.w * aA.w, 0.), vv = cameraPosition - cen; float pit = atan(vv.y, length(vv.xz)); float hau = step(.45, pit); vec3 av = normalize(vec3(vv.x, 0., vv.z) + 1e-4), dr = vec3(av.z, 0., -av.x); float pp = hau > .5 ? pit : max(pit, 0.) * .5; vec3 mon = vec3(-av.x * sin(pp), cos(pp), -av.z * sin(pp));
        float sg = aC.x < 0. ? -1. : 1.; float tu = (abs(aC.x) - 1.) * 2. + hau; float S = mix(aC.y, aC.z, hau) * aA.w; transformed = cen + (dr * position.x + mon * position.y) * S; vec2 q0 = vec2(position.x * sg + .5, position.y + .5); vIm = (vec2(mod(tu, ${COL.toFixed(1)}), floor(tu / ${COL.toFixed(1)})) + mix(vec2(.012), vec2(.988), q0)) / ${grille}; vTon = aB.rgb; vDr = dr * sg; vAv = av;`,
      parsF: 'uniform sampler2D uImgC, uImgN; varying vec2 vIm; varying vec3 vTon, vDr, vAv;',
      fragment: 'vec4 im = texture2D(uImgC, vIm), inn = texture2D(uImgN, vIm); float ai = smoothstep(.26, .52, im.a); if (ai < .12) discard; diffuseColor = vec4(im.rgb * im.rgb * vTon, ai); gOcc = inn.a; vec3 nl_ = inn.xyz * 2. - 1.; vec3 nW = normalize(vDr * nl_.x + vec3(0., 1., 0.) * nl_.y + vAv * nl_.z);',
      normale: '\n normal = normalize((viewMatrix * vec4(nW, 0.)).xyz);' });
    me.alphaToCoverage = true; this.mesh = new THREE.Mesh(g, me); this.mesh.frustumCulled = false; this.mesh.matrixAutoUpdate = false; this.mesh.name = 'lointains';
  }
  debut() { this.n = 0; }
  poser(i) { const n = this.n; if (n >= this.cap) return; this.n++; const a = this.A.array, b = this.B.array, c = this.C.array, q = n * 4, d = i.im; a[q] = i.x; a[q + 1] = i.y; a[q + 2] = i.z; a[q + 3] = i.e; b[q] = i.c[0]; b[q + 1] = i.c[1]; b[q + 2] = i.c[2]; c[q] = d[0]; c[q + 1] = d[1]; c[q + 2] = d[2]; c[q + 3] = d[3]; }
  fin() { this.mesh.geometry.instanceCount = this.n; this.mesh.visible = this.n > 0; for (const t of [this.A, this.B, this.C]) { t.clearUpdateRanges(); t.addUpdateRange(0, this.n * 4); t.needsUpdate = true; } }
}
