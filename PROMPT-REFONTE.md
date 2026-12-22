# Prompt : refaire « L'Île aux Fougères » de zéro

> **Mode d'emploi.** Donne ce fichier à Claude Code dans un dossier vide, avec `PROMPT-ANNEXE.md` à côté. Ce fichier-ci décrit tout le jeu. L'annexe contient les formules et les shaders exacts : c'est elle qui permet de retrouver la même île et les mêmes couleurs, pas seulement une île ressemblante.

---

## 1. Ta mission

Construis entièrement un jeu d'exploration 3D à la première personne, jouable dans un navigateur sur ordinateur : **L'Île aux Fougères**. Un naufragé arrive à la nage sur une île tropicale habitée par des pirates. Il explore, cueille, creuse, discute, joue du banjo, pêche, navigue, plonge, lance une tortue casse-cou et peut remodeler l'île.

Tu dois livrer le jeu **complet et fonctionnel**, sans fonction vide, sans « à faire plus tard ». Tout ce qui est décrit ici doit exister et marcher. Quand une valeur est donnée, respecte-la. Quand un détail manque, choisis ce qui sert le mieux l'ambiance et continue sans bloquer.

### Vision
- Références : *A Short Hike*, *Zelda Wind Waker*, *The Witness* (relief), *Firewatch* (lumière, mains), *Sea of Thieves* (eau, pirates), *Breath of the Wild* (brume, herbe). Ton poétique à la *Outer Wilds*.
- Style **cartoon** : arbres en touffes rondes faites de dômes dentelés, palmes en dents de scie, couleurs vives, ombres froides et lumières chaudes.
- **Pas d'énigmes pour l'instant** : on pose le monde et les mécaniques. Garde le code prêt à en accueillir.

### Règles non négociables
1. **Tous les textes sont en français.**
2. **Ordinateur uniquement** : clavier et souris. Pas de commandes tactiles.
3. **Aucun message à l'écran en dehors des interactions** : seulement les invites « E … », les dialogues, les mini-jeux, l'état de la voile, la carte de prise de pêche et le vers trouvé en creusant. Pas de tutoriel, de notification ni de mini-carte.
4. **Presque tout est généré par code** : géométrie, textures et sons. Seules exceptions : les deux modèles animés `Parrot.glb` et `Flamingo.glb` des exemples three.js r128 (`examples/models/gltf/`).
5. **Fluide** : viser 60 images/s sur un ordinateur ordinaire (voir § 20).
6. Aucune donnée personnelle dans le code ni dans les commits.

---

## 2. Technique

- **Three.js r128** (`https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js`) et `GLTFLoader` 0.128.0 (`https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js`). Garde cette version : les shaders modifiés en dépendent.
- JavaScript simple, scripts classiques partageant leurs variables globales, **sans compilation ni framework**. Le site doit marcher tel quel sur GitHub Pages (ajoute `.nojekyll`).
- Polices Google : **Fredoka** (400, 600) pour l'interface, **Cormorant Garamond** italique 500 pour les vers.
- En local : `python -m http.server 8000`, puis `http://localhost:8000/index.html`.

| Fichier (ordre de chargement) | Contenu |
|---|---|
| `index.html` | Interface, styles, balises script |
| `world.js` | Rendu, terrain, eau, ciel, outils de géométrie, végétation, oiseaux et insectes |
| `village.js` | Village, collisions des murs et sols, personnages, dialogues, banjo |
| `models.js`, `assets.js` | Les deux .glb en base64, leur chargement et leur animation |
| `sea.js` | Voilier, pêche, plongée, vie marine, sauvegarde |
| `extra.js` | Tortue, phare et professeur, scène d'arrivée |
| `game.js` | État, ciel et heure, joueur, objets, interactions, menu, terraformation, sons, boucle, démarrage |

**Ordre de démarrage** : île sauvegardée ou générée → post-traitement → terrain → eau → ciel → végétation → distance à la côte → village → objets édités → herbe proche → vie → objets tenus → banjo → .glb → mer → tortue, phare, intro → progression → cachettes → entrées, menu, terraformation → bouton « Jouer ».

**Repère** : x vers l'est, z vers le sud (nord = −z), y vers le haut, 1 unité = 1 m, niveau de la mer = 0. Le regard d'un lacet `yaw` est (−sin yaw, −cos yaw). Rotation de caméra en `YXZ`.

**Hasard reproductible** : générateur `mulberry32` à graine partout où le monde est construit, pour avoir la même île à chaque chargement.

---

## 3. Rendu

- Caméra : champ 68°, plans 0,06 et 3400. Sortie sRGB, anticrénelage, ratio de pixels limité à 2.
- Rendu dans une cible multi-échantillonnée, puis **post-traitement** : halo chaud des zones très claires (8 prélèvements, seuil 0,86), saturation 1,22, contraste doux 0,32, ombres froides et lumières chaudes, vignettage 0,16.
- **Ombres** : lumière directionnelle, carte 2048, zone de ±70 m autour du joueur, PCF doux, recalculées une image sur deux.
- Une lumière hémisphérique, une directionnelle (soleil ou lune).
- **Matériau commun** `mat(options)` : `MeshLambertMaterial` à couleurs de sommet, modifié par `onBeforeCompile` pour ajouter grain procédural, veines d'écorce, vent, faces arrière assombries et brouillard maison. Une couleur de sommet avec **r > 1,6** est une surface lumineuse la nuit (fenêtres, lanternes : `(2.0, 1.4, 0.6)`).
- **Vent dans les shaders** : flexion de l'ensemble (carré de la hauteur), rafales qui traversent l'île, flexion de détail par feuille (attribut `aW` : souplesse, phase). L'herbe a des vagues de vent visibles qui l'éclaircissent.
- **Brouillard** exponentiel 0,0022, teinté par le soleil quand on regarde vers lui, plus une **brume basse** par nappes, qui apparaît progressivement entre 25 et 140 m de distance.
- Une texture de bruit répétable 256×256 (3 fréquences dans R, V, B), générée au démarrage, sert partout.

Code exact : annexe B et C.

---

## 4. L'île

- Grille de hauteurs **301 × 301** sur **720 m** de côté, maille 2,4 m. Fonctions communes : `heightAt` (bilinéaire), `slopeAt`, `coastDist` (grille 145², distance à la mer), `groundAt` = maximum du terrain, des planchers et du dessus des rochers.
- Côte irrégulière d'environ 212 m de rayon, avec une **baie** au sud-ouest (village) et un **cap** au nord-est (phare). Alternance de plages douces et de falaises de 8 à 19 m.
- **Montagne** vers (8, −42), environ 127 m, avec des crêtes. Seconde colline vers (105, 85). Terrasses de 7,5 m par endroits. **Ravine** qui descend vers l'est. **Cinq îlots** rocheux au large.
- Village aplani à 2,9 m autour de (−78, 96). Plateau du phare à 16,5 m autour de (212, −128).
- **Érosion hydraulique** : 90 000 gouttes, village, cap et bord de mer protégés, puis léger lissage.
- **Matière du sol** calculée dans le shader selon hauteur et pente : sable (rides, grains, sable mouillé qui suit la dernière vague), herbe à trois teintes sans répétition visible, terre, roche à strates, fond marin clair. Caustiques animées quand le joueur est sous l'eau.

