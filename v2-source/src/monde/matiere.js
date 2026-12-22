/* Matériau commun à tous les solides : Lambert enrichi (ombres froides, contre-jour des feuilles, matière visible de près). */
import * as THREE from 'three';
import { U, COMMUN, VENT, OMBRES } from './glsl.js';

const brancher = s => { for (const k in U) s.uniforms[k] = U[k]; };

const LUMIERE = /* glsl */`
varying vec3 vViewPosition;
struct LambertMaterial { vec3 diffuseColor; float specularStrength; };
float gOcc = 1.; float gTrans = 0.; float gDouce = .22;
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
  float nl = dot(geometryNormal, directLight.direction);
  float f = sat((nl + gDouce) / (1. + gDouce)); f = f * f * (3. - 2. * f) * .5 + f * .5;
  reflectedLight.directDiffuse += f * directLight.color * BRDF_Lambert(material.diffuseColor) * mix(1., gOcc, .45);
  if (gTrans > 0.) { float t = pow(sat(dot(-geometryViewDir, directLight.direction)), 3.) * .9 + sat(-nl) * .5; reflectedLight.directDiffuse += t * gTrans * directLight.color * BRDF_Lambert(material.diffuseColor * mix(vec3(1.12, 1.12, .74), vec3(1.0, 1.08, 1.22), smoothstep(.0, .12, material.diffuseColor.b - material.diffuseColor.g))); }
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
  reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert(material.diffuseColor) * gOcc;
}
#define RE_Direct RE_Direct_Lambert
#define RE_IndirectDiffuse RE_IndirectDiffuse_Lambert
`;
const OMBRE_DIR = 'directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;';
let ECLAIRAGE = THREE.ShaderChunk.lights_fragment_begin;
if (!ECLAIRAGE.includes(OMBRE_DIR)) throw new Error('Version de three.js inattendue : éclairage modifié');
ECLAIRAGE = ECLAIRAGE.replace(OMBRE_DIR, 'directLight.color *= mix(( directLight.visible && receiveShadow ) ? ombreDouce( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowBias, vDirectionalShadowCoord[ i ] ) : 1.0, gCouvert, gBord);')
  .replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= gLoin;');

/* Lumière chaude de la lanterne du joueur, calculée ici pour ne pas multiplier les lumières three.js */
const LANTERNE = /* glsl */`
  if (uLanterne.w > 0.) { vec3 lv = uLanterne.xyz - vMonde; float ld = length(lv); float la = uLanterne.w * pow(sat(1. - ld / 22.), 2.2) / (1. + ld * ld * .045); vec3 ln = normalize((viewMatrix * vec4(lv, 0.)).xyz); reflectedLight.directDiffuse += uLanterneCol * la * sat(dot(normal, ln) * .7 + .3) * material.diffuseColor; }
  for (int k = 0; k < 6; k++) { if (k >= uNbLampes) break; vec3 lv = uLampes[k].xyz - vMonde; float d2 = dot(lv, lv); if (d2 > 196.) continue; float ld = sqrt(d2); float la = uLampes[k].w * pow(1. - ld / 14., 2.) / (.55 + d2 * .10); vec3 ln = (viewMatrix * vec4(lv / max(ld, 1e-3), 0.)).xyz; reflectedLight.directDiffuse += uLanterneCol * la * sat(dot(normal, ln) * .72 + .28) * mix(.55, 1., gOcc) * material.diffuseColor; }
`;

const PROJ = opts => /* glsl */`
  vec4 pm = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    pm = batchingMatrix * pm;
  #endif
  #ifdef USE_INSTANCING
    pm = instanceMatrix * pm; vec3 pied = instanceMatrix[3].xyz; float ech = length(instanceMatrix[1].xyz);
  #else
    vec3 pied = vec3(0.); float ech = 1.;
  #endif
  pm = modelMatrix * pm; ${opts.pied || ''}
  ${opts.vent === 'plante' ? `float hv = max(pm.y - pied.y, 0.); pm.xyz = plier(pm.xyz, pied, hv, ${(opts.souplesse ?? 1).toFixed(2)});${opts.feuille ? ` pm.xyz += fremir(pm.xyz, ${(opts.fremit ?? 0.05).toFixed(3)}) * smoothstep(0., .8, hv) * step(-.5, uv.x);` : ''}` : ''}
  ${opts.vertex || ''}
  vMonde = pm.xyz;
  vec4 mvPosition = viewMatrix * pm; gl_Position = projectionMatrix * mvPosition;
`;

