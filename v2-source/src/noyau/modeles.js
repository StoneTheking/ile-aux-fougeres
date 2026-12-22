/* Lecture des modèles .glbz (GLB compressé) et attribution des matériaux du jeu d'après leur nom. */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { chemin } from '../monde/donnees.js';
import { matiere, profondeur } from '../monde/matiere.js';

const lecteur = new GLTFLoader();
const RECETTES = {
  uni: {}, peint: { matiere: 'peint', forceMat: 0.42 }, bois: { matiere: 'bois', forceMat: 0.6 }, pierre: { matiere: 'roche', forceMat: 0.7 }, tissu: { matiere: 'tissu', forceMat: 0.45, double: true },
  peau: { matiere: 'peint', forceMat: 0.16, douce: 0.34 }, lumiere: { lumineux: 'mix(.25, 3.0, sat(uNuit * 1.8))' }, braise: { lumineux: '1.25' }, metal: { matiere: 'peint', forceMat: 0.3, fin: 'vec3 vm = normalize(cameraPosition - vMonde); vec3 nm = normalize((vec4(normal, 0.) * viewMatrix).xyz); outgoingLight += couleurCiel(reflect(-vm, nm)) * diffuseColor.rgb * .75 + uSoleilCol * pow(max(dot(nm, normalize(vm + uSoleil)), 0.), 60.) * diffuseColor.rgb * 2.2 * gLoin;' },
  vitre: { fragment: 'diffuseColor.rgb = mix(vec3(.05, .10, .13), diffuseColor.rgb, sat(uNuit * 2.2));', lumineux: 'mix(.0, 2.9, sat(uNuit * 1.8))', fin: 'vec3 vm = normalize(cameraPosition - vMonde); vec3 nm = normalize((vec4(normal, 0.) * viewMatrix).xyz); vec3 rm = reflect(-vm, nm); outgoingLight += couleurCiel(vec3(rm.x, abs(rm.y) * .6 + .08, rm.z)) * (.25 + .6 * pow(1. - abs(dot(nm, vm)), 3.));' },
  jour: { fragment: 'diffuseColor.rgb = vec3(.4);', fin: 'vec3 dj = normalize(vMonde - cameraPosition); float aj = atan(dj.x, dj.z); float hj = dj.y - (.05 + .05 * sin(aj * 7.) + .035 * sin(aj * 19. + 1.) + .016 * sin(aj * 53.)); vec3 cj = couleurCiel(normalize(vec3(dj.x, max(dj.y, 0.) * .9 + .10, dj.z))) * .82; vec3 bj = vec3(.10, .21, .10) * (uSoleilCol * .30 + uZenith * .7 + uMilieu * .35); outgoingLight = mix(mix(bj, cj, .25), cj, smoothstep(-.02, .03, hj)) + uHorizon * .05;' },
  mariniere: { matiere: 'tissu', forceMat: 0.45, double: true, fragment: 'float bd = abs(fract(vLocal.y / .058) - .5) * 2.; float ba = fwidth(vLocal.y / .058) * 2.; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.030, .11, .27), smoothstep(.56 - ba, .56 + ba, bd));' },
  yeux: { fin: 'vec3 vy = normalize(cameraPosition - vMonde); vec3 ny = normalize((vec4(normal, 0.) * viewMatrix).xyz); outgoingLight += vec3(1.) * pow(max(dot(ny, normalize(vy + uSoleil)), 0.), 90.) * .6 * gLoin;' },
  verrec: { matiere: 'peint', forceMat: 0.1, fin: 'vec3 vm = normalize(cameraPosition - vMonde); vec3 nm = normalize((vec4(normal, 0.) * viewMatrix).xyz); outgoingLight = outgoingLight * .55 + couleurCiel(reflect(-vm, nm)) * .55;' },
  souple: { double: true, matiere: 'peint', forceMat: 0.4, trans: 0.35, parsV: '#define ONDULE', vertex: 'vec3 pq = pm.xyz; float so = max(uv.x, 0.); float oh = uT * 1.1 + pied.x * .5 + pied.z * .4; pm.xz += so * so * ech * .55 * vec2(sin(oh + position.y * 1.1), cos(oh * .83 + position.y * .9)); pm.xz += so * ech * .05 * vec2(sin(uT * 2.3 + uv.y * 9.), cos(uT * 2.1 + uv.y * 7.)); ' },
  voile: { double: true, matiere: 'tissu', forceMat: 0.3, trans: 0.6 }, verre: { transparent: true, opacite: 0.2, double: true }, jardin: { feuille: true, trans: 0.5 }, plante: { feuille: true, vent: 'plante', couvert: '1.' },
};
const cache = {};
export function recette(nom, plus) { if (plus) return matiere({ ...RECETTES[nom], ...plus }); return (cache[nom] ||= matiere(RECETTES[nom] || (console.warn('matériau inconnu', nom), {}))); }
let prof; export const profondeurPlante = () => (prof ||= profondeur({ feuille: true, vent: 'plante' }));

export async function modele(nom, avance) {
  const r = await fetch(chemin(`modeles/${nom}.glbz`)); if (!r.ok) throw new Error('Modèle introuvable : ' + nom);
  const b = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), g = await lecteur.parseAsync(b, ''); avance?.();
  const par = {}; g.scene.traverse(o => { if (o.name) par[o.name] = o; if (o.isMesh) { const n = o.material.name; o.userData.mat = n; o.material = recette(n); o.castShadow = n !== 'verre'; o.receiveShadow = true; o.layers.enable(1); } });
  return { scene: g.scene, par, geo: n => { const o = par[n]; if (!o) throw new Error(`Objet absent de ${nom} : ${n}`); return o.isMesh ? o.geometry : o.children.find(c => c.isMesh).geometry; }, copie: n => { if (!par[n]) throw new Error(`Objet absent de ${nom} : ${n}`); return par[n].clone(true); } };
}
