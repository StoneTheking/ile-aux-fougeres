/* Petits dessins faits à la volée : enseignes, panneaux, pavillons. */
import * as THREE from 'three';
export const POLICE = '"Fraunces Variable", Georgia, serif';
export function toile(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
/** texte peint, un peu irrégulier, sur fond transparent */
export function textePeint(txt, { w = 512, h = 128, couleur = '#f4e3b4', ombre = 'rgba(20,12,6,.55)', taille = 0.62, police = POLICE } = {}) {
  return toile(w, h, x => { let t = h * taille; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `700 ${t}px ${police}`; const l = x.measureText(txt).width; if (l > w * 0.92) { t *= w * 0.92 / l; x.font = `700 ${t}px ${police}`; } x.fillStyle = ombre; x.fillText(txt, w / 2 + t * 0.05, h / 2 + t * 0.07); x.fillStyle = couleur; x.fillText(txt, w / 2, h / 2); x.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 260; i++) { x.globalAlpha = Math.random() * 0.35; x.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 9, 1 + Math.random() * 1.6); } });
}
/** emblème de l'île : crâne souriant et deux fougères croisées */
export function pavillonIle() {
  return toile(384, 256, (x, w, h) => {
    x.fillStyle = '#1b2530'; x.fillRect(0, 0, w, h); x.strokeStyle = x.fillStyle = '#e9e2cc'; x.lineCap = 'round';
    const fougere = s => { x.save(); x.translate(w / 2, h * 0.60); x.rotate(s * 0.95); x.lineWidth = 5; x.beginPath(); x.moveTo(0, 92); x.quadraticCurveTo(s * 8, 0, 0, -104); x.stroke(); for (let i = 0; i < 12; i++) { const y = 70 - i * 15, l = 27 * Math.sin((i + 1.6) / 13 * 3.0) + 5; for (const c of [-1, 1]) { x.beginPath(); x.ellipse(c * l * 0.6, y - 8, l * 0.62, 4.6, -c * 0.55, 0, 7); x.fill(); } } x.restore(); };
    x.fillStyle = '#7fb069'; x.strokeStyle = '#7fb069'; fougere(1); fougere(-1);
    x.fillStyle = '#e9e2cc'; x.beginPath(); x.ellipse(w / 2, h * 0.43, 50, 46, 0, 0, 7); x.fill(); x.beginPath(); x.roundRect(w / 2 - 28, h * 0.54, 56, 38, 12); x.fill(); x.fillStyle = '#1b2530'; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(w / 2 + s * 19, h * 0.45, 12, 14, s * 0.2, 0, 7); x.fill(); } x.beginPath(); x.moveTo(w / 2, h * 0.51); x.lineTo(w / 2 - 6, h * 0.56); x.lineTo(w / 2 + 6, h * 0.56); x.fill(); for (let i = -2; i <= 2; i++) x.fillRect(w / 2 + i * 10 - 1.5, h * 0.60, 3, 17);
  });
}
