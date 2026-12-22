/* Le sol : 16 × 16 dalles à quatre niveaux de détail, une seule matière calculée dans le shader. */
import * as THREE from 'three';
import { ile, N, MAILLE, DEMI, TAILLE } from './donnees.js';
import { matiere } from './matiere.js';
import { SOL, RIVAGE, U } from './glsl.js';

const DALLES = 16, PAR = 64, PAS = [1, 2, 4, 8];

const MATIERE_SOL = /* glsl */`
  vec2 pq = vMonde.xz / 1200. + .5; vec4 rel = texture2D(uRelief, pq); vec4 bio = texture2D(uBiome, pq * (1025. / 1024.));
  vec3 nMonde = normalize(vec3(-rel.g, 1., -rel.b)); float raide = length(rel.gb);
  float n1 = texture2D(uBruit, vMonde.xz * .017).r, n2 = texture2D(uBruit, vMonde.xz * .061).g, n3 = texture2D(uBruit, vMonde.xz * .23).b;
  float detail = 1. - smoothstep(14., 60., dCam);
  vec3 ts = texture2D(uSolTex, vMonde.xz * .19).rgb, tg = texture2D(uSolTex, vMonde.xz * .31).rgb;
  /* herbe */
  vec3 herbe = teinteHerbe(vMonde.xz, bio); herbe *= 1. + (tg.g - .5) * .55 * detail + (n3 - .5) * .18;
  herbe = mix(herbe, HUMUS * (.8 + .6 * tg.g), smoothstep(.25, .8, bio.a) * .62);
  /* chemin de terre battue */
  float ch = smoothstep(.35, .62, bio.b + (n3 - .5) * .35 + (tg.g - .5) * .2 * detail); vec3 terre = TERRE * (.82 + .4 * n2) * (1. + (tg.b - .5) * .4 * detail);
  vec3 col = mix(herbe, terre, ch);
  /* roche : falaises et sommets, bancs de couleurs horizontaux */
  float hw = vMonde.y + (n1 - .5) * 9.; float banc = texture2D(uBruit, vec2(hw * .021, .37)).r;
  vec3 an = abs(nMonde); vec2 qr = an.x > an.z ? vMonde.zy : vMonde.xy; float gr = mix(texture2D(uSolTex, qr * .085).b, texture2D(uSolTex, vMonde.xz * .11).b, smoothstep(.55, .85, nMonde.y)); float gf = texture2D(uSolTex, qr * .33).b;
  vec3 roche = mix(ROCHE2, ROCHE, smoothstep(.32, .62, banc)) * (.62 + .75 * gr) * (1. + (gf - .5) * .5 * detail); roche = mix(roche, vec3(.42, .36, .27), smoothstep(.62, .8, n1) * .4);
  float rk = smoothstep(.62, .92, raide + (n2 - .5) * .42 + (gr - .5) * .25 + smoothstep(95., 150., vMonde.y) * .22);
  vec3 mousse = teinteHerbe(vMonde.xz, bio) * .8; roche = mix(roche, mousse, smoothstep(.62, .9, nMonde.y + (n2 - .5) * .3) * .55 * smoothstep(120., 60., vMonde.y));
  col = mix(col, roche, rk);
  /* sable */
  float sab = smoothstep(.3, .62, bio.r + (n2 - .5) * .35); if (vMonde.y < .6) sab = max(sab, 1. - smoothstep(.55, 1.1, raide)); sab *= 1. - ch * .5;
  vec3 sable = mix(SABLE, SABLE2, n1) * (1. + (ts.r - .5) * .34 * detail + (n3 - .5) * .08); sable = mix(sable, SABLE * .82, smoothstep(.6, .8, n2) * .35);
  /* laisse de mer : rubans d'algues sèches et de débris abandonnés par les marées ; brindilles sous les palmiers */
  { float dc_ = distCote(vMonde.xz), gb = texture2D(uBruit, vMonde.xz * .9).g, on = (n1 - .5) * 9. + (n2 - .5) * 2.2; float l1 = abs(dc_ - 6.2 - on) - .10, l2 = abs(dc_ - 10.5 - on * 1.3) - .02; float lm = max(1. - smoothstep(.0, .55, l1 + (gb - .5) * 1.3), .75 * (1. - smoothstep(.0, .4, l2 + (gb - .5) * 1.1))); lm *= smoothstep(.26, .44, n2 + (n3 - .5) * .5) * smoothstep(.45, .7, vMonde.y) * (1. - smoothstep(2., 2.6, vMonde.y));
    sable = mix(sable, mix(vec3(.13, .10, .05), vec3(.30, .20, .10), gb), lm * .85 * (.55 + .45 * detail)); sable *= 1. - .30 * smoothstep(.56, .70, gb) * smoothstep(.1, .5, bio.a) * detail; }
  /* sous l'eau : fond clair puis bleuté, herbiers par taches */
  float fd = smoothstep(-.5, -7., vMonde.y); sable = mix(sable, vec3(.42, .50, .40), fd * .6); sable = mix(sable, vec3(.10, .20, .11), smoothstep(.52, .68, n1 + (n2 - .5) * .3) * smoothstep(-1.6, -4., vMonde.y) * .75);
  col = mix(col, sable, sab);
  /* sable mouillé par la dernière vague */
  float sc = distCote(vMonde.xz); float nm = niveauMouille(vMonde.xz); float mouil = smoothstep(nm + .10, nm - .02, vMonde.y) * smoothstep(-6., -1., sc + 6.) ; mouil = max(mouil, 1. - smoothstep(.0, .06, vMonde.y));
  mouil *= 1. - smoothstep(14., 24., sc); col = mix(col, col * vec3(.56, .53, .52), mouil * .9);
  float dl = length(vMonde.xz - uLac.xy); col = mix(col, col * .6, (1. - smoothstep(.0, .35, vMonde.y - uLac.z)) * step(dl, 90.));
  diffuseColor.rgb = col; gOcc = mix(.62, 1., rel.a) * mix(1., .66, bio.a);
  /* caustiques */
  float cau = 0.; if (vMonde.y < .3) { vec2 c = vMonde.xz * .11; cau = min(texture2D(uEcume, c + uT * vec2(.021, .013)).b, texture2D(uEcume, c * 1.27 - uT * vec2(.017, .024) + .4).b); cau *= smoothstep(.1, -.5, vMonde.y) * smoothstep(-20., -1., vMonde.y); }
`;

