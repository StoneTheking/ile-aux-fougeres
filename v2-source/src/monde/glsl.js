/* Morceaux de shader partagés par tout le décor. Les uniformes U sont uniques et communs à tous les matériaux. */
import * as THREE from 'three';

export const U = {
  uT: { value: 0 },
  uVent: { value: new THREE.Vector3(1, 0, 0.5) },        // x, z = direction ; z du vecteur = force
  uVentPos: { value: new THREE.Vector2() },              // chemin parcouru par les rafales
  uRideau: { value: new THREE.Vector2() },               // chemin parcouru par les rides de l'eau
  uSoleil: { value: new THREE.Vector3(0, 1, 0) },        // direction de l'astre éclairant (soleil ou lune)
  uDirSoleil: { value: new THREE.Vector3(0, 1, 0) },     // direction du soleil, même couché
  uDirLune: { value: new THREE.Vector3(0, -1, 0) },
  uSoleilCol: { value: new THREE.Color() },
  uZenith: { value: new THREE.Color() }, uMilieu: { value: new THREE.Color() }, uHorizon: { value: new THREE.Color() },
  uLueur: { value: new THREE.Color() },                  // halo du soleil dans le ciel et la brume
  uBrume: { value: 0.00052 }, uBrumeBasse: { value: 0.5 },
  uNuit: { value: 0 },
  uRelief: { value: null }, uBiome: { value: null }, uCote: { value: null }, uBruit: { value: null },
  uSolTex: { value: null }, uObjetTex: { value: null }, uEauTex: { value: null }, uEcume: { value: null }, uNuages: { value: null }, uCumulus: { value: null }, uFeuillage: { value: null },
  uOmbreLoin: { value: null },                           // hauteur sous laquelle le relief cache le soleil
  uDecalNuage: { value: new THREE.Vector4() },
  uCouverture: { value: 0.5 },
  uSousEau: { value: 0 },                                // 1 quand la caméra est sous la mer
  uProfEau: { value: 0 },
  uOmbreCentre: { value: new THREE.Vector4(0, 0, 0, 50) },
  uLanterne: { value: new THREE.Vector4(0, -999, 0, 0) }, uLanterneCol: { value: new THREE.Color(1, 0.62, 0.28) },
  uLampes: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, -999, 0, 0)) }, uNbLampes: { value: 0 }, // lanternes du décor les plus proches
  uHoule: { value: 1 },
  uJoueur: { value: new THREE.Vector3() },
  uLagune: { value: new THREE.Vector3() },
};

export const COMMUN = /* glsl */`
uniform float uT, uBrume, uBrumeBasse, uNuit, uSousEau, uProfEau, uCouverture;
uniform vec3 uVent, uSoleil, uDirSoleil, uDirLune, uSoleilCol, uZenith, uMilieu, uHorizon, uLueur, uLanterneCol;
uniform vec4 uDecalNuage, uLanterne, uLampes[6]; uniform int uNbLampes;
uniform vec2 uVentPos;
uniform sampler2D uBruit;
float sat(float x){ return clamp(x, 0., 1.); }
/* ciel sans disque solaire ni nuages : sert au dôme, à la brume et aux reflets, donc tout se raccorde */
vec3 couleurCiel(vec3 d){
  float y = max(d.y, 0.);
  vec3 c = mix(uHorizon, uMilieu, smoothstep(0., .17, y));
  c = mix(c, uZenith, smoothstep(.10, .85, y));
  float s = max(dot(normalize(vec3(d.x, max(d.y, 0.), d.z)), uDirSoleil), 0.);
  float bas = 1. - smoothstep(0., .45, y);
  c += uLueur * (pow(s, 5.) * .38 * bas + pow(s, 28.) * .42 + pow(s, 220.) * .5);
  float l = max(dot(d, uDirLune), 0.);
  c += vec3(.10, .14, .24) * pow(l, 40.) * uNuit;
  return c;
}
vec3 fondMarin(float y){ return mix(vec3(.030, .30, .36), vec3(.008, .070, .150), sat(-y / 26.)) * (.10 + .90 * (1. - uNuit)); }
/* brume : distance + nappe basse, teintée par le ciel dans la direction regardée */
vec3 brumer(vec3 col, vec3 p){
  vec3 v = p - cameraPosition; float d = length(v); vec3 dir = v / max(d, 1e-4);
  if (uSousEau > .5) {
    float k = 1. - exp(-d * .058); vec3 absorbe = exp(-d * vec3(.085, .022, .016));
    return mix(col * absorbe, fondMarin(mix(cameraPosition.y, p.y, .5)) * (1. + .55 * max(dir.y, 0.)), k);
  }
  float haut = exp(-max(p.y, 0.) * .026), hc = exp(-max(cameraPosition.y, 0.) * .026);
  float nappe = .55 + .9 * texture2D(uBruit, p.xz * .0016 + uVentPos * .0006).r;
  float f = d * uBrume * (.55 + 1.6 * .5 * (haut + hc));
  float g = max(d - 30., 0.) * .0016 * uBrumeBasse * nappe * haut;
  float k = 1. - exp(-f * (1. + f * .8) - g);
  vec3 c = couleurCiel(normalize(vec3(dir.x, max(dir.y, 0.) * .45 + .015, dir.z)));
  return mix(col, c, sat(k));
}
`;

