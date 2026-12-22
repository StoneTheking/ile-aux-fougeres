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
  jour: { fragment: 'diffuseColor.rgb = vec3(.4);', fin: 'outgoingLight = mix(uHorizon * 1.05 + uMilieu * .25, uHorizon * .7, uNuit);' },
  verre: { transparent: true, opacite: 0.32, double: true }, jardin: { feuille: true, trans: 0.5 }, plante: { feuille: true, vent: 'plante', couvert: '1.' },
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