export class Terrain {
  constructor(scene) {
    this.groupe = new THREE.Group(); scene.add(this.groupe);
    const L = ile.info.lieux.lac;
    this.mat = matiere({
      couleurs: false, douce: 0.16,
      parsF: SOL + RIVAGE + 'uniform sampler2D uRelief, uEcume; uniform vec3 uLac;', uniformes: { uLac: { value: new THREE.Vector3(L[0], L[2], ile.info.altLac) } },
      fragment: MATIERE_SOL,
      normale: '\n normal = normalize((viewMatrix * vec4(nMonde, 0.)).xyz);',
      couvert: 'mix(1., .34, bio.a)',
      fin: 'outgoingLight += diffuseColor.rgb * uSoleilCol * cau * .55 * gLoin; { float e = mouil * smoothstep(.05, .3, vMonde.y + .3); vec3 vd = normalize(cameraPosition - vMonde); float fr = pow(1. - sat(vd.y), 4.); outgoingLight = mix(outgoingLight, couleurCiel(reflect(-vd, vec3(0., 1., 0.))), fr * .5 * e * step(uSousEau, .5)); }',
    });
    this.dalles = [];
    for (let j = 0; j < DALLES; j++) for (let i = 0; i < DALLES; i++) {
      const d = { i, j, geo: [], niveau: -1 }; d.mesh = new THREE.Mesh(this.geometrie(d, 3), this.mat); d.niveau = 3; d.mesh.receiveShadow = true; d.mesh.castShadow = true; d.mesh.matrixAutoUpdate = false; d.mesh.layers.enable(1);
      const T = TAILLE / DALLES; d.cx = -DEMI + (i + 0.5) * T; d.cz = -DEMI + (j + 0.5) * T; d.haut = d.geo[3].boundingBox.max.y; this.groupe.add(d.mesh); this.dalles.push(d);
    }
    this.echelle = 1;
  }
  geometrie(d, niv) {
    if (d.geo[niv]) return d.geo[niv];
    const p = PAS[niv], n = PAR / p, m = n + 1, pos = [], nor = [], idx = [], H = ile.H, i0 = d.i * PAR, j0 = d.j * PAR;
    const pt = (i, j, bas) => { const x = -DEMI + i * MAILLE, z = -DEMI + j * MAILLE, k = j * N + i; pos.push(x, H[k] - bas, z); const dx = H[k + (i < N - 1 ? 1 : 0)] - H[k - (i > 0 ? 1 : 0)], dz = H[k + (j < N - 1 ? N : 0)] - H[k - (j > 0 ? N : 0)], l = Math.hypot(dx, 2 * MAILLE, dz); nor.push(-dx / l, 2 * MAILLE / l, -dz / l); };
    for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) pt(i0 + i * p, j0 + j * p, 0);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * m + i, b = a + 1, c = a + m, e = c + 1; idx.push(a, c, b, b, c, e); }
    // jupe : cache les jours entre dalles de niveaux différents
    const bord = (liste, sens) => { const s = pos.length / 3; for (const [i, j] of liste) { pt(i0 + i * p, j0 + j * p, 1.2 + p * 0.9); } for (let q = 0; q < liste.length - 1; q++) { const a = liste[q][1] * m + liste[q][0], b = liste[q + 1][1] * m + liste[q + 1][0], c = s + q, e = s + q + 1; if (sens) idx.push(a, b, c, b, e, c); else idx.push(a, c, b, b, c, e); } };
    const r = [...Array(m).keys()]; bord(r.map(i => [i, 0]), true); bord(r.map(i => [i, n]), false); bord(r.map(j => [0, j]), false); bord(r.map(j => [n, j]), true);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); g.computeBoundingBox(); g.computeBoundingSphere(); d.geo[niv] = g; return g;
  }
  maj(cam, force = false) {
    let budget = force ? 999 : 2;
    for (const d of this.dalles) {
      const r = Math.max(0, Math.hypot(cam.x - d.cx, cam.z - d.cz) - 53) / this.echelle;
      let v = r < 85 ? 0 : r < 190 ? 1 : r < 420 ? 2 : 3; if (d.haut < -14) v = 3;
      if (v !== d.niveau && (d.geo[v] || budget-- > 0)) { d.mesh.geometry = this.geometrie(d, v); d.niveau = v; }
    }
  }
}