/* Rafales : une même texture défile avec le vent, si bien que herbe, arbres et fruits plient ensemble. */
export const VENT = /* glsl */`
float rafale(vec2 p){ return texture2D(uBruit, (p - uVentPos) * .0085).r * .75 + texture2D(uBruit, (p - uVentPos * 1.3) * .031).g * .35; }
/* p : point du monde, b : pied de la plante, h : hauteur au-dessus du pied, soup : souplesse */
vec3 plier(vec3 p, vec3 b, float h, float soup){
  float g = rafale(b.xz), f = uVent.z; vec2 d = uVent.xy;
  float ph = dot(b.xz, vec2(.31, .47));
  float k = h * h / (h + 4.) * soup * .034;
  float bal = f * (g * 2.1 - .25) + .35 * f * sin(uT * (1.25 + .3 * sin(ph)) + ph);
  vec2 o = d * bal * k + vec2(-d.y, d.x) * sin(uT * .9 + ph * 1.7) * .18 * f * k;
  p.xz += o; p.y -= dot(o, o) * .5 / max(h, .5);
  return p;
}
vec3 fremir(vec3 p, float soup){ float f = uVent.z; float a = uT * 3.4 + dot(p, vec3(1.7, 2.3, 1.3)); return vec3(sin(a), sin(a * 1.31 + 1.) * .7, cos(a * .87)) * soup * (.25 + f) * (.5 + rafale(p.xz)); }
`;

/* Ombres au-delà de la carte d'ombre : relief, nuages et couvert des arbres */
export const OMBRES = /* glsl */`
uniform sampler2D uOmbreLoin, uNuages; uniform vec4 uOmbreCentre;
float ombreLointaine(vec3 p){
  vec2 q = p.xz / 1200. + .5; float o = 1.;
  if (q.x > 0. && q.x < 1. && q.y > 0. && q.y < 1.) { float hs = texture2D(uOmbreLoin, q).r; o = smoothstep(hs - 1.5, hs + 5., p.y + 1.6); }
  vec2 n = (p.xz + uSoleil.xz / max(uSoleil.y, .25) * 320.) * .00052 + uDecalNuage.xy;
  o *= 1. - .42 * smoothstep(.22, .62, texture2D(uNuages, n).r) * (1. - uNuit);
  return o;
}
float bordOmbre(vec3 p){ return smoothstep(uOmbreCentre.w * .72, uOmbreCentre.w * .97, max(abs(p.x - uOmbreCentre.x), abs(p.z - uOmbreCentre.z))); }
`;

