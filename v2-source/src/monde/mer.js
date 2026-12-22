/* La mer, le lac, la rivière et la cascade. */
import * as THREE from 'three';
import { G } from '../noyau/etat.js';
import { lisse, lerp, clamp } from '../noyau/util.js';
import { ile, cote, bruitCPU, hauteur, eauDouce } from './donnees.js';
import { U, COMMUN, OMBRES, RIVAGE, HOULE, ONDES } from './glsl.js';

/* ---- la même mer, côté processeur : barque, flotteurs, pas dans l'eau */
const fract = x => x - Math.floor(x);
const calme = (x, z) => { const l = U.uLagune.value; return lisse(l.z, l.z + 14, Math.hypot(x - l.x, z - l.y)); };
const phaseRive = (x, z, s) => U.uT.value / 9.5 + s / 21 + bruitCPU(x * 0.0019, z * 0.0019) * 3.2;
const nappe = f => (f < 0.3 ? Math.sin(f / 0.3 * 1.5708) : 0.5 + 0.5 * Math.cos((f - 0.3) / 0.7 * Math.PI));
export function niveauMer(x, z) {
  const s = -cote(x, z), cal = calme(x, z), H = U.uHoule.value, amp = 0.55 + 0.65 * H; let h = 0;
  for (const o of ONDES) { const q = Math.sin(x * o.kx + z * o.kz - U.uT.value * o.w); h += o.h * (0.5 * (q + 1) * (q + 1) - 0.75); }
  h *= H * lisse(4, 90, s) * cal;
  const f = fract(phaseRive(x, z, s)), pr = Math.exp(-f * 6.5) + lisse(0.9, 1, f), env = lisse(52, 20, s) * lisse(-2, 7, s) * cal;
  return h + pr * env * 0.62 * amp - env * 0.12 + lerp(-0.10, 0.34, nappe(fract(phaseRive(x, z, 0)))) * amp * lerp(0.12, 1, cal) * lisse(16, 1, s);
}
/** surface de l'eau sous (x, z), mer ou eau douce ; null s'il n'y en a pas */
export function surfaceEau(x, z) { const d = eauDouce(x, z); if (d !== null) return d; const n = niveauMer(x, z); return hauteur(x, z) < n ? n : null; }
/** arrivée de la vague sur la plage : 0 à 1, pour caler le son du ressac */
export const ressac = (x, z) => { const f = fract(phaseRive(x, z, 0)); return f < 0.3 ? f / 0.3 : 1 - (f - 0.3) / 0.7; };

const EAU_F = /* glsl */`
uniform sampler2D uEauTex, uEcume; uniform vec2 uRideau; uniform vec3 uJoueur; uniform float uReflets; float uIle = 1.;
/* relief de l'île reflété : on marche le long du rayon au-dessus de la carte des hauteurs */
vec3 reflet(vec3 p, vec3 r){
  vec3 rc = normalize(vec3(r.x, max(r.y, .0) * .85 + .15, r.z)); r.y = max(r.y, .02); r = normalize(r); vec3 c = couleurCiel(rc); /* les facettes des vagues renvoient surtout le ciel, peu la brume de l'horizon */
  if (uReflets > .5) { float s = 3.; float t = 0.;
    for (int i = 0; i < 14; i++) { vec3 q = p + r * s; vec2 u = q.xz / 1200. + .5; if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) break; float h = texture2D(uRelief, u).r; if (h > .8 && h + 5. > q.y) { t = smoothstep(0., 11., h + 5. - q.y) * exp(-s / 340.) * uIle; c = mix(c, mix(mix(vec3(.055, .10, .045), vec3(.17, .16, .14), smoothstep(35., 80., h)) * (uSoleilCol * .75 + uZenith * .7), c, sat(s / 700.)), t); break; } s = s * 1.36 + 2.; } }
  return c;
}
vec3 eclats(vec3 n, vec3 v, float puissance){ vec3 h = normalize(uSoleil + v); return uSoleilCol * pow(max(dot(n, h), 0.), puissance); }
`;

