// How big a monster stands on the table. Nothing here knows three.js, so it can be tested without a browser.
export const role = (c) => (c.level >= 7 ? 'ace' : c.level >= 5 ? 'medium' : 'small');
const SPAN = { small: 2.5, medium: 3.1, ace: 4.1 }; // metres across on the board
// The rank shows at a glance: how much of the picture a monster fills (square metres, seen from the table's camera) and how tall, wide and deep it may stand, by level.
// tools/measure.mjs has measured every body without its spears and wing tips; card.look holds the result.
const FILL = [2, 2, 2, 2, 2.6, 4.2, 5.4, 7.6, 9], TALL = [2.3, 2.3, 2.3, 2.35, 2.6, 3.1, 3.4, 4, 4.3], ROOM = { small: [2.6, 3.2], medium: [3.7, 4.6], ace: [4.2, 5.5] };
// Reference lengths from blender/monsters. H is standing height, without weapons,
// raised hands or a trophy. For a book measure its spine, never the emerging creature.
export const STATURE = {
  masquerin:2.30, galerin:2.30, cinderin:2.40, murarin:2.35, lancerin:2.25, aurorin:3.35,
  holdfast:2.42, quickstep:2.30, hardknock:2.40, kickstar:2.32, skyhook:2.98, overtime:3.05,
};
export const SPINE = { quartowl:1.06, markadder:1.12, snaptome:2, arcanthe:2.68, folianix:2.04 };
const LAYERS = { patty:1.83, cheddar:1.84, bun:1.85, burger:2.07, cheeseburger:2.31, clubossus:2.98 };
// Size tells the truth (docs/STYLE.md): beside the others of its deck a monster is as big as people expect. A factor on what the rank allows, so it may go beyond those limits. Where rank and true size disagree, true size wins.
const TRUE = {
  ovember: 0.7, kindrake: 0.75, dravenna: 0.8, rimelda: 0.8, frostvane: 0.82, cindermaw: 0.82, glacendra: 0.92, ashkarion: 0.92, // Dragon
  blottle: 0.66, // Magician's ink
  finnarel: 0.738, gobrilith: 1.24, lamnette: 0.572, malleor: 0.89, serrath: 0.87, rhincora: 1.08, carcharion: 1.07, megalorn: 1.03, // Shark: they lie straight, their bodies stay as big as they were
  gaussel: 0.612, medusync: 0.79, lodegar: 1.02, fluxara: 1.48, // Tech
  amphorax: 0.754, strixaspis: 0.72, trochelios: 0.67, aurippos: 1.16, trileon: 1.06, // Greek
  taperling: 0.74, hushby: 0.8, regnath: 1.22, // Undead
  akenelle: 0.603, snaptrix: 0.82, amanitor: 0.85, boutonelle: 0.62, verdantis: 1.012, // Plant
  stegorin: 0.98, ankylord: 1.176, domelet: 0.75, pipraptor: 0.68, tricerion: 1.316, // Dino
  chochinra: 0.62, sarakappa: 0.82, origamune: 1.12, kurohane: 1.24, kohakura: 0.96, // Yokai
  crostaceus: 0.88, krullor: 0.78, // Cake
  engrenix: 0.796, pendulux: 1.08, tickit: 0.783, clepsamir: 0.85, cuculore: 0.8, // Clockwork
  cabochip: 0.597, quadrixel: 0.697, tesserax: 0.95, // Pixel
  kartouche: 0.732, driftara: 1.18, rimbolo: 0.702, quartermane: 1.1, behemotor: 1.31, // Racer
  trefyrn: 0.86, tetranyx: 0.88, pentavyrn: 0.82, nodurath: 1.11, // Topology
  meteorn: 0.68, // Trooper
  corvantis: 0.9, bombarque: 1.13, dawnkeel: 0.92, vigilette: 0.73, sondelle: 1.07, velocyne: 0.82, hangarde: 1.12, // Starship
  tytonelle: 0.68, balaenor: 0.86, alcyrix: 0.52, rondivane: 0.5, pavorion: 1.05, kondorath: 1.21, // Bird
  khepsol: 0.69, papyrath: 0.92, benbenor: 0.631, selkarth: 1.07, akridos: 1.22, // Egypt
  skaldvegg: 0.96, skvaldur: 0.65, ursvald: 0.7, hrafnor: 0.75, vargrim: 1.12, // Norse
  matronyx: 0.92, filandrel: 0.569, springald: 0.77, // Puppet
};
export const factor = (slug) => TRUE[slug] ?? 1;
export function scaleOf(c) {
  if (STATURE[c.slug]) return (c.slug === 'skyhook' ? 2.47 : 2.35) / STATURE[c.slug];
  if (SPINE[c.slug]) return 1.32 / SPINE[c.slug];
  if (LAYERS[c.slug] && c.look) return LAYERS[c.slug] / c.look.wide;
  const l = c.look, r = role(c), n = Math.min(c.level, 8), more = c.extra ? 1.06 : 1, own = factor(c.slug); if (!l) return own * SPAN[r] / Math.max(c.size[0], c.size[1] * 0.8, c.size[2] * 0.85);
  return own * Math.min(Math.sqrt(FILL[n] / l.area) * more, TALL[n] * more / l.tall, ROOM[r][0] / l.wide, ROOM[r][1] / l.deep);
}

// Angle the figure to show a face or flank without changing its size. Long tails need a narrower turn.
const SHOWN={engrenix:.4,trochelios:.4,gaussel:.45,cabochip:.5,maestrigon:1.15,matronyx:1.15,finnarel:1.3};
export function tableTurn(c,defense=false){
  const body=c.look, k=body?scaleOf(c):0, fish=c.deck==='Fish';
  let angle=defense?1.4:SHOWN[c.slug]??.9;
  if(body && !SHOWN[c.slug]){
    while(angle>(fish?.22:.36) && (body.wide*Math.cos(angle)+body.deep*Math.sin(angle))*k>(fish?3.1:3.9)) angle-=.05;
  }
  return angle;
}