/* Le rivage : trains de vagues qui avancent vers la côte, puis nappe qui monte et redescend sur le sable. */
export const RIVAGE = /* glsl */`
uniform sampler2D uCote; uniform float uHoule; uniform vec3 uLagune;
float distCote(vec2 p){ vec2 q = p / 1200. + .5; vec2 r = clamp(q, 0., 1.); return texture2D(uCote, r).r - length((q - r) * 1200.); }
float calme(vec2 p){ return smoothstep(uLagune.z, uLagune.z + 14., length(p - uLagune.xy)); }
float phaseRive(vec2 p, float s){ return uT / 9.5 + s / 21. + texture2D(uBruit, p * .0019).r * 3.2; }
float profilVague(float f){ return exp(-f * 6.5) + smoothstep(.90, 1., f); }
float nappe(float f){ return f < .3 ? sin(f / .3 * 1.5708) : .5 + .5 * cos((f - .3) / .7 * 3.14159); }
float mouillure(float f){ return f < .3 ? max(sin(f / .3 * 1.5708), .72) : mix(1., .72, (f - .3) / .7); }
float amplitudeRive(){ return .55 + .65 * uHoule; }
/* niveau de la nappe sur la plage, en mètres */
float niveauNappe(vec2 p){ return mix(-.10, .34, nappe(fract(phaseRive(p, 0.)))) * amplitudeRive() * mix(.12, 1., calme(p)); }
float niveauMouille(vec2 p){ return (mix(-.10, .34, mouillure(fract(phaseRive(p, 0.)))) * amplitudeRive() + .05) * mix(.3, 1., calme(p)); }
`;

/* Houle du large : directions fixes, amplitudes réglées par le vent. Pas de saut de phase quand le vent tourne. */
export const ONDES = [ // longueur, direction (rad), amplitude, vitesse relative
  [57, 0.35, 0.34, 1], [38, -0.25, 0.24, 1], [23, 0.95, 0.15, 1], [14.5, 0.1, 0.095, 1], [9.1, -0.8, 0.06, 1], [5.7, 1.35, 0.035, 1],
].map(([l, a, h, v]) => { const k = Math.PI * 2 / l; return { kx: Math.cos(a) * k, kz: Math.sin(a) * k, h, w: Math.sqrt(9.81 * k) * v * 0.8, l }; });
export const HOULE = /* glsl */`
uniform sampler2D uRelief;
/* renvoie (hauteur, pente x, pente z) ; pas : maille du maillage, pour effacer les ondes trop courtes */
vec3 houle(vec2 p, float pas){
  vec3 r = vec3(0.); float a, s, c, m;
  ${ONDES.map(o => `a = dot(p, vec2(${o.kx.toFixed(6)}, ${o.kz.toFixed(6)})) - uT * ${o.w.toFixed(5)}; m = ${o.h.toFixed(4)} * (1. - smoothstep(${(o.l * 0.18).toFixed(2)}, ${(o.l * 0.42).toFixed(2)}, pas)); s = sin(a); c = cos(a); r += m * vec3(.5 * (s + 1.) * (s + 1.) - .75, (s + 1.) * c * ${o.kx.toFixed(6)}, (s + 1.) * c * ${o.kz.toFixed(6)});`).join('\n  ')}
  return r * uHoule;
}
/* mer complète près de la côte ; e : intensité d'écume de crête */
float hauteurMer(vec2 p, float pas, out vec3 h, out float s, out float crete, out float phase){
  s = -distCote(p); float cal = calme(p);
  h = houle(p, pas) * smoothstep(4., 90., s) * cal;
  phase = fract(phaseRive(p, s)); float pr = profilVague(phase);
  float env = smoothstep(52., 20., s) * smoothstep(-2., 7., s) * cal;
  crete = pr * env;
  float y = h.x + crete * .62 * amplitudeRive() - env * .12;
  return y + niveauNappe(p) * smoothstep(16., 1., s);
}
`;

/* Couleur du sol : partagée par le terrain et par l'herbe, qui se fond ainsi dans la prairie. */
export const SOL = /* glsl */`
uniform sampler2D uBiome;
const vec3 SABLE = vec3(.780, .575, .345), SABLE2 = vec3(.880, .700, .460), HERBE_S = vec3(.330, .360, .065), HERBE_H = vec3(.070, .205, .045), HERBE_C = vec3(.190, .345, .045),
  ROCHE = vec3(.520, .400, .290), ROCHE2 = vec3(.170, .165, .180), TERRE = vec3(.420, .265, .130), HUMUS = vec3(.115, .110, .045);
/* b : biome (sable, humidité, chemin, ombre) */
vec3 teinteHerbe(vec2 p, vec4 b){
  float n = texture2D(uBruit, p * .011).r, m = texture2D(uBruit, p * .043 + .3).g;
  vec3 c = mix(HERBE_S, HERBE_H, sat(b.g * 1.25 - .12 + (n - .5) * .5));
  c = mix(c, HERBE_C, smoothstep(.45, .8, m) * .6);
  return c;
}
`;
