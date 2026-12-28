// How big a monster stands on the table. Nothing here knows three.js, so it can be tested without a browser.
export const role = (c) => (c.level >= 7 ? 'ace' : c.level >= 5 ? 'medium' : 'small');
const SPAN = { small: 2.5, medium: 3.1, ace: 4.1 }; // metres across on the board
// The rank shows at a glance: how much of the picture a monster fills (square metres, seen from the table's camera) and how tall, wide and deep it may stand, by level.
// tools/measure.mjs has measured every body without its spears and wing tips; card.look holds the result.
const FILL = [2, 2, 2, 2, 2.6, 4.2, 5.4, 7.6, 9], TALL = [2.3, 2.3, 2.3, 2.35, 2.6, 3.1, 3.4, 4, 4.3], ROOM = { small: [2.6, 3.2], medium: [3.7, 4.6], ace: [4.2, 5.5] };
// Size tells the truth (docs/STYLE.md): beside the others of its deck a monster is as big as people expect. A factor on what the rank allows, so it may go beyond those limits. Where rank and true size disagree, true size wins.
const TRUE = {
  ashkarion: 1.12, // Dragon
  lodegar: 1.02, // Tech
  aurippos: 1.16, // Greek
  crostaceus: 0.88, // Cake
  nodurath: 1.11, // Topology
  bombarque: 1.13, // Starship
  alcyrix: 0.52, pavorion: 1.05, kondorath: 1.21, // Bird
  balaenor: 0.86, voxalier: 1.18, akridos: 1.22, arcanthe: 0.95, medusync: 0.79, fluxara: 1.48, snaptrix: 0.82, skaldvegg: 1.12, khepsol: 0.69, selkarth: 1.07, tesserax: 0.95, pendulux: 1.08, matronyx: 0.92, // the twenty: drawn anew, or only their size
  gobrilith: 1.12, malleor: 0.93, serrath: 0.96, carcharion: 1.12, megalorn: 1.05, // Fish: they lie straight now, their bodies stay as big as they were
  stegorin: 0.92, corvantis: 0.9, // repaired: rounder and a little smaller
};
export const factor = (slug) => TRUE[slug] ?? 1;
export function scaleOf(c) {
  const l = c.look, r = role(c), n = Math.min(c.level, 8), more = c.extra ? 1.06 : 1, own = factor(c.slug); if (!l) return own * SPAN[r] / Math.max(c.size[0], c.size[1] * 0.8, c.size[2] * 0.85);
  return own * Math.min(Math.sqrt(FILL[n] / l.area) * more, TALL[n] * more / l.tall, ROOM[r][0] / l.wide, ROOM[r][1] / l.deep);
}