Code exact : annexe A et D. **Repères mesurés** pour vérifier que tu obtiens la même île : sommet 127,4 m ; réapparition (0 ; 183) à 1,1 m ; verger de pommiers (92,8 ; 129,7), cerisiers (−119,5 ; 11), orangers (−102,8 ; −61,9), citronnier (−18,7 ; 103,3).

---

## 5. La mer

- Deux plans : fin de 760 m (460² mailles) près de l'île, grossier jusqu'à 2700 m au large, sans joint visible.
- Couleurs : turquoise `#7ff5dc` sur le sable → `#14bfe0` → bleu profond `#0a55c4`. Écume blanche.
- **Houle** portée par le vent, **rouleaux** qui se resserrent et grandissent près du rivage puis déferlent, **ressac** qui monte et descend lentement sur la plage (période ≈ 11,4 s, montée sur 30 % du cycle), dentelle d'écume, filets d'écume au large, reflets de Fresnel, éclats et traînée dorée au soleil bas.
- La côte exposée au vent reçoit des vagues plus fortes. La hauteur de l'eau sert aussi au JavaScript (`waterLevel`, même formule que le shader) pour les pas, les objets qui flottent et le bouchon.

Code exact : annexe E.

---

## 6. Ciel, heure et vent

- Une journée de 24 h dure **12 minutes** à vitesse ×1. Départ à 8 h 36. Jour de 5,7 h à 18,7 h.
- Ciel en trois couleurs (horizon, milieu, zénith), disque et halo du soleil, lune, 1 400 étoiles. Deux couches de **nuages peints à plat**, éclairés côté soleil, à liseré doré en contre-jour, poussés par le vent à des vitesses différentes, assez lentement.
- Interpole linéairement entre ces étapes. `star` est aussi le degré de nuit `SKY.night`, `cov` le seuil de couverture nuageuse, `sI` et `hI` les intensités des lumières :

```js
const NIGHT = { top: '#050a2a', mid: '#0e1c4a', hor: '#1f3468', sun: '#8aa4f0', sI: 0.36, hs: '#4a62b8', hg: '#22305a', hI: 0.72, glow: '#3a4a90', tint: '#3d4d95', cloud: '#1c2850', lit: '#46589a', star: 1, cov: 0.56 };
const KF = [
  Object.assign({ h: 0 }, NIGHT), Object.assign({ h: 4.6 }, NIGHT),
  { h: 6.0, top: '#2c4cb0', mid: '#f08a9a', hor: '#ffbe7a', sun: '#ffa060', sI: 0.8, hs: '#a090e8', hg: '#8a5c50', hI: 0.75, glow: '#ff8a50', tint: '#e0a0b0', cloud: '#8a5a90', lit: '#ffb48a', star: 0.1, cov: 0.53 },
  { h: 8.2, top: '#1466e0', mid: '#55b4f8', hor: '#f2ecc8', sun: '#ffe9b8', sI: 1.05, hs: '#b4d4ff', hg: '#a89858', hI: 0.78, glow: '#fff0c0', tint: '#ffffff', cloud: '#a8bce0', lit: '#ffffff', star: 0, cov: 0.56 },
  { h: 13, top: '#0f5fdc', mid: '#4eaef8', hor: '#eef0d4', sun: '#fff2d2', sI: 1.1, hs: '#bcdcff', hg: '#b0a25c', hI: 0.82, glow: '#fff4d0', tint: '#ffffff', cloud: '#b0c4e6', lit: '#ffffff', star: 0, cov: 0.57 },
  { h: 16.8, top: '#2a5cc8', mid: '#f8b070', hor: '#ffd070', sun: '#ffb45c', sI: 1.1, hs: '#a890e8', hg: '#a07050', hI: 0.75, glow: '#ffa040', tint: '#ffe4c4', cloud: '#a878a8', lit: '#ffd098', star: 0, cov: 0.54 },
  { h: 18.5, top: '#28247c', mid: '#d0468a', hor: '#ff7030', sun: '#ff6a38', sI: 0.85, hs: '#9a70e0', hg: '#8a4a68', hI: 0.9, glow: '#ff4a20', tint: '#e088a0', cloud: '#5a3078', lit: '#ff7a5a', star: 0.12, cov: 0.53 },
  { h: 20.0, top: '#0c144a', mid: '#2a2a78', hor: '#52388a', sun: '#8094e0', sI: 0.28, hs: '#5a6ac0', hg: '#2a3460', hI: 0.75, glow: '#52388a', tint: '#4a5598', cloud: '#221c50', lit: '#4a4690', star: 0.8, cov: 0.55 },
  Object.assign({ h: 24 }, NIGHT)
];
```

- Le soleil passe la main à la lune sans saut : l'intensité s'éteint sous l'horizon.
- **Vent automatique** : direction qui dérive lentement, force entre 0,15 et 1 autour de 0,58. Il pilote végétation, vagues, nuages, voile, pollen, pétales et sons.
  - cap = 40 + 70·sin(0,011t) + 110·sin(0,0043t + 1) + 0,3t (degrés, direction **vers** laquelle il souffle)
  - force = 0,58 + 0,3·sin(0,017t + 2) + 0,14·sin(0,05t)

Shader exact : annexe F.

---

## 7. Végétation et nature

### Construction
- Outil `GB` qui accumule triangles, normales, couleurs et souplesse, puis fabrique une seule géométrie. Primitives : `limb` (branche), `tube` (tube continu le long d'un chemin), `leaf`, `frond`, `blade` (feuille de bananier), `cleaf` (feuille cartoon), `puff` (touffe d'arbre), `palmLeaf`, `skirt` (étage de sapin), `growTree` (arbre ramifié récursif).
- **`puff` est la signature visuelle** : trois dômes empilés à bord dentelé, plus clairs vers le haut, dessous sombre. Chaque bouquet d'arbre a un lobe principal et 2 ou 3 petits.

### Espèces et répartition
Placement par tirage dans ±330 m avec règles de hauteur, pente et bruit. Les cultures, le village, le cap et la plage de départ restent dégagés. Teinte légèrement variée pour chaque plante.