/**
 * opts : vent 'plante' | feuille (découpe de l'atlas) | matiere 'bois' | 'peint' | 'tissu' | 'roche' | lumineux (fenêtres, lanternes)
 *        souplesse, fremit, trans, sansBrume, vertex, fragment, uniformes, parsV, parsF
 */
export function matiere(opts = {}) {
  const p = { vertexColors: opts.couleurs !== false, side: opts.feuille || opts.double ? THREE.DoubleSide : THREE.FrontSide };
  if (opts.couleur) p.color = opts.couleur;
  if (opts.feuille) { p.map = U.uFeuillage.value; p.alphaTest = 0.4; }
  if (opts.transparent) { p.transparent = true; p.opacity = opts.opacite ?? 0.5; p.depthWrite = false; }
  const m = new THREE.MeshLambertMaterial(p);
  if (opts.feuille && opts.a2c !== false) { m.alphaToCoverage = true; }
  m.onBeforeCompile = s => {
    brancher(s); if (opts.uniformes) Object.assign(s.uniforms, opts.uniformes);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${COMMUN}${VENT}\nvarying vec3 vMonde; varying vec3 vLocal; varying vec3 vNLocal;\n${opts.matiere === 'bois' ? 'varying vec2 vFil;' : ''}${opts.parsV || ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\nvNLocal = objectNormal;${opts.normaleV || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvLocal = position;\n${opts.matiere === 'bois' ? 'vFil = uv;' : ''}${opts.debutV || ''}`)
      .replace('#include <project_vertex>', PROJ(opts))
      .replace('#include <worldpos_vertex>', 'vec4 worldPosition = pm;');
    let f = s.fragmentShader.replace('#include <common>', `#include <common>\n${COMMUN}${OMBRES}\nuniform sampler2D uObjetTex, uSolTex;\nvarying vec3 vMonde; varying vec3 vLocal; varying vec3 vNLocal;\n${opts.matiere === 'bois' ? 'varying vec2 vFil;' : ''}${opts.parsF || ''}`)
      .replace('#include <lights_lambert_pars_fragment>', LUMIERE)
      .replace('#include <lights_fragment_begin>', ECLAIRAGE)
      .replace('#include <shadowmap_pars_fragment>', `#include <shadowmap_pars_fragment>
        #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
        /* filtre 3 × 3 régulier : pas de grain dans la pénombre */
        float ombreDouce(sampler2DShadow m, vec2 t, float biais, vec4 c){ c.xyz /= c.w; if (c.x <= .0 || c.x >= 1. || c.y <= .0 || c.y >= 1. || c.z > 1.) return 1.; c.z += biais; vec2 p = 1.15 / t; float s = 0.;
          for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) s += texture(m, vec3(c.xy + vec2(float(i), float(j)) * p, c.z)) * (i == 0 && j == 0 ? 2. : (i == 0 || j == 0 ? 1.25 : .75)); return s / 10.; }
        #endif`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + LANTERNE)
      .replace('#include <color_fragment>', /* glsl */`
        #if defined( USE_COLOR_ALPHA )
          diffuseColor.rgb *= vColor.rgb; gOcc = vColor.a;
        #elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR )
          diffuseColor.rgb *= vColor.rgb;
        #endif
        float dCam = length(cameraPosition - vMonde); float presDe = 1. - smoothstep(5., 26., dCam);
        ${opts.matiere ? `if (presDe > 0.) { vec3 an = abs(vNLocal); an /= (an.x + an.y + an.z + 1e-4); vec3 q = vLocal * ${(opts.echelleMat ?? 1).toFixed(3)};
          float g = ${{ bois: 'mix(texture2D(uObjetTex, vFil * vec2(.60, .22)).r, texture2D(uObjetTex, vFil * vec2(.21, .09) + .3).r, .4)', peint: 'texture2D(uObjetTex, q.zy * .6).g * an.x + texture2D(uObjetTex, q.xz * .6).g * an.y + texture2D(uObjetTex, q.xy * .6).g * an.z', tissu: 'texture2D(uObjetTex, q.zy * 2.2).b * an.x + texture2D(uObjetTex, q.xz * 2.2).b * an.y + texture2D(uObjetTex, q.xy * 2.2).b * an.z', roche: 'texture2D(uSolTex, q.zy * .28).b * an.x + texture2D(uSolTex, q.xz * .28).b * an.y + texture2D(uSolTex, q.xy * .28).b * an.z' }[opts.matiere]};
          diffuseColor.rgb *= 1. + (g - .5) * ${(opts.forceMat ?? 0.5).toFixed(2)} * presDe; }` : ''}
        ${opts.fragment || ''}`)
      .replace('#include <map_fragment>', opts.feuille ? 'vec4 tex_ = texture2D(map, vMapUv); if (vMapUv.x < -.5) { tex_ = vec4(1.); } else if (vMapUv.x < 0.) discard; diffuseColor *= tex_;' : '#include <map_fragment>')
      .replace('#include <alphatest_fragment>', opts.feuille ? /* glsl */`
        { vec2 dT = vMapUv.x < -.5 ? vec2(0.) : fwidth(vMapUv) * 2048.; float niveau = max(0., log2(max(dT.x, dT.y))); float a = diffuseColor.a * (1. + niveau * .28); if (vMapUv.x > -.5) a *= smoothstep(.30, .95, length(cameraPosition - vMonde));
          #ifdef ALPHA_TO_COVERAGE
            diffuseColor.a = smoothstep(.36, .36 + max(fwidth(a), .02), a); if (diffuseColor.a <= .01) discard;
          #else
            if (a < .42) discard; diffuseColor.a = 1.;
          #endif
        }` : '#include <alphatest_fragment>')
      .replace('#include <normal_fragment_begin>', opts.feuille ? /* glsl */`
        vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;` : '#include <normal_fragment_begin>' + (opts.normale || ''))
      .replace('#include <lights_lambert_fragment>', /* glsl */`#include <lights_lambert_fragment>
        gDouce = ${(opts.douce ?? (opts.feuille ? 0.42 : 0.2)).toFixed(2)}; gTrans = ${(opts.trans ?? (opts.feuille ? 0.75 : 0)).toFixed(2)};
        float gLoin = ombreLointaine(vMonde), gBord = bordOmbre(vMonde), gCouvert = ${opts.couvert || '1.'};`)
      .replace('#include <opaque_fragment>', /* glsl */`
        ${opts.lumineux ? `outgoingLight += diffuseColor.rgb * ${typeof opts.lumineux === 'string' ? opts.lumineux : 'mix(.12, 3.2, uNuit)'};` : ''}
        ${opts.fin || ''}
        gl_FragColor = vec4(outgoingLight, diffuseColor.a);`)
      .replace('#include <fog_fragment>', opts.sansBrume ? '' : 'gl_FragColor.rgb = brumer(gl_FragColor.rgb, vMonde);')
      .replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', '');
    s.fragmentShader = f; m.userData.shader = s;
  };
  m.customProgramCacheKey = () => JSON.stringify(opts, (k, v) => (k === 'uniformes' || v?.isTexture ? undefined : v));
  return m;
}

/** matériau de profondeur assorti, pour que l'ombre plie avec la plante et respecte la découpe des feuilles */
export function profondeur(opts = {}) {
  const m = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide });
  if (opts.feuille) { m.map = U.uFeuillage.value; m.alphaTest = 0.45; }
  m.onBeforeCompile = s => {
    brancher(s); if (opts.uniformes) Object.assign(s.uniforms, opts.uniformes);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${COMMUN}${VENT}\nvec3 vMonde; vec3 vLocal;\n${opts.parsV || ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\nvLocal = position;\n${opts.debutV || ''}`).replace('#include <project_vertex>', PROJ({ ...opts, fremit: opts.fremit }));
  };
  if (opts.feuille) { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'vec4 tex_ = texture2D(map, vMapUv); if (vMapUv.x < -.5) tex_ = vec4(1.); diffuseColor *= tex_;'); }; }
  m.customProgramCacheKey = () => 'prof' + JSON.stringify(opts, (k, v) => (k === 'uniformes' ? undefined : v));
  return m;
}
export { brancher };
