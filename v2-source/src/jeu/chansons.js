/* Trois airs originaux. Un jeton par demi-temps : note, « - » pour tenir, « . » pour se taire. */
const N = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 };
export const midi = s => { const m = /^([a-g])([#b]?)(\d)$/.exec(s); return N[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + (+m[3] + 1) * 12; };
export const ACCORDS = { G: [43, 59, 62, 67], C: [48, 60, 64, 67], D: [50, 57, 62, 66], Em: [40, 59, 64, 67], Am: [45, 57, 60, 64], Dm: [38, 57, 62, 65], Gm: [43, 58, 62, 67], A: [45, 57, 61, 64], Bb: [46, 58, 62, 65], F: [41, 57, 60, 65], E: [40, 56, 59, 64], Bm: [47, 59, 62, 66] };
const v = (acc, l) => acc.trim().split(/\s+/).map((a, i) => [a, l[i]]);
const valseA = v('G G C G Em Am D D G G C G Am D G G', ['d5 - - - b4 -', 'g4 - b4 - d5 -', 'e5 - - - c5 -', 'd5 - - - . .', 'g5 - f#5 - e5 -', 'c5 - - - e5 -', 'd5 - - - a4 -', 'd5 - - - . .', 'd5 - - - b4 -', 'g4 - b4 - d5 -', 'e5 - g5 - e5 -', 'd5 - - - b4 -', 'c5 - b4 - a4 -', 'f#4 - a4 - d5 -', 'g4 - - - - -', '. . . . d5 -']);
const valseB = v('Em Em Bm Bm C G Am D Em Em C C G D G G', ['g5 - - - e5 -', 'b4 - e5 - g5 -', 'f#5 - - - d5 -', 'b4 - - - . .', 'e5 - d5 - c5 -', 'd5 - b4 - g4 -', 'a4 - c5 - e5 -', 'd5 - - - f#5 -', 'g5 - - - e5 -', 'b4 - e5 - g5 -', 'c5 - e5 - g5 -', 'e5 - - - . .', 'd5 - b4 - d5 -', 'f#5 e5 d5 - a4 -', 'g4 - b4 - d5 -', 'g5 - - - - -']);
const krakenA = v('Dm Dm Gm A Dm Bb A Dm', ['d5 - . d5 a4 - f4 -', 'd5 - . d5 f5 - e5 d5', 'g5 - . g5 d5 - bb4 -', 'a4 - c#5 - e5 - . .', 'f5 - . f5 d5 - a4 -', 'bb4 - d5 - f5 - d5 -', 'e5 - c#5 - a4 - c#5 -', 'd5 - - - . . . .']);
const krakenB = v('F C Gm Dm Bb F A A', ['a4 - c5 - f5 - c5 -', 'e5 - g5 - e5 - c5 -', 'd5 - bb4 - g4 - bb4 -', 'a4 - d5 - f5 - . .', 'd5 d5 - d5 f5 - d5 -', 'c5 c5 - c5 a4 - f4 -', 'a4 - c#5 - e5 - g5 -', 'e5 - c#5 - a4 - . .']);
const capA = v('A A G G A A E A', ['a4 - c#5 e5 a5 - e5 -', 'c#5 - e5 c#5 a4 - . .', 'g4 - b4 d5 g5 - d5 -', 'b4 - d5 b4 g4 - . .', 'a4 - c#5 e5 a5 - e5 -', 'f#5 - e5 c#5 e5 - c#5 -', 'b4 c#5 b4 g#4 e4 - g#4 -', 'a4 - a4 - . . . .']);
const capB = v('D D A A E E A A', ['f#5 - f#5 a5 f#5 - d5 -', 'a4 - d5 - f#5 - . .', 'e5 - e5 a5 e5 - c#5 -', 'a4 - c#5 - e5 - . .', 'b4 - b4 c#5 d5 - b4 -', 'g#4 - b4 - e5 - d5 -', 'c#5 - e5 c#5 a4 - c#5 -', 'e5 - a5 - . . . .']);
export const CHANSONS = [
  { id: 'valse', nom: 'La Valse des marées', bpm: 118, temps: 3, avance: 1.75, mesures: [...valseA, ...valseB] },
  { id: 'kraken', nom: 'Le Pas du Kraken', bpm: 128, temps: 4, avance: 1.5, mesures: [...krakenA, ...krakenB, ...krakenA, ['Dm', 'd5 - - - . . . .']] },
  { id: 'cap', nom: 'Cap sur rien', bpm: 152, temps: 4, avance: 1.3, mesures: [...capA, ...capB, ...capA, ...capB, ['A', 'a5 - - - . . . .']] },
];
/** notes à jouer : { t (s), m (midi), c (corde 0–3), d (durée) } et accompagnement */
export function partition(ch) {
  const b = 60 / ch.bpm, pas = b / 2, notes = [], acc = []; let t = b * ch.temps * 2; for (let i = 0; i < ch.temps * 2; i++) acc.push({ t: i * b, type: i % ch.temps ? 'clap' : 'pied', v: 0.7 });
  let prec = null, cor = 1; for (const [a, l] of ch.mesures) {
    const A = ACCORDS[a], jet = l.split(/\s+/); if (ch.temps === 3) { acc.push({ t, type: 'corde', m: A[0], v: 0.5 }, { t, type: 'pied', v: 0.5 }); for (const k of [1, 2]) for (const m of A.slice(1)) acc.push({ t: t + k * b, type: 'corde', m, v: 0.15, sec: 0.5 }); } else for (let k = 0; k < 4; k++) { if (k % 2 === 0) { acc.push({ t: t + k * b, type: 'corde', m: k ? A[0] + 7 > 52 ? A[0] - 5 : A[0] + 7 : A[0], v: 0.5 }, { t: t + k * b, type: 'pied', v: 0.55 }); } else { for (const m of A.slice(1)) acc.push({ t: t + k * b, type: 'corde', m, v: 0.15, sec: 0.35 }); acc.push({ t: t + k * b, type: 'clap', v: 0.5 }); } }
    jet.forEach((q, i) => { if (q === '-' || q === '.') return; const m = midi(q); let d = 1; while (jet[i + d] === '-') d++; if (prec !== null) { const e = m - prec; if (e > 0) cor += e > 4 ? 2 : 1; else if (e < 0) cor -= e < -4 ? 2 : 1; if (cor > 3) cor = m > 74 ? 3 : cor - 3; if (cor < 0) cor = m < 66 ? 0 : cor + 3; } prec = m; notes.push({ t: t + i * pas, m, c: cor, d: d * pas }); }); t += b * ch.temps;
  } return { notes, acc, fin: t + b * 1.5, temps: b };
}