| Espèce | Nombre | Échelle | Où |
|---|---|---|---|
| Pommier / Cerisier rose / Oranger | 13 / 12 / 12 | 0,7–1,6 | Trois vergers de 25 m de rayon |
| Citronnier | **1 seul** | 1,3 | Colline, dans un cercle de 11 pierres blanches de 4,2 m |
| Palmier (droit, penché, tordu) | 75 + 45 + 40 visés | 0,65–1,45 | Plages, 1 à 3,6 m d'altitude, **courbés vers la mer** |
| Grand arbre de jungle (contreforts, 7 lianes à feuilles) | 230 | 0,55–1,6 | 3,6–34 m, par massifs |
| Frangipanier à fleurs | 45 | 0,6–1,7 | 2,8–16 m |
| Pin colonnaire (7 jupes) | 150 | 0,5–1,6 | 16–78 m |
| Fougère arborescente | 120 | 0,8–1,4 | 4–40 m |
| Bananier / Bambou | 70 / 50 | 0,8–1,35 | 3–18 m, par massifs |
| Buisson / Buisson de jungle | 1200 / 900 | 0,6–1,6 | 3–45 m |
| Buisson à baies | 60 | 1,2–2 | 3,2–30 m |
| Fougère / Fougère bleutée / Grandes feuilles | 1400 / 550 / 700 | 0,7–1,7 | Sous-bois |
| Herbe / Herbe sèche | 3500 / 1500 | 1–2 | 2,5–60 m |
| Hibiscus / Marguerites / Lupins | 520 / 700 / 450 | 0,9–1,6 | Par taches ; lupins au-dessus de 12 m |
| Rocher | 320 | 0,5–3,4 | Montagne, pentes ; **on peut grimper dessus** |
| Galet / Coquillage spiralé / Coquille en éventail / Étoile de mer | 320 / 110 / 110 / 60 | — | Plages (galets aussi au sommet) ; **ramassables** |
| Bois flotté | 36 | 0,8–1,6 | Plages |

S'y ajoute une **herbe dense autour du joueur** : grille de 100 × 100 touffes, pas de 0,55 m, qui se replace à mesure qu'on avance et s'efface au loin.

Règles, graines, bruits et réglages de vent exacts : annexe G. Géométries clés : annexe H.

### Fruits
Pommes, cerises, oranges, citrons, baies : formes rondes, reflet blanc, petite feuille. Accrochés **au bord des touffes**, ils bougent avec elles. Environ 230 pommes, 310 cerises, 260 oranges, 28 citrons, 700 baies. Un fruit cueilli repousse après 150 s.

### Vie
- 9 mouettes qui planent près des côtes, 4 vols de 5 à 9 oiseaux sombres en V. Ils disparaissent la nuit. Ailes en deux segments articulés.
- **7 flamants roses** (.glb animé) en formation, vers 34 m de haut, sur une ellipse de 250 × 200 m, le jour. Vérifie qu'ils volent bien tête en avant.
- 26 papillons (4 couleurs) autour des hibiscus, 70 lucioles la nuit, 320 grains de pollen le jour, 260 pétales qui tombent dans la cerisaie, 6 filets de vent blancs quand il souffle fort.

---

## 8. Joueur et commandes

Utilise `event.code` : le jeu marche alors en AZERTY et en QWERTY. Touches affichées en AZERTY.

| Touche | Action |
|---|---|
| ZQSD ou flèches / Maj / Espace | Marcher / courir / sauter |
| Souris | Regarder (pointeur verrouillé au clic) |
| E | Interagir : cueillir, ramasser, parler, monter à bord, jouer |
| Clic | Creuser, lancer, pêcher ; maintenu : viser à la longue-vue |
| Tab maintenu | Roue d'objets : souris pour choisir, relâcher pour prendre |
| Molette, 1 à 9 | Changer d'objet |
| M maintenue | Lever le poignet et lire la montre |
| L | Lanterne |
| F | Terraformation |

- Œil à 1,66 m, marche 4,5 m/s, course 8,2 m/s, saut 6,6 m/s, gravité 21. Accélération douce, léger balancement de tête, pas synchronisés avec les sons.
- Rayon de collision 0,35 m : troncs infranchissables, **rochers franchissables par-dessus**, murs, personnages.
- Pentes : ralenti au-delà de 0,85, bloqué au-delà de 0,95, glisse au-delà de 1,05. Descendre est toujours possible.
- L'eau ralentit. **On ne nage pas** : au-delà de 0,85 m de fond, le joueur est arrêté.
- Si le navigateur refuse le verrouillage de la souris 3 fois de suite, passer au regard par glisser-déposer.
- Tout relâcher quand la fenêtre perd le focus.

---

## 9. Mains et objets

**Bras façon Firewatch** : formes lisses, doigts épais effilés, manche kaki retroussée en deux plis, montre au poignet gauche. Couleurs : peau `#e3a77f` / `#cf8e6a`, tissu `#a8915c` / `#8a7546`. Poing fermé pour les outils, main ouverte pour les petits objets. Transitions souples, balancement en marchant, bras qui pompent en courant.

| Objet | Détails |
|---|---|
| ✋ Mains libres | Bras visibles seulement en courant |
| Pelle | Manche en frêne, poignée en D, douille, fer galbé. Geste : lever, planter, retirer |
| 🧭 Boussole | Laiton, couvercle ouvert, rose des vents dessinée, lettres N S E **O**, aiguille à ressort amorti vers le nord |
| 🔭 Longue-vue | Trois tubes de laiton. Clic maintenu : champ de 68° à 13°, masque rond |
| 🏮 Lanterne | Main gauche, flamme vacillante, lumière chaude portée 16 m, plus forte la nuit |
| Montre | Cadran réel : heures, minutes, secondes à l'heure du jeu |
| 🎣 Canne à pêche | Donnée par Gaspard |
| 🏏 Batte | Seulement au jeu de la tortue |
| Fruits, galets, coquillages, étoiles, poissons | Comptés dans l'inventaire ; **se lancent au clic** (sauf les poissons) |

- **Lancer** : élan puis jet à 15 m/s plus la vitesse du joueur. L'objet rebondit, s'arrête et se ramasse, ou flotte et dérive au vent. 26 objets lancés au maximum, 40 s de vie.
- **Creuser** : 8 cachettes de terre meuble marquées d'une croix de bois. Trois coups de pelle ouvrent la cachette : petit creux dans le terrain, arpège, et **un vers du poème** s'affiche en italique avec « Fragment n / 8 », sur la même carte discrète que les prises de pêche. Ailleurs, un simple éclat de terre.