/* ------------------------------------------------------------------ ombre portée du relief sur toute l'île */
export class OmbreRelief {
  constructor() {
    this.rt = new THREE.WebGLRenderTarget(384, 384, { type: THREE.HalfFloatType, format: THREE.RedFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    this.mat = new THREE.ShaderMaterial({
      uniforms: { uRelief: U.uRelief, uSoleil: U.uSoleil }, depthTest: false, depthWrite: false,
      vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `varying vec2 v; uniform sampler2D uRelief; uniform vec3 uSoleil;
        void main(){ vec2 d = normalize(uSoleil.xz + 1e-5); float t = max(uSoleil.y, .02) / max(length(uSoleil.xz), 1e-3), m = -60., s = 5.;
          for (int i = 0; i < 46; i++) { vec2 q = v + d * s / 1200.; if (q.x < 0. || q.y < 0. || q.x > 1. || q.y > 1.) break; m = max(m, texture2D(uRelief, q).r - s * t); s *= 1.105; s += 1.5; }
          gl_FragColor = vec4(m, 0., 0., 1.); }`
    });
    this.scene = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat)); this.scene.children[0].frustumCulled = false; this.dernier = new THREE.Vector3(9, 9, 9); U.uOmbreLoin.value = this.rt.texture;
  }
  maj(rendu) { if (this.dernier.distanceToSquared(U.uSoleil.value) < 1.2e-5) return; this.dernier.copy(U.uSoleil.value); const c = rendu.getRenderTarget(); rendu.setRenderTarget(this.rt); rendu.render(this.scene, this.cam); rendu.setRenderTarget(c); }
}
