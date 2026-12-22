/* Rendu : cible HDR multi-échantillonnée, halo, rayons, étalonnage. Résolution ajustée pour rester fluide. */
import * as THREE from 'three';
import { G } from './etat.js';
import { clamp, lerp } from './util.js';
import { U } from '../monde/glsl.js';

export const QUALITES = {
  basse:   { px: 0.8, msaa: 0, ombre: 1024, rayon: 40, herbe: 0.35, veg: 0.7, reflets: 0, halo: 1, rayons: 0 },
  moyenne: { px: 1.0, msaa: 2, ombre: 2048, rayon: 50, herbe: 0.7, veg: 1.0, reflets: 1, halo: 1, rayons: 1 },
  haute:   { px: 1.5, msaa: 4, ombre: 2048, rayon: 60, herbe: 1.0, veg: 1.3, reflets: 1, halo: 1, rayons: 1 },
};
const PLEIN = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }';

export class Rendu {
  constructor(canvas) {
    const r = this.gl = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false });
    r.toneMapping = THREE.NoToneMapping; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false; r.shadowMap.autoUpdate = false;
    this.q = QUALITES.moyenne; this.echelle = 1; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = true; this.cam = new THREE.PerspectiveCamera(72, 1, 0.06, 6000); this.cam.rotation.order = 'YXZ';
    this.sceneMain = new THREE.Scene(); this.camMain = new THREE.PerspectiveCamera(58, 1, 0.02, 8); // bras et objets tenus, dessinés par-dessus le monde
    this.pq = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.pq.frustumCulled = false; this.sp = new THREE.Scene(); this.sp.add(this.pq); this.co = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const sm = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: PLEIN, fragmentShader: f, depthTest: false, depthWrite: false });
    this.mBas = sm({ t: { value: null }, px: { value: new THREE.Vector2() }, seuil: { value: 0 } }, `varying vec2 v; uniform sampler2D t; uniform vec2 px; uniform float seuil; void main(){ vec3 c = texture2D(t, v).rgb * 4.; c += texture2D(t, v + px).rgb + texture2D(t, v - px).rgb + texture2D(t, v + vec2(px.x, -px.y)).rgb + texture2D(t, v - vec2(px.x, -px.y)).rgb; c /= 8.; if (seuil > 0.) { c = min(c, vec3(14.)); float l = max(c.r, max(c.g, c.b)); c *= smoothstep(seuil * .72, seuil * 1.7, l); } gl_FragColor = vec4(c, 1.); }`);
    this.mHaut = sm({ t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 0.65 } }, `varying vec2 v; uniform sampler2D t, b; uniform vec2 px; uniform float k; void main(){ vec3 c = texture2D(t, v + vec2(-2. * px.x, 0.)).rgb + texture2D(t, v + vec2(2. * px.x, 0.)).rgb + texture2D(t, v + vec2(0., 2. * px.y)).rgb + texture2D(t, v - vec2(0., 2. * px.y)).rgb; c += 2. * (texture2D(t, v + px).rgb + texture2D(t, v - px).rgb + texture2D(t, v + vec2(px.x, -px.y)).rgb + texture2D(t, v + vec2(-px.x, px.y)).rgb); gl_FragColor = vec4(c / 12. * k + texture2D(b, v).rgb, 1.); }`);
    this.mRay = sm({ t: { value: null }, d: { value: null }, s: { value: new THREE.Vector3() } }, `varying vec2 v; uniform sampler2D t, d; uniform vec3 s; void main(){ vec2 p = v, k = (s.xy - v) / 22.; vec3 c = vec3(0.); float w = 1.; float j = fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(.0671, .00584)))); p += k * j; for (int i = 0; i < 20; i++) { float z = step(.99999, texture2D(d, p).r); vec3 q = min(texture2D(t, p).rgb, vec3(3.)); c += q * z * w; w *= .93; p += k; } gl_FragColor = vec4(c / 20. * s.z, 1.); }`);
    this.uFin = { t: { value: null }, h: { value: null }, ry: { value: null }, expo: { value: 1 }, uT: U.uT, uNuit: U.uNuit, uSousEau: U.uSousEau, kh: { value: 0.09 }, kr: { value: 1 }, noir: { value: 0 }, bleu: { value: 0 }, vig: { value: 1 }, px: { value: new THREE.Vector2() }, flou: { value: 0 }, asp: { value: 1 }, hublot: { value: 0 }, lunette: { value: 0 }, paup: { value: 0 } };
    this.mFin = sm(this.uFin, `varying vec2 v; uniform sampler2D t, h, ry; uniform float expo, uT, uNuit, uSousEau, kh, kr, noir, bleu, vig, flou, asp, hublot, lunette, paup; uniform vec2 px;
      vec3 courbe(vec3 c){ /* conserve la teinte des couleurs vives, adoucit seulement les hautes lumières */ float p = max(c.r, max(c.g, c.b)); if (p > .62) { float n = .62 + .38 * (1. - exp(-(p - .62) / .62)); c *= n / p; float g = 1. - 1. / (.22 * (p - n) + 1.); c = mix(c, vec3(n), g); } return c; }
      vec3 srgb(vec3 c){ return mix(c * 12.92, 1.055 * pow(max(c, 0.), vec3(1. / 2.4)) - .055, step(.0031308, c)); }
      void main(){
        vec2 q = v; if (uSousEau > .5) q += vec2(sin(q.y * 22. + uT * 1.7), cos(q.x * 19. + uT * 1.4)) * .0016;
        vec2 e = (v - .5) * vec2(asp, 1.); float r = length(e);
        if (hublot > 0.) { float k = smoothstep(.36, .52, r * .80) * hublot; q += (v - .5) * k * .05; } if (lunette > 0.) q = .5 + (v - .5) * (1. + .10 * r * r * lunette);
        vec3 c = texture2D(t, q).rgb;
        if (flou > 0.) { for (int i = 0; i < 10; i++) { float a = float(i) * 2.4, d = sqrt(float(i) + .5) * flou * 5.; c += texture2D(t, q + vec2(cos(a), sin(a)) * d * px).rgb; } c /= 11.; }
        c += texture2D(h, q).rgb * kh + texture2D(ry, q).rgb * kr; c *= expo;
        c = courbe(c); float l = dot(c, vec3(.2126, .7152, .0722));
        /* ombres froides, lumières chaudes */ c = mix(c, c * mix(vec3(.90, .98, 1.16), vec3(1.045, 1.0, .945), smoothstep(.02, .52, l)), .85);
        c = mix(vec3(l), c, 1.10 - .22 * uNuit); c = srgb(c); c = mix(c, c * c * (3. - 2. * c), .26);
        c *= 1. - vig * .30 * smoothstep(.45, 1.05, length((v - .5) * vec2(1.15, 1.)));
        c = mix(c, vec3(.05, .24, .32), bleu);
        if (hublot > 0.) { float r = r * .80; float m = smoothstep(.470, .462, r); float an = smoothstep(.462, .474, r) * smoothstep(.535, .522, r); float lz = .5 + .5 * dot(normalize(e + 1e-4), normalize(vec2(-.5, .8))); vec3 lai = mix(vec3(.20, .11, .04), vec3(.86, .62, .28), pow(lz, 1.6)) * (.7 + .3 * sin(r * 520.)); float ang = atan(e.y, e.x) * 12. / 6.2832; float vis = smoothstep(.17, .13, length(vec2(fract(ang) - .5, (r - .499) * 26.))); lai = mix(lai, vec3(.95, .78, .45) * (.55 + .6 * lz), vis); vec3 w = mix(vec3(.022, .020, .022), lai, an); c = mix(c, w, (1. - m) * hublot); }
        if (lunette > 0.) { float m = smoothstep(.476, .462, r); c = mix(c, vec3(.015, .012, .010) + vec3(.22, .15, .07) * smoothstep(.02, .0, abs(r - .486)), (1. - m) * lunette); c *= 1. - .35 * lunette * smoothstep(.30, .47, r); }
        if (paup > 0.) { float o = (1. - paup) * .72; float y = abs(v.y - .5) + .10 * pow(abs(v.x - .5) * 2., 2.); c *= smoothstep(o + .015, o - .10, y); }
        c *= 1. - noir; c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255.;
        gl_FragColor = vec4(c, 1.);
      }`);
    this.mesures = { n: 0, s: 0, stable: 0 }; this.tailler();
  }
  cible(w, h, o = {}) { return new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o }); }
  tailler() {
    const w = innerWidth, h = innerHeight, p = Math.min(devicePixelRatio || 1, this.q.px) * this.echelle; this.gl.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); this.gl.setSize(w, h, false); this.cam.aspect = this.camMain.aspect = w / h; this.cam.updateProjectionMatrix(); this.camMain.updateProjectionMatrix();
    const W = Math.max(320, Math.round(w * p)), H = Math.max(180, Math.round(h * p)); if (this.rt && this.rt.width === W && this.rt.height === H && this.rt.samples === this.q.msaa) return;
    for (const t of [this.rt, ...(this.chaine || []), ...(this.chaine2 || []), this.rtRay]) { t?.depthTexture?.dispose(); t?.dispose(); }
    this.rt = this.cible(W, H, { depthBuffer: true, samples: this.q.msaa }); this.rt.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType); this.chaine = []; this.chaine2 = []; let a = W >> 1, b = H >> 1; for (let i = 0; i < 5; i++) { this.chaine.push(this.cible(a, b)); this.chaine2.push(this.cible(a, b)); a = Math.max(a >> 1, 2); b = Math.max(b >> 1, 2); } this.rtRay = this.cible(W >> 2, H >> 2);
    this.uFin.px.value.set(1 / W, 1 / H); this.uFin.asp.value = w / h; this.hautPixels = H;
  }
  passe(m, cible) { this.pq.material = m; this.gl.setRenderTarget(cible); this.gl.render(this.sp, this.co); }
  qualite(nom, ciel) { this.nomQ = nom; this.q = QUALITES[nom]; this.echelle = 1; const s = ciel.soleil.shadow; if (s.mapSize.x !== this.q.ombre) { s.mapSize.set(this.q.ombre, this.q.ombre); s.map?.dispose(); s.map = null; } ciel.regler(this.q.rayon); this.gl.shadowMap.enabled = G.reglages.ombres; this.tailler(); }
  dessiner(ciel, avecMains) {
    const g = this.gl; g.info.reset(); this.gl.shadowMap.needsUpdate = G.image % 2 === 0 || this.ombreForcee; this.ombreForcee = false;
    g.setRenderTarget(this.rt); g.autoClear = false; g.setClearColor(0x000000, 0); g.clear(true, true, false); g.render(this.scene, this.cam);
    if (avecMains) { this.gl.shadowMap.needsUpdate = false; g.clearDepth(); g.render(this.sceneMain, this.camMain); }
    // halo
    let src = this.rt.texture, w = this.rt.width, h = this.rt.height; this.chaine.forEach((c, i) => { this.mBas.uniforms.t.value = src; this.mBas.uniforms.px.value.set(0.75 / w, 0.75 / h); this.mBas.uniforms.seuil.value = i === 0 ? 1.0 / this.expo() : 0; this.passe(this.mBas, c); src = c.texture; w = c.width; h = c.height; });
    let prec = this.chaine[4]; for (let i = 3; i >= 0; i--) { this.mHaut.uniforms.t.value = prec.texture; this.mHaut.uniforms.b.value = this.chaine[i].texture; this.mHaut.uniforms.px.value.set(0.5 / prec.width, 0.5 / prec.height); this.passe(this.mHaut, this.chaine2[i]); prec = this.chaine2[i]; }
    // rayons depuis le soleil quand il est dans le champ
    let kr = 0; if (this.q.rayons && U.uSousEau.value < 0.5) { const p = U.uDirSoleil.value.clone().multiplyScalar(1000).add(this.cam.position).project(this.cam), d = this.cam.getWorldDirection(new THREE.Vector3()).dot(U.uDirSoleil.value); if (d > 0.1 && U.uDirSoleil.value.y > -0.03) { kr = clamp((1.35 - Math.max(Math.abs(p.x), Math.abs(p.y))) * 2, 0, 1) * lerp(0.42, 0.16, clamp(U.uDirSoleil.value.y * 2, 0, 1)); this.mRay.uniforms.t.value = this.chaine[1].texture; this.mRay.uniforms.d.value = this.rt.depthTexture; this.mRay.uniforms.s.value.set(p.x * 0.5 + 0.5, p.y * 0.5 + 0.5, 1); if (kr > 0) this.passe(this.mRay, this.rtRay); } }
    this.uFin.t.value = this.rt.texture; this.uFin.h.value = this.chaine2[0].texture; this.uFin.ry.value = this.rtRay.texture; this.uFin.kr.value = kr; this.uFin.kh.value = 0.075 + 0.05 * U.uNuit.value; this.uFin.expo.value = this.expo(); this.passe(this.mFin, null); g.autoClear = true;
  }
  expo() { return (this.expoCiel ?? 1) * 1.06; }
  /** ajuste la résolution, puis la qualité en mode automatique, d'après le temps d'image réel */
  surveiller(dt, ciel) {
    const m = this.mesures; if (document.hidden || dt > 0.25) return; m.n++; m.s += dt; if (m.n < 90) return; const ms = m.s / m.n * 1000; m.n = m.s = 0; this.msMoyen = ms;
    if (this.figer) return;
    if (ms > 19.5) { m.stable = 0; if (this.echelle > 0.62) { this.echelle = Math.max(0.6, this.echelle - (ms > 28 ? 0.15 : 0.08)); this.tailler(); } else if (G.reglages.qualite === 'auto' && this.nomQ !== 'basse') { this.surQualite?.(this.nomQ === 'haute' ? 'moyenne' : 'basse'); } }
    else if (ms < 17.4) { m.stable++; if (m.stable > 4 && this.echelle < 1) { this.echelle = Math.min(1, this.echelle + 0.05); m.stable = 0; this.tailler(); } }
  }
}
