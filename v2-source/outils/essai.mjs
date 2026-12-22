/* Banc d'essai : node outils/essai.mjs fichier-de-scenes.mjs [--taille 960x540] [--url …]
   Chaque scène : { nom, js, image } ; js s'exécute dans la page, image = false pour ne rien capturer. */
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { pathToFileURL } from 'node:url';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i > 0 ? process.argv[i + 1] : d; };
const [W, H] = arg('taille', '960x540').split('x').map(Number), dossier = arg('sortie', '/tmp/claude-0/s/079841231457/scratchpad/cap'), url = arg('url', 'http://127.0.0.1:5173/?essai=1');
const { default: scenes } = await import(pathToFileURL(process.argv[2]).href);
const nav = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const page = await nav.newPage({ viewport: { width: W, height: H } }); const journal = [];
page.on('console', m => { const t = m.text(); if (!/ReadPixels|GPU stall|vite\]/.test(t)) journal.push(m.type() + ': ' + t.slice(0, 1800)); }); page.on('pageerror', e => journal.push('ERREUR PAGE : ' + e.message + '\n' + (e.stack || '').slice(0, 600)));
page.on('requestfailed', r => journal.push('échec réseau ' + r.url())); page.on('response', r => { if (r.status() >= 400) journal.push(r.status() + ' ' + r.url()); });
const t0 = Date.now(); let code = 0;
try {
  await page.goto(url); await page.waitForFunction('window.pret === true || window.erreur === true', null, { timeout: 45000 }); if (await page.evaluate('!!window.erreur')) throw new Error('démarrage interrompu'); console.log('chargé en', ((Date.now() - t0) / 1000).toFixed(1), 's');
  for (const s of scenes) { const t = Date.now(); const r = await page.evaluate(/await /.test(s.js) ? '(async () => {' + s.js.replace(/;\s*(\[[^;]*\])\s*$/, '; return $1') + '})()' : s.js); if (r !== undefined && r !== null) console.log(s.nom, '=>', typeof r === 'string' ? r : JSON.stringify(r)); if (s.image !== false) await page.screenshot({ path: `${dossier}/${s.nom}.png`, timeout: 60000 }); console.log('  ', s.nom, ((Date.now() - t) / 1000).toFixed(1), 's'); }
} catch (e) { console.log('ÉCHEC', e.message.slice(0, 1500)); code = 1; }
console.log(journal.length ? [...new Set(journal)].join('\n').slice(0, 6000) : 'console propre'); await nav.close(); process.exit(code);