export class Mer {
  constructor(scene) {
    const L = ile.info.lieux.lagune; U.uLagune.value.set(L[0], L[2], 46);
    this.uReflets = { value: 1 };
    // anneaux de plus en plus larges autour de la caméra, jusqu'à l'horizon
    const S = 176, rs = [0]; let r = 0.55; while (r < 5200) { rs.push(r); r += Math.max(0.55, r * 0.042); }
    const pos = [], idx = []; for (const q of rs) for (let i = 0; i < S; i++) { const a = i / S * Math.PI * 2; pos.push(Math.cos(a) * q, 0, Math.sin(a) * q); }
    for (let j = 0; j < rs.length - 1; j++) for (let i = 0; i < S; i++) { const a = j * S + i, b = j * S + (i + 1) % S, c = a + S, d = b + S; idx.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
    this.mat = new THREE.ShaderMaterial({
      transparent: true, forceSinglePass: true, side: THREE.DoubleSide, depthWrite: true, uniforms: { ...U, uReflets: this.uReflets, uCentre: { value: new THREE.Vector2() }, uTrou: { value: new THREE.Vector4(0, 0, 0, 0) }, uTrouCap: { value: 0 } },
      vertexShader: COMMUN + RIVAGE + HOULE + /* glsl */`
        uniform vec2 uCentre; varying vec3 vP; varying float vPas;
        void main(){ vec3 p = position; p.xz += uCentre; float d = length(position.xz); vPas = max(.55, d * .042); vec3 h; float s, c, f; p.y = hauteurMer(p.xz, vPas, h, s, c, f); if (d > 900.) p.y = mix(p.y, 0., smoothstep(900., 1400., d)); vP = p; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      fragmentShader: COMMUN + OMBRES + RIVAGE + HOULE + EAU_F + /* glsl */`
        varying vec3 vP; varying float vPas; uniform vec4 uTrou; uniform float uTrouCap;
        void main(){
          if (uTrou.z > 0.) { vec2 q = vP.xz - uTrou.xy; float c = cos(uTrouCap), s = sin(uTrouCap); q = vec2(c * q.x - s * q.y, s * q.x + c * q.y); if (pow(abs(q.x) / uTrou.z, 2.) + pow(abs(q.y) / uTrou.w, 2.2) < 1.) discard; }
          vec3 V = cameraPosition - vP; float dist = length(V); V /= dist;
          vec3 h; float s, crete, ph; float yy = hauteurMer(vP.xz, max(.55, dist * .012), h, s, crete, ph);
          vec2 q = vP.xz / 1200. + .5; bool dedans = q.x > 0. && q.x < 1. && q.y > 0. && q.y < 1.; float fond = dedans ? texture2D(uRelief, q).r : -45.; if (dedans) fond = mix(fond, -45., smoothstep(.46, .5, max(abs(q.x - .5), abs(q.y - .5))));
          float prof = max(vP.y - fond, 0.); float loin = smoothstep(30., 420., dist);
          /* normale : houle + rides qui défilent avec le vent */
          vec2 r1 = texture2D(uEauTex, (vP.xz - uRideau * 1.6) * .061).rg - .5, r2 = texture2D(uEauTex, (vP.zx + uRideau.yx * .9) * .023).rg - .5, r3 = texture2D(uEauTex, (vP.xz - uRideau * .6) * .0062).rg - .5;
          vec2 rides = r1 * .50 * (1. - loin) + r2.yx * .55 * (1. - loin * .6) + r3 * .5; rides *= mix(.35, 1., smoothstep(0., 2.5, prof)) * (.45 + .75 * uVent.z);
          vec2 pv = vec2(0.); if (crete > .01) { float e = .8; vec3 a_; float b_, c1, d_; float hx = hauteurMer(vP.xz + vec2(e, 0.), 1., a_, b_, c1, d_), hz = hauteurMer(vP.xz + vec2(0., e), 1., a_, b_, c1, d_); pv = (vec2(hx, hz) - yy) / e; } else pv = h.yz * smoothstep(4., 90., s) * calme(vP.xz);
          vec3 N = normalize(vec3(-pv.x - rides.x, 1., -pv.y - rides.y));
          if (!gl_FrontFacing == (cameraPosition.y > vP.y)) N = N;
          if (uSousEau > .5) { /* plafond vu d'en dessous */
            float f = max(dot(-V, N), 0.); vec3 c = fondMarin(-1.) * 1.7; float fen = smoothstep(.62, .80, f + (rides.x + rides.y) * .4); c = mix(c, uMilieu * .75 + uSoleilCol * .10, fen); c += uSoleilCol * pow(max(dot(-V, normalize(uSoleil + vec3(rides.x, 0., rides.y) * 1.4)), 0.), 48.) * 2.2; float ca = min(texture2D(uEcume, vP.xz * .07 + uT * .015).b, texture2D(uEcume, vP.xz * .09 - uT * .012).b); c += uSoleilCol * ca * .4; gl_FragColor = vec4(brumer(c, vP), .96); return; }
          float ombre = ombreLointaine(vP); vec3 lum = uSoleilCol * ombre;
          /* couleur : turquoise sur le sable, bleu franc au large ; crêtes traversées par la lumière */
          float k = 1. - exp(-prof * .20); vec3 clair = vec3(.050, .62, .54), moyen = vec3(.006, .300, .335), noir = vec3(.004, .125, .180); vec3 eau = mix(clair, moyen, smoothstep(.0, .55, k)); eau = mix(eau, noir, smoothstep(.45, 1., k));
          float jour = .25 + .75 * max(uSoleil.y, 0.); vec3 col = eau * (lum * .62 * jour + uZenith * .55 + uMilieu * .22 + .012);
          float trav = pow(sat(dot(-V, uSoleil) * .5 + .5), 3.) * sat(yy * 1.1 + .22); col += vec3(.015, .46, .37) * lum * trav * .60; col += vec3(.02, .30, .25) * lum * crete * .5;
          uIle = .12 + .88 * smoothstep(70., 12., s); vec3 R = reflect(-V, N); float fr = .02 + .98 * pow(1. - max(dot(V, N), 0.), 5.); fr = mix(fr, min(fr, .42), loin); fr = min(fr, .24 + .48 * smoothstep(-.06, .30, dot(V, N)) * smoothstep(-.05, .16, R.y)); vec3 ref = reflet(vP, R); /* à fleur d'eau, un rayon rasant rencontre une autre vague, pas l'horizon */ float lr = dot(ref, vec3(.3, .6, .1)); ref = max(mix(vec3(lr), ref, 1.12), 0.); col = col * (1. - fr * .62) + ref * fr * .80;
          /* traînée de lumière et scintillements */
          vec3 Ng = normalize(vec3(N.x * 1.3, 1., N.z * 1.3)); col += eclats(Ng, V, 140.) * .55 * ombre; float sc = texture2D(uEauTex, (vP.xz + uRideau) * .13).b * texture2D(uEauTex, (vP.zx - uRideau * 1.3) * .171).b; col += eclats(Ng, V, 22.) * smoothstep(.40, .52, sc) * 1.7 * ombre * (1. - smoothstep(12., 90., dist));
          /* écume : moutons au large, crête qui casse, dentelle qui se défait, liseré au bord */
          vec2 de = rides * .10; float toile = texture2D(uEcume, vP.xz * .032 + uRideau * .02 + de).r, dent = texture2D(uEcume, vP.xz * .115 + de).g, dent2 = texture2D(uEcume, vP.xz * .27 - de).g;
          float cal = calme(vP.xz); float pl = texture2D(uBruit, vP.xz * .0047 - uVentPos * .0004).g; float trn = smoothstep(.02, .52, h.x + .16 * uVent.z - .06 + (pl - .5) * .5); float ec = dent * dent * trn * trn * (.25 + .75 * smoothstep(.40, .72, pl)) * .42 * (1. - loin * .2) + toile * trn * .16 * (1. - loin);
          float mouton = smoothstep(.62, .95, h.x + (dent - .5) * .3) * smoothstep(.45, .9, uVent.z); ec = max(ec, mouton * dent * 1.2 * (1. - loin * .5));
          float casse = smoothstep(26., 9., s) * smoothstep(-3., 2., s) * cal; float front = smoothstep(.84, .96, ph) + smoothstep(.16, .0, ph); float tr = smoothstep(.55, .02, ph); ec = max(ec, casse * (front * smoothstep(.15, .5, dent + .35) + tr * tr * dent * 1.15)); ec = max(ec, smoothstep(46., 26., s) * step(2., s) * cal * smoothstep(.93, .995, ph) * dent * .8);
          float np = fract(phaseRive(vP.xz, 0.)); float retrait = np < .3 ? 1. : 1. - (np - .3) / .7; float bord = smoothstep(.16, .03, prof) * step(.0, prof); ec = max(ec, bord * (.55 + .6 * dent2)); ec = max(ec, smoothstep(.75, .1, prof) * retrait * dent * .95 * mix(.4, 1., cal));
          ec = sat(ec); vec3 blanc = (lum * .92 + uZenith * .30 + uHorizon * .22 + .02) * vec3(.93, .97, 1.); col = mix(col, blanc, ec * .93);
          float al = 1. - exp(-prof * .62 / max(V.y * .6 + .4, .3)); al = max(al, fr * .9); al = max(al, ec); al *= smoothstep(.0, .035, prof); if (!dedans) al = 1.; al = max(al, smoothstep(260., 520., dist) * step(.05, prof)); if (al < .004) discard;
          gl_FragColor = vec4(brumer(col, vP), sat(al));
        }`
    });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 10; scene.add(this.mesh);
    this.eauxDouces(scene);
  }
  /** creuse la mer à l'intérieur de la coque de la barque */
  trou(x, z, cap, demiLarg, demiLong) { this.mat.uniforms.uTrou.value.set(x, z, demiLarg, demiLong); this.mat.uniforms.uTrouCap.value = cap; }

  eauxDouces(scene) {
    const uni = { ...U, uReflets: this.uReflets };
    const VS = COMMUN + 'attribute vec3 flux; varying vec3 vP; varying vec3 vF; void main(){ vP = (modelMatrix * vec4(position, 1.)).xyz; vF = flux; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }';
    const FS = COMMUN + OMBRES + RIVAGE + HOULE + EAU_F + /* glsl */`
      varying vec3 vP; varying vec3 vF; uniform vec4 uCascade;
      void main(){
        vec3 V = cameraPosition - vP; float dist = length(V); V /= dist; float fond = texture2D(uRelief, vP.xz / 1200. + .5).r; float prof = max(vP.y - fond, 0.); vec2 fl = vF.xy; float vit = length(fl);
        float a = fract(uT * .32), b = fract(uT * .32 + .5), m = abs(a * 2. - 1.); vec2 p = vP.xz; vec2 ra = texture2D(uEauTex, (p - fl * a * 3.) * .15).rg, rb = texture2D(uEauTex, (p - fl * b * 3.) * .15 + .37).rg; vec2 r = mix(ra, rb, m) - .5; vec2 rv = texture2D(uEauTex, (p - uRideau) * .05).rg - .5;
        float dc = length(vP.xz - uCascade.xy); vec2 onde = normalize(vP.xz - uCascade.xy + 1e-3) * sin(dc * 2.2 - uT * 6.) * smoothstep(26., 4., dc) * .20;
        vec3 N = normalize(vec3(-(r.x * (.22 + vit * .35) + rv.x * .16 + onde.x), 1., -(r.y * (.22 + vit * .35) + rv.y * .16 + onde.y))); float ombre = ombreLointaine(vP); vec3 lum = uSoleilCol * ombre;
        vec3 eau = mix(vec3(.075, .40, .30), vec3(.012, .115, .135), 1. - exp(-prof * .33)); vec3 col = eau * (lum * .5 + uZenith * .5 + uMilieu * .2 + .01); float fr = .02 + .98 * pow(1. - max(dot(V, N), 0.), 5.); col = mix(col, reflet(vP, reflect(-V, N)), fr * .9); col += eclats(N, V, 180.) * .8 * ombre;
        float da = texture2D(uEcume, (p - fl * a * 3.) * .21).g, db = texture2D(uEcume, (p - fl * b * 3.) * .21 + .3).g, dent = mix(da, db, m); float ec = smoothstep(.55, 1.6, vit) * dent * 1.1 + smoothstep(.20, .03, prof) * (.35 + .5 * dent) * step(.001, prof); ec = max(ec, smoothstep(9., 2., dc) * (.5 + dent)); ec = max(ec, smoothstep(20., 7., dc) * dent * .7); ec = sat(ec * vF.z);
        col = mix(col, (lum * .9 + uZenith * .3 + uHorizon * .2 + .02) * vec3(.93, .98, 1.), ec * .9); float al = max(max(1. - exp(-prof * .9), fr), ec) * smoothstep(.0, .04, prof) * vF.z; if (al < .01) discard; gl_FragColor = vec4(brumer(col, vP), al);
      }`;
    const casc = ile.info.torrent.at(-1), dirC = new THREE.Vector2(0.67, 0.74).normalize();
    // la chute suit le bord de la falaise, toujours un peu devant la roche
    const bord = y => { let s = -1; for (let q = -1; q < 16; q += 0.25) { let h = -1e9; for (const u of [-2.4, -1.2, 0, 1.2, 2.4]) h = Math.max(h, hauteur(casc[0] + dirC.x * q - dirC.y * u, casc[2] + dirC.y * q + dirC.x * u)); if (h > y) s = q + 0.25; } return s; };
    const sH = bord(casc[1] - 0.5), HC = casc[1] - ile.info.altLac, profil = [[-1.5, casc[1] + 0.02]]; for (let k = 1; k <= 5; k++) profil.push([-1.5 + (sH + 1.5) * k / 5, casc[1] + 0.02 - 0.05 * k]); for (let k = 1; k <= 24; k++) { const t = (k / 24) ** 1.5, y = casc[1] - 0.25 - (HC + 0.35) * t; profil.push([Math.max(profil.at(-1)[0] + 0.02, bord(y) + 0.45, sH + 2.6 * Math.sqrt(t)), y]); } this.profil = profil;
    const sB = profil.at(-1)[0]; this.cascade = { x: casc[0] + dirC.x * sB, z: casc[2] + dirC.y * sB, haut: casc[1], bas: ile.info.altLac }; uni.uCascade = { value: new THREE.Vector4(this.cascade.x, this.cascade.z, 0, 0) };
    const mat = this.matDouce = new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, uniforms: uni, vertexShader: VS, fragmentShader: FS });
    // lac
    const L = ile.info.lieux.lac, gl = new THREE.CircleGeometry(80, 64, 0, Math.PI * 2); gl.rotateX(-Math.PI / 2); gl.setAttribute('flux', new THREE.BufferAttribute(new Float32Array(gl.attributes.position.count * 3).map((_, i) => (i % 3 === 2 ? 1 : 0)), 3)); const lac = new THREE.Mesh(gl, mat); lac.position.set(L[0], ile.info.altLac, L[2]); lac.renderOrder = 9; scene.add(lac); this.lac = lac;
    // rubans : rivière et torrent, le courant suit la pente
    const ruban = (pts, larg) => {
      const pos = [], fl = [], idx = [], n = pts.length, C = 6;
      for (let i = 0; i < n; i++) { const p = pts[i], a = pts[Math.max(i - 1, 0)], b = pts[Math.min(i + 1, n - 1)]; let tx = b[0] - a[0], tz = b[2] - a[2]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l; const chute = clamp((a[1] - b[1]) / l * 4, 0, 2.4), v = 0.5 + chute, bout = lisse(0, 3, i) * lisse(0, 3, n - 1 - i); for (let k = 0; k <= C; k++) { const s = (k / C - 0.5) * 2 * larg; pos.push(p[0] - tz * s, p[1], p[2] + tx * s); fl.push(tx * v, tz * v, Math.max(bout, 0.02)); } }
      for (let i = 0; i < n - 1; i++) for (let k = 0; k < C; k++) { const a = i * (C + 1) + k; idx.push(a, a + 1, a + C + 1, a + 1, a + C + 2, a + C + 1); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('flux', new THREE.Float32BufferAttribute(fl, 3)); g.setIndex(idx); const m = new THREE.Mesh(g, mat); m.renderOrder = 9; scene.add(m); return m;
    };
    ruban(ile.info.riviere.filter(p => p[1] > 0.05), 6.2); ruban(ile.info.torrent, 3.4);
    // cascade : nappe courbe et embruns
    const c = this.cascade, dir = dirC, g = new THREE.PlaneGeometry(1, 1, 14, profil.length - 1), P = g.attributes.position;
    for (let i = 0; i < P.count; i++) { const u = P.getX(i), [s, y] = profil[Math.floor(i / 15)], t = Math.max(0, (c.haut - 0.2 - y) / HC), larg = 5.4 + 2.4 * t, av = s + 0.7 * Math.cos(u * 3.1) * Math.min(1, t * 4); P.setXYZ(i, casc[0] + dir.x * av - dir.y * u * larg, y, casc[2] + dir.y * av + dir.x * u * larg); }
    g.computeVertexNormals(); const nappeC = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, uniforms: uni, vertexShader: 'varying vec3 vP; varying vec2 vU; void main(){ vU = uv; vec4 p = modelMatrix * vec4(position, 1.); vP = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
      fragmentShader: COMMUN + OMBRES + `uniform sampler2D uEcume, uEauTex; varying vec3 vP; varying vec2 vU; void main(){ float t = 1. - vU.y; float v = uT * 1.05; float a = texture2D(uEcume, vec2(vU.x * .55, t * .42 - v * .42)).g, b = texture2D(uEcume, vec2(vU.x * 1.4 + .3, t * .75 - v * .62)).g, f = texture2D(uBruit, vec2(vU.x * 2.2, t * .22 - v * .30)).b; float bl = smoothstep(.25, .8, f * .7 + a * .5 + b * .35 + t * .25); float o = ombreLointaine(vP); vec3 L = uSoleilCol * o; vec3 c = mix(vec3(.10, .42, .40) * (L * .5 + uZenith * .6), (L * .85 + uZenith * .35 + uHorizon * .25), bl); float bd = smoothstep(0., .16, vU.x + (f - .5) * .12) * smoothstep(1., .84, vU.x + (b - .5) * .12); gl_FragColor = vec4(brumer(c, vP), bd * (.62 + .38 * bl) * smoothstep(0., .03, t)); }` })); nappeC.renderOrder = 11; scene.add(nappeC);
    const n = 90, pp = new Float32Array(n * 3), ge = new THREE.BufferGeometry(); for (let i = 0; i < n; i++) { pp[i * 3] = Math.random(); pp[i * 3 + 1] = Math.random(); pp[i * 3 + 2] = Math.random(); } ge.setAttribute('position', new THREE.BufferAttribute(pp, 3));
    const emb = new THREE.Points(ge, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...uni, uB: { value: new THREE.Vector3(c.x + dir.x * 0.8, c.bas, c.z + dir.y * 0.8) } }, vertexShader: 'uniform float uT; uniform vec3 uB; varying float a; varying vec3 vP; void main(){ float t = fract(position.y + uT * (.10 + .08 * position.z)); float an = position.x * 6.283; vec3 p = uB + vec3(cos(an) * (1.5 + 5.5 * t), 0.2 + 5.5 * t * (1.2 - t) , sin(an) * (1.5 + 5.5 * t)); vP = p; vec4 m = viewMatrix * vec4(p, 1.); a = smoothstep(0., .2, t) * smoothstep(1., .4, t) * smoothstep(2., 9., -m.z) * .75; gl_Position = projectionMatrix * m; gl_PointSize = min(900. * (.8 + t) / -m.z, 220.); }', fragmentShader: COMMUN + 'varying float a; varying vec3 vP; void main(){ float r = length(gl_PointCoord - .5) * 2.; float k = exp(-r * r * 3.) - .05; gl_FragColor = vec4(brumer(uSoleilCol * .7 + uZenith * .5 + uHorizon * .2, vP), max(k, 0.) * a * .16); }' })); emb.frustumCulled = false; emb.renderOrder = 12; scene.add(emb);
  }
  maj(cam) { const c = this.mat.uniforms.uCentre.value; c.set(Math.round(cam.position.x / 2) * 2, Math.round(cam.position.z / 2) * 2); this.matDouce.uniforms.uReflets = this.uReflets; }
}
