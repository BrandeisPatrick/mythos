// How a monster fights and arrives, where its own clip does not say it. Measured with tools/aim.mjs.
// Every shooter's clip sends out its own shot and lands it about six metres of the model ahead, 1.4 high. The world stretches it to where the enemy really stands.
const FROM = { frostvane: 3.7, nepelikar: 1.7, cindermaw: 2.4, blottle: 1.8, rhincora: 3.1, stylodrax: 2.7, girasolde: 2.1, campanorex: 1.3, tesserax: 1.9, draxelor: 2.8, skirrow: 5.4, salvard: 1.3, bastigon: 3.3, corvantis: 1.7, vigilette: 2.3, dawnkeel: 2.3, hangarde: 2.6, khepharon: 2.1, verdorm: 3.4, umbrelace: 2, clepsamir: 1.4, polarion: 1.3, medusync: 1.6, fluxara: 1.8, drakhavn: 3, mantepher: 1.7, endurion: 1.7, coilopter: 4.9 }; // the muzzle or the mouth: up to there nothing is stretched
const END = { skirrow: 9.5, salvard: 10, vexillor: 7.4, arcwright: 7, bastigon: 7, corvantis: 7, hangarde: 6.9, dawnkeel: 6.9, polarion: 7, stylodrax: 6.8, khepharon: 5.8, coilopter: 8.8 }; // where it lands, if not at 6.1
const HIGH = { arcwright: 3.6, corvantis: 1.5, khepharon: 2.7 }; // rays that end higher than the rest
export const shot = (slug) => ({ from: FROM[slug] ?? 0.9, end: END[slug] ?? 6.1, high: (name) => (HIGH[slug] && /^fx_b/.test(name) ? HIGH[slug] : 1.4) });
export const hovers = (card) => /Racer|Starship|Fish|Topology/.test(card.deck); // they rush in level, they do not hop
// How high the game lifts a runner on his way (metres). Whoever strides, rolls, slides, coils or leaps in his own clip stays level.
const LEVEL = new Set(['engrenix', 'quickstep', 'skaldvegg', 'vargrim', 'heliantheon', 'amphorax', 'krullor', 'selkarth', 'catafalco', 'gobrilith', 'matronyx', 'patty', 'cheeseburger']);
export const leap = (card) => (hovers(card) || /Dino|Tech/.test(card.deck) || LEVEL.has(card.slug) || (card.look?.high ?? 0) > 1.4 * (card.look?.tall ?? 9) ? 0 : 0.35);
// How high a runner strikes, for those whose blow would go over the head of a small enemy (metres of the model): so much lower do they bring the front of the body to one who stands under 1.9 metres.
const BLOW = { glacendra: 2.1, solenake: 1.9, skyhook: 1.45, heliantheon: 2.1, serrath: 1.2, holdfast: 1.2, shizuren: 1.3, kondorath: 1.7, springald: 1.6, galerin: 1.2, pipraptor: 1.3 };
export const stoop = (card, k, tall) => (tall > 1.9 ? 0 : Math.min(1.2, Math.max(0, (BLOW[card.slug] ?? 0) * k - tall * 0.4)));
// Whose blow would pass before or beside a thin small enemy: so much nearer and so much to his right (metres of the model) does he stand to one who falls and is under 1.9 metres tall. Measured from the whole body at the hit.
const SLIM = { glacendra: [0.15, 0.32], ashkarion: [0.1, 0.22], markadder: [0.12, 0.08], catafalco: [0.12, 0.15], ankylord: [0.25, 0.14], tricerion: [0.15, 0.55], shizuren: [0.08, 0.48], kurohane: [0.2, 0.18], slicerath: [0.3, 0.28], pendulux: [0.74, 0.26], cuculore: [0.15, 0.16], pinxel: [0.2, 0.28], alcyrix: [0.15, 0.16], akridos: [0.09, 0.32], vargrim: [0.28, 0.08], hardknock: [0.12, 0], lancerin: [0.05, 0.2], aurorin: [0.05, 0.19], lodegar: [0.03, 0.1] };
export const slim = (card, tall) => (tall < 1.9 && SLIM[card.slug]) || [0, 0];
// Who winds himself round the enemy instead of running into him, and how wide his ring is at the blow (metres of the model, blender/decks/knots.py). He goes right round, no shield keeps him off.
export const grabs = (card) => ({ catenyx: 0.96, trefyrn: 1.12, pentavyrn: 1.35, nodurath: 1.55 })[card.slug] ?? 0;
// When the first shot leaves, in seconds of the clip. The game shows it flying for about a quarter of a second, however little the clip gives it (motion.js). Whoever gets a new clip with a shot enters its moment here.
const LEAVES = {
  rimelda: 1.03,
  frostvane: 0.97,
  cindermaw: 1.07,
  quartowl: 0.8,
  blottle: 0.9,
  folianix: 1.1,
  arcanthe: 1.07,
  mantepher: 1.07,
  rhincora: 1.07,
  fluxara: 0.83,
  kickstar: 1.25,
  stylodrax: 0.73,
  girasolde: 0.83,
  sylvagrand: 1,
  verdantis: 0.97,
  kohakura: 1.03,
  pavorion: 1.05,
  papyrath: 1.23,
  skvaldur: 0.77,
  umbrelace: 0.97,
  cinderin: 1.17,
  endurion: 1.07,
  drakhavn: 1.13,
  origamune: 0.93,
  chochinra: 0.93,
  macarella: 1,
  cupalier: 0.93,
  torteron: 1,
  tesserax: 0.93,
  draxelor: 0.83,
  overtime: 1.6,
  hangarde: 0.8,
  dawnkeel: 1.07,
  skirrow: 0.8,
  salvard: 0.47,
  vexillor: 0.73,
  arcwright: 0.8,
  bastigon: 1.03,
  corvantis: 0.87,
  bombarque: 0.97,
  vigilette: 0.73,
  coilopter: 0.73,
  polarion: 0.9,
  medusync: 0.8,
};
export const leaves = (card) => LEAVES[card.slug] ?? 0;
// Whoever closes round his enemy, or goes right through him, comes this much nearer than his foremost point would (metres of the model). Only against one who falls and against the crest: a shield keeps everybody out.
const INTO = {
  regnath: 0.6,
  amphorax: 0.75,
  serrath: 0.35,
  gobrilith: 0.35,
};
export const into = (card) => INTO[card.slug] ?? 0;
// Whoever does not stop at the one he strikes down but runs on through him, this far (metres of the model).
const THROUGH = {
  heliantheon: 4.4,
};
export const through = (card) => THROUGH[card.slug] ?? 0;
// Whoever's blow has a second half (he shakes, swallows, knocks again, saws) stays so much longer with the one he struck, in seconds. So does he who throws the other high: he looks on until he lands. Everybody else turns home as soon as the other has reacted.
const DWELLS = { stegorin: 0.3, tricerion: 0.35, regnath: -0.1, megalorn: 0.35, carcharion: 0.2, serrath: 0.2, malleor: 0.1, domelet: 0.2, quartermane: 0.2, driftara: 0.1 };
export const dwells = (card) => DWELLS[card.slug] ?? (/hold|roll|pull|up/.test(force(card)) ? 0.15 : 0);
// Whose jaws keep hold of the one he bites and tear him about: [the bone that bites, how long in seconds, how far out along it he hangs].
const GRIPPED = { regnath: ['jaw', 0.4, 0.72] };
export const gripped = (card) => GRIPPED[card.slug] ?? null;
// Who strikes with his tail does not look straight at the enemy when he sets off for home: this far his own clip has turned him just then (radians, against the clock seen from above). See walk() in world.js.
const BACK = { stegorin: 1.94 };
export const turned = (card) => BACK[card.slug] ?? 0;
// Whose steps are to be seen on the way to the enemy: [how long he runs, how long before the blow he has arrived], in seconds. The turn to a tail blow is made on the spot, on four feet. His clip is shown at an even pace up to the blow (motion.js), so that the feet keep time with the way.
const PACES = { stegorin: [0.72, 0.33], tricerion: [0.68, 0.03], regnath: [0.72, 0.06] };
export const paces = (card) => PACES[card.slug] ?? null;
// How quickly he turns on his own feet when he goes home (the swing of a spring, a second): mass takes its time.
const HEAVY = { megalorn: 4.5, bombarque: 4.5 };
// Who is too heavy to turn round for the way home: he gives ground backwards, step by step (his clip 'back'), and keeps his eyes on the enemy.
export const backs = (card) => ['stegorin', 'tricerion', 'ankylord', 'regnath'].includes(card.slug);
export const swings = (card, rank) => HEAVY[card.slug] ?? (hovers(card) ? 9 : { small: 9, medium: 7, ace: 5 }[rank]);
// How a blow falls, and so how the beaten one goes down: down (pressed to the floor), up (thrown up), side (swept aside), hold (held, then let go), roll (turned over once in the jaws), pull (jerked towards the attacker). Everybody else pushes.
const FORCE = {
  down: 'finnarel malleor aurippos trileon amanitor catafalco crostaceus kurohane pinxel skyhook sarakappa meteorn clubossus burger strixaspis kondorath tesserax foliander salvard quartermane aurorin kernelith',
  up: 'hardknock torteron tricerion skaldvegg umbrisse cindermaw rimbolo',
  side: 'heliantheon glacendra stegorin shizuren voxalier driftara akridos rondivane velocyne cheeseburger galerin',
  roll: 'gantodile',
  pull: 'maestrigon',
  hold: 'nepelikar snaptrix bun gelbit quadrixel gobrilith serrath carcharion lamnette megalorn snaptome markadder regnath domelet slicerath obsequia vargrim amphorax matronyx selkarth',
};
const FORCES = Object.fromEntries(Object.entries(FORCE).flatMap(([k, l]) => l.split(' ').map((s) => [s, k])));
export const force = (card) => FORCES[card.slug] ?? 'push';
// Shooters whose own clip throws the body into the shot: the game does not lean them as well.
const LEANS = new Set(['tesserax', 'origamune', 'macarella', 'cupalier', 'overtime', 'endurion', 'cinderin']);
export const leans = (card) => LEANS.has(card.slug);
// Light of a clip that does the work of the body, or says the same thing twice: it stays away while its owner strikes.
export const mutes = (card) => ({ Racer: /^fx_arc\d?$/, Norse: /^fx_ring/, Undead: /^fx_ring2$/, Starship: /^fx_ring2$/, Tech: /^fx_(ring|wave|pulse)2$/ })[card.deck];
// How soon the blow falls after the tap, in seconds: the small ones strike quickly, the great ones take their time. A line that is drawn round somebody has to be followed with the eye.
export const beat = (card) => ({ tetranyx: 0.95, trefyrn: 1, pentavyrn: 1.1, nodurath: 1.25, nepelikar: 1.05, stegorin: 1.1, regnath: 1.15, tricerion: 1.05 })[card.slug] ?? (card.range === 'melee' ? [0.68, 0.76, 0.88, 1] : [0.82, 0.82, 0.9, 1])[Math.min(3, Math.max(0, Math.ceil(card.level / 2) - 1))];
// Who comes flying: first along his own column, after so many seconds he turns into his place.
export const rushes = (card) => ({ vigilette: 0.55 })[card.slug];
// How much longer the card lies there, in seconds: until the end of a long body has left it.
export const stays = (card) => ({ torulon: 0.45, catenyx: 0.5, trefyrn: 0.2, tetranyx: 0.85, pentavyrn: 0.1, nodurath: 1.35 })[card.slug] ?? 0;
// How long it takes to become visible. Whoever comes from somewhere, or in pieces, has to be seen at once; the others take shape on their place.
export const unveil = (card) => (/Dragon|Undead|Norse|Myth|Shadow/.test(card.deck) ? 0.6 : 0.28);
// Whose blow ends in a curve that brings his nose round again: he does not turn on the spot to go home. Between these two seconds of the clip his nose points home, and in that time the game carries him back.
export const circles = (card) => ({ velocyne: [1.37, 2.13] })[card.slug];
// The clockwork animals are wound up before they wake: one turn of the key is enough to see.
export const begins = (card) => ({ pendulux: 0.55, tickit: 0.55, clepsamir: 0.55, cuculore: 0.55 })[card.slug] ?? 0;