Cachettes (angle en radians depuis l'est, altitude min, max ; chercher du large vers le centre, pente < 0,45) et vers associés, dans l'ordre :

```js
  const defs = [[1.25, 1.3, 2.0], [0.3, 4, 9], [2.6, 4, 10], [3.6, 1.3, 2.2], [4.4, 12, 22], [5.3, 5, 12], [1.9, 24, 36], [4.9, 44, 60]];
const POEM = [
  'Sous le sable, la mer garde ses lettres.', 'Chaque fougère est une main ouverte vers la pluie.', 'Le vent ne possède rien, et pourtant tout lui obéit.',
  'Les marées sont la respiration d\'un géant qui rêve.', 'Celui qui creuse trouve d\'abord le silence.', 'La montagne se souvient d\'avoir été une île plus petite.',
  'Aucune carte ne dit où commence le soir.', 'Tu es arrivé à la nage ; tu repartiras plus léger.'
];
```

**Invites** (en bas au centre) : « E Cueillir une pomme / des cerises / une orange / le citron / des baies », « E Ramasser le galet / le coquillage / la coquille / l'étoile de mer », « E Parler à … », « E Jouer du banjo », « E Monter à bord », « Clic Creuser », « Prends ta pelle pour creuser ici ». La cible est l'objet le plus proche du centre du regard, à moins de 3 à 4 m.

---

## 10. Le village : le Mouillage du Kraken

Repère local : origine (−78, 96), `u` vers la mer (direction opposée au centre de l'île), `v` le long de la côte : `vp(u,v) = origine + VD·u + VP·v`, `VD = origine/|origine|`, `VP = (−VD.z, VD.x)`. Pas de plantes dans les bâtiments ni sur la place (rayon 9 m).

### Taverne « Le Kraken Assoiffé »
Au point (−15, 0), façade vers la mer, 14 × 10 m, murs de 3,8 m. **On y entre à pied**, sans chargement. Soubassement de pierre, planches irrégulières, toit rouge `#a8432f`, cheminée, volets bleu-vert, porche à lanternes, enseigne peinte. À l'intérieur : comptoir, étagères de 30 bouteilles, tonneaux, 4 tables avec tabourets et chopes, lanternes suspendues, gouvernail au mur, scène surélevée avec tabouret et **banjo sur support**. Lumière chaude, plus forte la nuit. Le bruit de la mer s'atténue dedans.

### Autour
- **6 maisons** de pirates de 5 × 4,4 m, pas cubiques : toit pentu un peu de travers, lucarne, appentis, cheminée de pierres empilées, porche, colombages, volets, jardinières fleuries, lanterne. Position (u, v), mur, toit, boiseries, toutes tournées vers la place :

```js
  const homes = [[-3, -17, '#4f9aa0', '#c9a55a', '#2f5a5e'], [8, -21, '#d9a441', '#a8432f', '#7a4a20'], [-4, 18, '#c0503a', '#c9a55a', '#6a2a1e'], [7, 22, '#e8dcc0', '#3f6a8a', '#5a4a3a'], [-22, -17, '#7a9a5a', '#a8432f', '#3e5a2a'], [-24, 17, '#d9a441', '#3f6a8a', '#7a4a20']];
```

- **Ponton** de 2,4 m de large à 2,1 m de haut, en v = 9, de la plage (u = 11) à l'eau profonde (u = 56), avec garde-corps en corde.
- Puits en (2, 0), drapeau pirate noir, 7 réverbères, 6 tonneaux, 3 piles de caisses, filets qui sèchent, barque, tas de bois, 2 canons vers la mer, 6 palmiers.
- La nuit, fenêtres, lanternes et place s'illuminent.

### Habitants
Personnages cartoon articulés (tête, bras, jambes, tronc), aux proportions plutôt réalistes, avec chapeau, barbe, moustache, bandeau, jambe de bois ou crochet selon chacun. Ils respirent, tournent la tête vers le joueur à moins de 6 m et se tournent vers lui en parlant.

| Personnage | Lieu | Attitude et allure |
|---|---|---|
| Barbe-Grise | Près du puits | Debout ; tricorne, barbe grise, gilet bleu, jambe de bois |
| Mélusine | Derrière le comptoir | Essuie un verre ; chignon, tablier, gilet bordeaux |
| Joséphin | Bord de scène | Assis ; chapeau de paille, moustache, gilet vert |
| Le Borgne | Table | Boit ; bandana bleu, bandeau, crochet |
| Marguerite | Table | Boit ; cheveux roux, casquette |
| Rosalie | Filets | Raccommode ; chignon, ceinture rouge |
| Gaspard | Bout du ponton | Pêche assis ; chapeau de paille, barbe |
| Tobias | Fait le tour de la place | Marche à 1,3 m/s ; tricorne, grande taille |
| Hector | Contre les tonneaux | Dort assis ; bandana rouge, gros ventre |
| Capitaine Coco | Sur un réverbère près du ponton | Perroquet .glb animé |
| Lila | Près de la place | Debout ; tunique jaune, ceinture rouge, chignon |
| Bartholomé | Stand de la tortue | Debout ; chapeau de paille, gilet turquoise |
| Professeur Anselme | Établi du phare | Bricole ; cheveux et barbe blancs, lunettes sur le front |

Réglages exacts des neuf premiers :

```js
  add('barbe', 'Barbe-Grise', { shirt: '#e8e0cc', vest: '#3a5a7a', pants: '#4a4038', hat: 'tricorne', beard: '#d8d4cc', hair: '#c8c4bc', belly: 1.25, peg: 1, nose: '#d88a6a' }, pl0, 'idle', face(pl0, vp(12, 0)));
  const bar = T(-2, -3.6); add('melusine', 'Mélusine', { skin: '#c98a5e', shirt: '#f0e6d0', vest: '#7a2a3a', pants: '#5a3a3a', hair: '#3a2014', bun: 1, apron: '#e8e0d0', h: 0.95, earring: 1 }, bar, 'bar', ang);
  josephinNPC = add('josephin', 'Joséphin', { skin: '#8a5a3a', shirt: '#d9c48a', vest: '#2f5a3a', pants: '#3a3a4a', hat: 'straw', mous: '#2a1a10', hair: '#2a1a10', h: 1.05, sleeves: 1 }, T(3.6, -3.0), 'sit', ang + 1.2);
  add('borgne', 'Le Borgne', { shirt: '#c8b89a', pants: '#3a3028', hat: 'bandana', hatc: '#2f4a7a', patch: 1, beard: '#5a3a24', belly: 1.3, hook: 1 }, T(-3.2 + 1.05 * Math.cos(-3.2), 1.4 + 1.05 * Math.sin(-3.2)), 'sit', 0, { drink: 1 });
  add('marguerite', 'Marguerite', { skin: '#f0c0a0', shirt: '#4a7a9a', pants: '#3a3a4a', hair: '#a84a24', hat: 'cap', hatc: '#3a2a20', h: 0.92 }, T(0.6 + 1.05 * Math.cos(0.6), 2.4 + 1.05 * Math.sin(0.6)), 'sit', 0, { drink: 1 });
  const rp = vp(10.5, -6.2); add('rosalie', 'Rosalie', { skin: '#a8704a', shirt: '#e8d8b8', sash: '#c0392b', pants: '#6a4a3a', hair: '#1a1210', bun: 1, h: 0.95 }, rp, 'work', face(rp, vp(11, -7)));
  const gp = TAV.pierEnd; add('gaspard', 'Gaspard', { shirt: '#e0d8c0', vest: '#5a4a3a', pants: '#3a4a5a', hat: 'straw', beard: '#7a6a5a', hair: '#7a6a5a' }, { x: gp.x, z: gp.z, y: deckH + 0.04 }, 'fish', ang, { sitPier: 1 });
  add('tobias', 'Tobias', { shirt: '#7a3a2a', pants: '#2f3a4a', hat: 'tricorne', hatc: '#3a2a1a', mous: '#4a2a1a', hair: '#4a2a1a', h: 1.08 }, vp(6, -6), 'walk', 0, { path: [[6, -6], [8, 6], [-2, 11], [-9, 4], [-9, -5], [0, -10]].map(([u, v]) => vp(u, v)), wi: 0 });
  const hp = vp(-6.2, 4.4); add('hector', 'Hector', { shirt: '#b8a888', pants: '#4a3a2a', hat: 'bandana', hatc: '#8a2a2a', beard: '#3a2a1a', belly: 1.4 }, hp, 'sleep', face(hp, vp(0, 4)));
```

### Dialogues à choix
Boîte en bas de l'écran : nom en jaune, texte, réponses numérotées. Chiffres, flèches ou Z/S, E pour valider, clic, Échap pour fermer. Se ferme si on s'éloigne de plus de 4,5 m. Le personnage qui parle gesticule. Format : `nœud: { t: texte, c: [[réponse, nœud suivant ou null, effet]] }`. **Reprends ces textes mot pour mot** (`FR.fish` = poissons possédés, `G.hasRod` = canne obtenue) :

```js
const DIALOG = {
  barbe: {
    start: { t: 'Encore un naufragé... Bienvenue au Mouillage du Kraken, moussaillon. Tu as la tête de quelqu\'un qui a nagé longtemps.', c: [['Où suis-je exactement ?', 'ile'], ['Qui êtes-vous ?', 'qui'], ['Je vais me débrouiller.', null]] },
    ile: { t: 'Sur l\'Île aux Fougères. Le vent y décide de tout, même de l\'humeur du cuisinier. Au nord-est, il y a un phare ; au centre, la montagne.', c: [['Et ce phare ?', 'phare'], ['Merci.', null]] },
    phare: { t: 'Un savant y vit. Il invente des machins qui font « bzzt ». On dit qu\'il cherche quelqu\'un pour essayer ses inventions.', c: [['Intéressant.', null]] },
    qui: { t: 'On m\'appelle Barbe-Grise. J\'ai navigué sur sept mers, et je me suis perdu sur six. Ici, au moins, je sais où est la taverne.', c: [['La taverne ?', 'tav'], ['Au revoir.', null]] },
    tav: { t: 'Le Kraken Assoiffé, juste derrière. Mélusine y sert la meilleure soupe de poisson à cent milles à la ronde. La seule, aussi.', c: [['J\'y vais.', null]] }
  },
  melusine: {
    start: { t: 'Bienvenue au Kraken Assoiffé ! Essuie tes pieds, le sable c\'est pour la plage. Qu\'est-ce que je te sers ?', c: () => [['Une soupe de poisson.', 'soupe'], ...(FR.fish > 0 ? [['J\'ai pêché un poisson pour toi.', 'merci', 'giveFish']] : []), ['Du travail, plutôt.', 'job'], ['Rien, merci.', null]] },
    merci: { t: 'Oh ! Il est encore tout frétillant. Ce soir, soupe pour tout le monde... et la première assiette est pour toi.', c: [['Avec plaisir.', null]] },
    soupe: { t: 'Ha ! Il faudrait d\'abord du poisson. Gaspard, sur le ponton, n\'a rien pris depuis mardi. Ou depuis l\'an dernier, je ne sais plus.', c: [['Je vais voir Gaspard.', null], ['Autre chose ?', 'start']] },
    job: { t: 'Joséphin a perdu le rythme, et les clients s\'ennuient. Si tu sais jouer du banjo, la scène est à toi. Le banjo est sur son support.', c: [['Je vais essayer !', null, 'banjoHint']] }
  },
  josephin: {
    start: { t: 'Ah, tu as l\'air d\'avoir des doigts agiles. Tu sais tenir un banjo ?', c: [['Montre-moi comment.', 'how'], ['Pas vraiment.', 'non']] },
    how: { t: 'Quatre cordes, quatre touches : D, F, J et K. Pince la corde quand la note arrive sur le cercle. Le banjo t\'attend sur la scène.', c: [['Compris !', null]] },
    non: { t: 'Personne ne sait, au début. Même pas moi. Surtout pas moi, d\'ailleurs.', c: [['Bon, j\'essaierai.', null]] },
    after: { t: 'Pas mal du tout ! Les vieux loups de mer ont tapé du pied, c\'est bon signe. Reviens quand tu veux.', c: [['Merci !', null]] }
  },
  rosalie: {
    start: { t: 'Les filets, c\'est comme les histoires : il faut les raccommoder tous les jours, sinon tout s\'échappe.', c: [['Il y a des poissons ici ?', 'poisson'], ['Bonne journée.', null]] },
    poisson: { t: 'Des dorés dans les eaux chaudes du sud, des rayés près des rochers, et des requins paresseux au large. Mais sans bateau...', c: [['Où trouver un bateau ?', 'bateau'], ['Merci.', null]] },
    bateau: { t: 'La barque au bord de l\'eau appartient à Gaspard. Le voilier, lui, attend un capitaine depuis longtemps.', c: [['Je retiens.', null]] }
  },
  gaspard: {
    start: { t: 'Chut. Ils mordent mieux quand on se tait.', c: () => [['...', 'silence'], ['Ça mord ?', 'mord'], ...(G.hasRod ? [] : [['Tu me prêterais une canne ?', 'canne', 'giveRod']])] },
    canne: { t: 'Tiens, prends ma vieille canne. Lance au clic, attends que le bouchon plonge, et clique vite. Les plus beaux poissons sont au large... ou la nuit.', c: [['Merci Gaspard !', null]] },
    silence: { t: '...', c: [['...', 'msg']] },
    msg: { t: 'Un jour, j\'ai repêché une bouteille. Le message disait juste : « Bonjour ». Alors j\'ai répondu. J\'attends toujours.', c: [['C\'est beau.', null]] },
    mord: { t: 'Si ça mordait, je ne serais pas en train de te parler.', c: [['Pardon.', null]] }
  },
  tobias: {
    start: { t: 'Je fais ma ronde. Personne ne m\'a demandé de la faire, mais c\'est important.', c: [['Tout est calme ?', 'calme'], ['Bon courage.', null]] },
    calme: { t: 'Regarde les nuages : quand ils filent vers la montagne, la nuit sera douce. Quand ils reviennent vers la mer... ferme tes volets.', c: [['Merci du conseil.', null]] }
  },
  hector: { start: { t: 'Zzz... encore cinq minutes... Zzz...', c: [['Le réveiller.', 'reveil'], ['Le laisser dormir.', null]] }, reveil: { t: 'Hmpf ! Qui ose... ah, c\'est toi. Personne. Zzz...', c: [['...', null]] } },
  borgne: { start: { t: 'Santé ! Tu joues du banjo, toi ? Prouve-le, et la prochaine tournée est pour moi.', c: [['Marché conclu.', null]] } },
  marguerite: { start: { t: 'On raconte qu\'une fille du village réveille les dormeurs de la plage en leur jetant des cailloux. Méfie-toi si tu fais la sieste.', c: [['Je ferai attention.', null]] } },
  coco: { start: { t: 'Coco veut un citron ! Il n\'y a qu\'un citronnier ! Squaaawk !', c: [['...', null]] } }
};
```

Bartholomé, Lila et Anselme (`TT.best` = record ; `UPG` = améliorations du § 14 ; `costTxt` écrit le prix) :

```js
  DIALOG.barth = {
    start: { t: () => 'Voici Caramel, la tortue la plus casse-cou de l\'île ! Elle rêve de voler. Tu lui donnes un coup de batte ? Elle adore ça.' + (TT.best ? ' Record actuel : ' + TT.best.toFixed(1).replace('.', ',') + ' m.' : ''), c: [['Lancer Caramel !', null, 'turtle'], ['Elle ne va pas avoir mal ?', 'mal'], ['Plus tard.', null]] },
    mal: { t: 'Sa carapace est plus dure qu\'une ancre, et elle a son casque d\'aviatrice ! Elle rentre la tête, elle roule, elle rebondit... et elle en redemande.', c: [['Allons-y !', null, 'turtle'], ['Une autre fois.', null]] }
  };
  DIALOG.lila = {
    start: { t: 'Alors, naufragé, tu t\'habitues ? Moi je connais tous les recoins de l\'île. Enfin, presque tous.', c: [['Merci de m\'avoir réveillé.', 'merci'], ['Quels recoins ?', 'coins'], ['À plus tard.', null]] },
    merci: { t: 'Avec des cailloux, oui. C\'est plus poli que le seau d\'eau. Je garde le seau pour la deuxième fois.', c: [['Je retiens.', null]] },
    coins: { t: 'Il y a des croix sur l\'île, avec de la terre meuble. Creuse dessous, on y a caché des bouts de poème. Et le citronnier, il n\'y en a qu\'un. Il le sait.', c: [['Je vais chercher.', null]] }
  };
  DIALOG.anselme = {
    start: { t: () => G.metProf ? 'Ah, te revoilà ! Une nouvelle expérience ?' : 'Ah ! Un visiteur ! Je suis le professeur Anselme. Tu tombes bien : j\'ai besoin de quelqu\'un pour essayer mes inventions.', c: [['Quelles inventions ?', 'list', () => { G.metProf = true; }], ['Pourquoi vivre dans un phare ?', 'phare'], ['Au revoir.', null]] },
    phare: { t: 'La lumière est la plus vieille des inventions. Je la fais tourner la nuit pour que les bateaux trouvent leur chemin... et pour me tenir compagnie.', c: [['Montre-moi tes inventions.', 'list'], ['Au revoir.', null]] },
    list: { t: () => UPG.every(u => G.up[u[0]]) ? 'Tu as déjà tout ! Je n\'ai plus rien à t\'apprendre... pour l\'instant.' : 'Apporte-moi de quoi bricoler, et j\'améliore ton matériel. Que veux-tu ?', c: () => [...UPG.filter(u => !G.up[u[0]]).map(u => [u[1] + ' (' + costTxt(u[3]) + ')', null, () => { if (!can(u[3])) { VIL.talk.node = 'manque'; VIL.talk.need = u; renderTalk(); return 'stay'; } for (const [k, v] of Object.entries(u[3])) FR[k] -= v; G.up[u[0]] = true; saveProg(); sfx('found'); VIL.talk.node = 'ok'; VIL.talk.got = u; renderTalk(); return 'stay'; }]), ['Rien pour l\'instant.', null]] },
    manque: { t: () => 'Hmm, pour la ' + VIL.talk.need[1].toLowerCase() + ' il me faut : ' + costTxt(VIL.talk.need[3]) + '. Reviens quand tu les auras !', c: [['D\'accord.', null]] },
    ok: { t: () => 'Bzzt... clic... voilà ! ' + VIL.talk.got[1] + ' : ' + VIL.talk.got[2], c: [['Merci professeur !', 'list'], ['Au revoir.', null]] }
  };
```

---

## 11. Mini-jeu : le banjo

Façon *Guitar Hero*, sur « What Shall We Do with the Drunken Sailor » (traditionnel), ré dorien, **118 BPM**, couplet-refrain deux fois, 128 notes, environ 65 s.

- E devant le banjo : le joueur s'assoit sur la scène face à la salle, banjo en main. 4 clics de décompte.
- Manche en perspective dessiné sur un canvas 2D, 4 cordes : **D F J K**, vert `#5ad25a`, rouge `#e8453a`, jaune `#f5d04a`, bleu `#3a8ae8`. Notes en forme de peau de banjo, visibles 1,7 s à l'avance ; frettes au rythme.
- Fenêtre de ±0,14 s. « Parfait » sous 0,055 s = 100 points, « Bien » = 60. « Raté » remet la série à zéro. Multiplicateur +1 toutes les 8 notes, ×4 au plus. Une note manquée après 0,16 s casse la série.
- Son synthétisé par **Karplus-Strong** (corde pincée), accompagnement de basses et d'accords Dm / C. Le joueur produit lui-même la mélodie.
- La salle tape dans ses mains, puis acclame.
- Fin : « Les pirates en redemandent ! » (> 90 %), « Belle prestation ! » (> 60 %), sinon « Un peu rouillé... », avec notes, meilleure série et score. Échap arrête. Après plus de 8 notes réussies, Joséphin a une réplique spéciale (`after`).

Partition et son exacts : annexe I.

---

## 12. Le voilier, la pêche, la plongée

### Voilier
- Coque de 6,4 m à trois couleurs (`#7a2a24`, `#2f7a86`, `#a8794a`), pont, mât, bôme, voile carrée crème à emblème rouge, fanion, lanterne, échelle, caisse avec casque de scaphandre. Amarré au bout du ponton.
- E pour monter à moins de 4,6 m. Caméra à la troisième personne à 11 m, orbite à la souris, qui revient doucement derrière.
- **Z/S** : voile repliée, à moitié, pleine. **Q/D** : barre. Texte en bas : « Voile pleine · Z/S voile · Q/D barre ».
- Vitesse visée = voile × rendement × (3,2 + 9 × force du vent). Rendement de 0,32 contre le vent à 1 vent arrière. On avance donc toujours. Accélération lente.
- Tangage, roulis, gîte au vent et en virage, voile qui se gonfle et bat, bôme et fanion qui suivent le vent, sillage d'écume.
- Échouage si le fond remonte au-dessus de −0,75 m : choc et léger recul. Limite à 1300 m du centre.
- « E Débarquer » à moins de 9 m de la côte ou près de l'amarrage. « E Enfiler le scaphandre et plonger » si le fond est entre −3 et −40 m, presque à l'arrêt, dans les ±330 m.

### Pêche
Demander la canne à Gaspard. Clic : lancer en cloche à 9–17 m selon l'inclinaison du regard. Le bouchon flotte ; après 2,5 à 8,5 s (plus court la nuit et vers 7 h et 19 h) il plonge avec un « plop » : **cliquer dans les 1,3 s**. Sinon ça remord plus tard. Cliquer trop tôt remonte la ligne. Le poisson sort, sa carte montre nom et taille pendant 3 s. S'éloigner de 28 m remonte la ligne.

| Prise | Taille | Quand (tirage r entre 0 et 1, premier test vrai) |
|---|---|---|
| Vieille botte | — | r < 0,05 (ne compte pas) |
| Poisson-lune | 40–90 cm | nuit et r < 0,3 |
| Mérou géant | 60–110 cm | fond < −10 m et r < 0,35 |
| Poisson doré | 15–32 cm | sud (z > 40), jour, r < 0,45 |
| Bar rayé | 30–60 cm | près des rochers, r < 0,5 |
| Poisson-chirurgien | 15–25 cm | r < 0,62 |
| Poisson-clown | 8–12 cm | r < 0,68 |
| Sardine argentée | 12–22 cm | sinon |

Chaque espèce a sa silhouette et ses motifs (rayures, bandes, taches, corps haut) ; la queue ondule.

### Plongée
- **Entrée** (≈ 3 s) : en vue subjective, le casque de laiton se soulève et se pose sur la tête, « clunk », hublot rond autour de l'écran, plouf, fondu bleu.
- On **marche sur le fond** : 2,1 m/s, 3,4 en « courant », grands sauts lents (2,6 m/s, gravité 3,2). Tuyau d'air de **60 m** ; « le tuyau d'air est tendu » s'ajoute à l'invite « E Remonter sur le bateau » au-delà de 85 %.
- Ambiance : brouillard bleu-vert plus sombre en profondeur, plafond d'eau brillant, 6 rayons de lumière, caustiques, bulles et respiration toutes les 4,2 s, sons étouffés (passe-bas à 520 Hz).
- **Vie marine** posée dans un rayon de 55 m autour du bateau : 260 algues, 130 coraux branchus corail et orange, 50 coraux-cerveaux, 50 gorgones violettes, 45 éponges tubes jaunes, 18 anémones roses, 70 étoiles, 60 rochers. Poissons : 60 sardines, 18 chirurgiens, 14 dorés, 24 clowns **autour des anémones**, 8 bars, 2 lunes, 3 mérous, qui s'écartent du plongeur. **3 requins** paisibles qui gardent leurs distances. Aucun danger.

---

## 13. Caramel, la tortue casse-cou

Sur la plage près du village (départ mesuré vers (−69,8 ; 127,1)) : panneau « Le Grand Lancer », Bartholomé et Caramel, tortue à **casque et lunettes d'aviatrice** et foulard rouge. Ton tendre : elle adore ça.

1. Bartholomé lance Caramel en cloche (vol de 1,05 s) devant le joueur, armé d'une batte.
2. **Clic** au bon moment. Écart au point idéal d < 0,95 m : qualité q = 1 − d/0,95, vitesse 13 + 27q m/s, +6 si parfait (d < 0,18). Hauteur du tir selon la hauteur de frappe, direction selon le regard (±0,5 rad).
3. Elle rentre la tête, vole (gravité 12), rebondit (×0,5 en hauteur, ×0,8 à plat), roule, ricoche sur les obstacles. **Clic pile au rebond** (±0,22 s) : super rebond, vitesse ×1,35 et +4 en hauteur, 3 fois au plus.
4. L'eau ou l'arrêt termine le vol. Elle ressort la tête, contente. Distance, record sauvegardé, « Nouveau record ! ». E relance, Échap arrête.

Caméra de poursuite à 7 m derrière et 2,6 m au-dessus.

---

## 14. Le phare et le professeur Anselme

Phare rouge et blanc de 17 m sur le cap, galerie, lanterne vitrée, **double faisceau tournant la nuit** (0,6 rad/s, portée 140 m). À côté : maison à toit bleu et établi avec engrenages et télescope.

Il améliore le matériel contre des trouvailles :

| Amélioration | Prix | Effet |
|---|---|---|
| Boussole aimantée | 2 coquillages, 1 coquille | Son aiguille montre le trésor enterré le plus proche au lieu du nord. |
| Lanterne prismatique | 1 poisson, 1 citron | Elle éclaire deux fois plus loin. (portée 30 m, intensité ×1,8) |
| Longue-vue à double lentille | 2 galets, 1 étoile de mer | Le zoom est deux fois plus fort. (champ 6°) |
| Pelle à ressort | 1 pomme, 1 orange | Elle creuse plus vite et fait scintiller la terre meuble des cachettes. |
| Scaphandre renforcé | 3 poissons | Tuyau d'air deux fois plus long et pas plus légers sous l'eau. (120 m, vitesse ×1,35) |

---

## 15. Scène d'arrivée (≈ 38 s, à la première partie)

| Temps | Scène |
|---|---|
| 0–7,2 s | Fin d'après-midi (17 h 24), voilier à 300 m au large, face à un vieux marin barbu à casquette : « Je ne m'approche pas plus près que ça de cette île de pirate, le reste c'est à la nage ! » Le regard se tourne vers l'île. |
| 7,2–8,6 s | On saute à l'eau, plouf, fondu bleu. |
| 8,6–13,6 s | Nage : mains en brasse, tête qui monte et descend, puis fondu au noir. |
| 15,4–21 s | Allongé sur le sable au couchant, « … ». Les **paupières** se ferment. |
| 21–26 s | Noir. Il est 8 h. Un caillou : *toc*. |
| 26–38 s | *Toc, toc.* Les yeux s'ouvrent. **Lila** jette des cailloux : « Hé ! Tu es vivant ? … Ouf. J'ai cru que la mer avait rendu un naufragé de plus. » On s'assoit. « Bienvenue sur l'île aux Fougères. Le village est par là : va voir Barbe-Grise, il connaît tout le monde. » Elle part vers le village en faisant signe. |

Sous-titres centrés en bas avec le nom de qui parle. Bouton « Passer ⏭ », aussi Échap ou Entrée. Ensuite, jeu libre sur la plage à 8 h 12, tourné vers le village. On peut la revoir depuis le menu.

---

## 16. Terraformation et éditeur d'objets

**F** ou le menu. Le joueur **vole** (22 m/s, 60 avec Maj ; Espace monte, C descend). Panneau à gauche, cercle jaune sur le sol visé.

- **Relief** : Élever, Creuser, Lisser, Aplanir (à la hauteur du premier clic), Relief (bosses naturelles), Terrasses (marches de 2,5 m). Touches 1 à 6. Pinceau 3–60 m (molette), force 1–30, bord adouci (1−d²)², hauteurs limitées entre −16 et 150. **Ctrl+Z** : 20 annulations.
- **Île** : Sauver, Copier (code texte `ILE2:` + hauteurs ×100 en Int16 base64), Coller, Réinit. Sauvegarde automatique en quittant.
- **Objets** : liste de toutes les espèces et constructions (sauf l'herbe), Poser avec aperçu transparent ou Supprimer avec cercle rouge sur l'objet visé, taille 0,2–4 (molette), R pour tourner, Réinit. objets. Sauvegarde automatique.
- En quittant : replacer plantes, fruits et cachettes, recalculer la distance à la côte, remettre le joueur au sec s'il est en eau profonde.

---

## 17. Interface

- **Accueil** : l'île vue du large, caméra qui tourne lentement (rayon 340 m, hauteur 46 m), titre, vers « Le vent connaît le chemin. Il suffit de l'écouter. », bouton jaune « Jouer » (« Chargement… » avant), touches en dessous.
- **En jeu** : petit point blanc au centre, invite, bouton ☰.
- **Menu ☰ « Réglages »** : heure du jour, vitesse du temps (Figé, ×1, ×8, ×40), vent (Auto ou direction, texte « vers le nord-est · force 3/5 »), Son, Ombres, Terraformer, Revoir l'arrivée.
- **Roue d'objets** : cercles autour d'un anneau de 300 px, icône, quantité, nom au centre.
- Couleurs : panneaux bleu nuit translucide `#0e2b3f`, accent jaune `#ffe27a`, texte foncé sur jaune `#1a3d1f`. Coins très arrondis.

---

## 18. Sons (WebAudio, 100 % synthétisés)

- **Ambiances continues** à partir de bruit filtré : mer calée sur le ressac local (s'estompe vite dès 15 m de la côte, **nulle au-delà de 45 m**), vent, feuillages, grillons la nuit.
- **Ponctuels** : chants d'oiseaux le jour dans les terres, mouettes près de la côte.
- **Musique** rare et douce : toutes les 16 à 38 s, 3 à 6 notes de ré majeur sans note sensible, avec écho, une octave plus bas la nuit. En pause pendant le banjo.
- **Pas** selon le sol : sable, herbe, roche, eau, bois ; saut et réception.
- **Effets distincts** pour : cueillir, changer d'objet, coup de pelle dans l'air et dans la terre, lancer, choc, plouf, allumer la lanterne, parler, choisir, acclamations, voile, embarquement (bois), bouchon, prise, casque, respiration, batte, coup parfait, rebond, caillou, brasse, découverte (arpège ré-fa#-la-ré).

---

## 19. Sauvegarde (`localStorage`, toujours dans un `try`)

| Clé | Contenu |
|---|---|
| `ile-prog1` | Prises, améliorations, canne, inventaire, cachettes ouvertes |
| `ile-terrain2` | Île sculptée |
| `ile-edits1` | Objets ajoutés et supprimés |
| `ile-turtle` | Record de la tortue |
| `ile-intro1` | Arrivée déjà vue |

---

## 20. Performance

- Plantes en `InstancedMesh` par **tuiles de 120 m**. Deux niveaux de détail, bascule vers **75 m** selon la taille : la version lointaine **rejoue les mêmes tirages aléatoires**, c'est donc le même arbre en plus simple.
- Petites plantes masquées au-delà de 70 à 210 m. Fruits dessinés à moins de 80 m. Personnages à moins de 140 m.
- Tests de visibilité étalés (toutes les 12 à 15 images). Obstacles dans une grille de 8 m.
- **Résolution adaptative** : moyenne sur 120 images. Au-delà de 26 ms, baisser de 0,1 (minimum 0,6) ; sous 14 ms, remonter de 0,05 ; ombres coupées en dernier recours au-delà de 40 ms.
- Pas de temps limité à 50 ms.

---

## 21. Défauts de la version précédente, à ne pas reproduire

1. **Les vers du poème ne s'affichaient jamais** : la fonction d'affichage était vide. Ils doivent apparaître (§ 9).
2. Les **cachettes ouvertes n'étaient pas sauvegardées**, et l'inventaire l'était seulement après une pêche ou une amélioration. Sauvegarde à chaque changement.
3. La **Pelle à ressort** promettait de faire scintiller les cachettes sans le faire. Ajoute de petites étincelles.
4. Le son d'embarquement « bois » n'existait pas ; « choc » et « plouf » étaient définis deux fois, la seconde version étant ignorée.
5. La **douille de la pelle** manquait : code avalé par un commentaire `//` au milieu d'une ligne.
6. Donner le dernier exemplaire d'un objet tenu en main le laissait affiché : revenir aux mains libres.
7. La caméra de la tortue traversait les feuillages : la rapprocher en cas d'obstacle. La tortue pouvait filer vers la jungle quand la plage tourne : guider doucement sa trajectoire vers le sable.
8. Ne nomme pas une variable `patch` en GLSL : mot réservé.

---

## 22. Méthode de travail

Avance par étapes. À chacune, lance le jeu, regarde une capture, corrige, puis enregistre un commit clair.

1. Rendu, terrain, eau, ciel, déplacement.
2. Végétation, vent, niveaux de détail, vie.
3. Mains, objets, cueillette, lancer, cachettes, sons.
4. Village, taverne, personnages, dialogues.
5. Banjo, tortue.
6. Voilier, pêche, plongée.
7. Phare, améliorations, arrivée.
8. Terraformation, éditeur, sauvegarde, menu.
9. Optimisation, vérification finale, fiche `CLAUDE.md` (architecture, pièges, état).

**Tester sans écran** : Playwright et Chromium en rendu logiciel, Three.js servi depuis `node_modules`. Ajoute `window.sim(n)` pour avancer de n images sans dessiner. Le rendu logiciel est lent et déclenche la résolution adaptative : n'en tire pas de conclusion sur la fluidité réelle.

### Le jeu est terminé quand
- [ ] La page se charge sans aucune erreur en console, en local et sur GitHub Pages.
- [ ] Les repères du § 4 sont retrouvés.
- [ ] L'arrivée se joue, se passe et se revoit.
- [ ] On traverse l'île à pied, on entre dans la taverne et on marche sur le ponton sans passer à travers un mur ni tomber dans le vide.
- [ ] Les 13 habitants ont leurs textes exacts, tous les choix mènent quelque part.
- [ ] Chaque objet se prend, s'anime et s'utilise ; les 5 améliorations ont un effet visible.
- [ ] Les 8 cachettes sont accessibles et montrent leur vers ; elles restent ouvertes après rechargement.
- [ ] Banjo et tortue se jouent jusqu'au bout ; le record est gardé.
- [ ] On monte à bord, navigue, pêche les 7 espèces, plonge, remonte et débarque sans rester coincé.
- [ ] Une île sculptée et des objets posés survivent au rechargement ; Ctrl+Z fonctionne.
- [ ] Aube, midi, couchant et nuit ont chacun leur ambiance, vérifiée par capture.
- [ ] Aucun texte anglais, aucun message hors interactions.

Commence maintenant par l'étape 1. Quand tout est fini, dis honnêtement ce que tu as vérifié en jouant et ce que tu n'as pas pu vérifier.
