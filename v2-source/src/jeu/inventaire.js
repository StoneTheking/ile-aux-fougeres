/* Ce que l'on porte : outils, et trouvailles comptées. */
import { G, sauver, emettre } from '../noyau/etat.js';
/* geo : [fichier, objet], e : échelle, flotte : dérive sur l'eau, r : rayon pour les rebonds */
export const OBJETS = {
  mains: { nom: 'Mains libres', outil: 1 }, pelle: { nom: 'Pelle', outil: 1 }, boussole: { nom: 'Boussole', outil: 1 }, lunette: { nom: 'Longue-vue', outil: 1 }, lanterne: { nom: 'Lanterne', outil: 1 }, montre: { nom: 'Montre', outil: 1 }, canne: { nom: 'Canne à pêche', outil: 1 },
  pomme: { nom: 'Pommes', un: 'une pomme', geo: ['m', 'pomme'], e: 0.9, r: 0.05, flotte: 1 }, orange: { nom: 'Oranges', un: 'une orange', geo: ['m', 'orange'], e: 0.9, r: 0.05, flotte: 1 }, citron: { nom: 'Citrons', un: 'un citron', geo: ['m', 'citron'], e: 0.95, r: 0.045, flotte: 1 }, cerise: { nom: 'Cerises', un: 'des cerises', geo: ['m', 'cerise'], e: 1.1, r: 0.03, flotte: 1 }, baie: { nom: 'Baies', un: 'des baies', geo: ['m', 'baie'], e: 1.1, r: 0.025, flotte: 1 },
  galet: { nom: 'Galets', un: 'un galet', geo: ['m', 'galet_0_L0'], r: 0.05 }, coquillage: { nom: 'Coquillages', un: 'un coquillage', geo: ['m', 'coquillage_0_L0'], r: 0.05 }, coquille: { nom: 'Coquilles', un: 'une coquille', geo: ['m', 'coquille_0_L0'], r: 0.04 }, etoile: { nom: 'Étoiles de mer', un: 'une étoile de mer', geo: ['m', 'etoile_0_L0'], r: 0.04 },
  sardine: { nom: 'Sardines', un: 'une sardine', geo: ['f', 'sardine'], r: 0.05, poisson: 1 }, chirurgien: { nom: 'Chirurgiens', un: 'un chirurgien', geo: ['f', 'chirurgien'], r: 0.06, poisson: 1 }, dore: { nom: 'Dorés', un: 'un doré', geo: ['f', 'dore'], r: 0.07, poisson: 1 }, clown: { nom: 'Poissons-clowns', un: 'un poisson-clown', geo: ['f', 'clown'], r: 0.04, poisson: 1 }, bar: { nom: 'Bars', un: 'un bar', geo: ['f', 'bar'], r: 0.08, poisson: 1 }, lune: { nom: 'Poissons-lunes', un: 'un poisson-lune', geo: ['f', 'lune'], r: 0.08, poisson: 1 }, merou: { nom: 'Mérous', un: 'un mérou', geo: ['f', 'merou'], e: 0.8, r: 0.16, poisson: 1 },
};
export const OUTILS = Object.keys(OBJETS).filter(k => OBJETS[k].outil);
export const nombre = id => G.sauvegarde.sac[id] || 0;
export const ajouter = (id, n = 1) => { G.sauvegarde.sac[id] = Math.max(0, nombre(id) + n); sauver(); emettre('sac', id); };
/** tout ce que la roue peut montrer, dans l'ordre */
export const portes = () => Object.keys(OBJETS).filter(k => OBJETS[k].outil || nombre(k) > 0);
