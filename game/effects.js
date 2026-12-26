// What single monsters can do, in the manner of 2009: a moment and a deed. One line each; monsters that are not listed simply fight.
// when: come (you summon it face-up) | flip (it is turned over) | win (it destroys a monster in battle) | hurt (its attack takes life)
//       | bench (it comes from the bench) | given (it is given up for a giant) | dock (it is docked onto a machine) | sprout (it grows back from its seed) | leave (the hero leaves this form) | hold (it is attacked and still stands) | light (the bird lands) | fall (it falls in battle) | turn (your turn begins) | stand (as long as it lies open on the field)
//       | main (its owner starts it, once a turn, for a price: card (one from the hand) | life n | give (another monster of his; give 1 or 2: a servant) | rest (it does not attack) | seed n | part n | tier | free)
import { plain } from './points.js';
export const EFFECTS = Object.fromEntries(Object.entries({
  // Dragon
  scorvane: 'given feed 600', quarrix: 'given feed 400', rimelda: 'hurt drop', geodrun: 'win grow 300', frostvane: 'come tire', shenlao: 'main row 1 rest', cindermaw: 'main kill 2400 rest', ashkarion: 'gone land', glacendra: 'gone land', kaishenar: 'gone land',
  // Magician
  morelin: 'fall avenge', pyrelle: 'stand double', ozymar: 'come kill 1800', vesper: 'main veil 0 life 800', bibliarch: 'turn draw 1', sigrune: 'hurt draw 1', astrowl: 'flip tire', candelorn: 'fall draw 1', arcanthe: 'come draw 2',
  quartowl: 'main draw 1 give 2', markadder: 'hurt draw 1', snaptome: 'come drop', folianix: 'main kill 2400 give 2',
  // Fish
  megalorn: 'main spit 0 free', shagrune: 'flip tire', threscia: 'come return 2000', tidewrath: 'come return',
  // Tech
  lodegar: 'dock grow 400', voltlynx: 'come burn 500', apix: 'come draw 1', arachnode: 'main row 1 rest', kaizuro: 'stand pierce', nullblade: 'hurt drop', ignis07: 'main grow 1500 give', tyrannode: 'stand dread 200', ronix: 'come tire', bulwarq: 'flip burn 800', falkrin: 'stand double', omnistar: 'come row 1',
  medusync: 'flip tire', coilopter: 'flip return', palmagon: 'dock yank', solenake: 'dock draw 1', repulsar: 'main kill 2000 part 1', fluxara: 'come weaken 300', polarion: 'main return 0 part 1',
  // Sports
  kitsune: 'come draw 1', boundra: 'stand pierce', strikara: 'hurt burn 500', slapshot: 'stand hard', clobberack: 'come kill 1800', gridrhino: 'win grow 500', uppercroc: 'main twice 0 life 1000', volleira: 'stand double', halcyra: 'win draw 1', grappolin: 'flip tire', grandslam: 'win grow 500',
  holdfast: 'bench grow 600', quickstep: 'come past', hardknock: 'win grow 300', farthrow: 'bench draw 1', overtime: 'stand aura 200',
  jabberclaw: 'main twice 0 card', fairquill: 'bench grow 600', volanta: 'come past', helikar: 'bench draw 1', stadiodon: 'stand aura 200',
  // Myth
  amphorax: 'stand hard', gargolet: 'fall call 1800', heliandros: 'main tire 0 card', vipera: 'flip kill 2400', gorrath: 'stand hard', solhart: 'stand aura 200', anubrax: 'main kill 2500 life 1000', zephrax: 'stand double', hoplyon: 'stand aura 100', sphyrra: 'flip draw 1', petasyr: 'come draw 1', heliantheon: 'stand aura 300',
  strixaspis: 'hold draw 1', trileon: 'come raise', asterax: 'stand hard', cerbaros: 'stand dread 200', stylodrax: 'main tire 0 rest',
  // Undead
  skullip: 'stand double', ossuard: 'fall raise', cairnhound: 'stand lord 300', threnold: 'come token 1', umbrisse: 'come drop', foliander: 'flip token 2', loamund: 'come token 2', obsequia: 'main kill 2000 give 1', necrolance: 'turn token 1', mothilde: 'fall raise', selvedine: 'main raise 0 give 1', catafalco: 'stand lord 300', threnumbra: 'turn token 1',
  // Puppet
  kernelith: 'stand strings', gantodile: 'stand snip 500', matronyx: 'fall avenge', umbrelace: 'come weaken 400', maestrigon: 'main weaken 600 rest',
  // Garden
  bambusar: 'come plant', rosabriar: 'hurt heal 500', sylvagrand: 'main heal 1000 seed 1', verdantis: 'come plant', nymphaedra: 'fall heal 600', snaptrix: 'flip kill 2200', amanitor: 'win weaken 300', cucurbaron: 'come plant', girasolde: 'sprout grow 500',
  // Dino
  stegorin: 'flip weaken 400', lyrhadon: 'stand aura 100', tricerion: 'stand aura 200', spinarok: 'main twice 0 card', regnath: 'win grow 500', karnarok: 'come weaken 600',
  // Shadow
  chochinra: 'flip drop', sarakappa: 'flip tire', shizuren: 'flip draw 1', kasaguro: 'main hide 0 rest', origamune: 'main hide 0 rest', kurohane: 'flip row 1', kohakura: 'main hide 0 rest', onibara: 'come kill 1800', shikigon: 'come drop',
  // Candy
  macarella: 'flip return', torteron: 'main tire 0 rest', confectra: 'come weaken 500', krullor: 'hurt heal 400', crostaceus: 'come glue 2', slicerath: 'main kill 2000 tier',
  // Clockwork
  tickit: 'come tick 1', pendulux: 'turn tick 1', tintamar: 'flip return', campanorex: 'stand peal 500', metrantis: 'win grow 300',
  // Arcade
  joystrix: 'come draw 1', glitchara: 'main drop 0 life 800', blockard: 'fall call 1700', vectorion: 'main burn 800 rest', hiscorion: 'come kill 2400', parryx: 'win draw 1', galaxira: 'come row 1', cabinox: 'flip burn 800', tiltaron: 'stand double', ultimax: 'come burn 800',
  // Pixel
  voxalier: 'win draw 1', pinxel: 'fall pass', rotorix: 'hurt up', tesserax: 'main drop 0 rest', draxelor: 'main gift 0 rest',
  // Topology
  strophane: 'stand face', sellaphyr: 'come return 2000', trefyrn: 'stand face', ampulvora: 'come return', nodurath: 'main grow 600 card',
  // Starship
  tridorne: 'main lock 0 rest', corvantis: 'win draw 1', bombarque: 'come row 1', remendra: 'main burn 400 rest', hangarde: 'come call 1700', dawnkeel: 'stand aura 200',
  // Racer
  kartouche: 'stand gear', quartermane: 'win grow 300', endurion: 'stand hard', behemotor: 'stand aura 200', torquebull: 'stand pierce',
  // Egypt
  selkarth: 'flip kill 1800', akridos: 'come drop', vespharia: 'fall burn 600', papyrath: 'come weaken 400', khepharon: 'come wrap',
  // Norse
  hrafnor: 'hurt drop', attefax: 'main twice 0 life 800', vargrim: 'win grow 300', steinbjorn: 'come tire', himmelhorn: 'main grow 800 life 800', verdorm: 'come weaken 500', drakhavn: 'main kill 2400 life 1000',
  // Puppy
  barrowick: 'stand hard', fennock: 'come draw 1', delvern: 'flip return', kinaro: 'stand double', hallmar: 'fall heal 600', tocsin: 'stand aura 200', brunstock: 'come tire', aldermast: 'main grow 600 rest',
  // Trooper
  salvard: 'fall call 1900', vexillor: 'stand muster 500', meteorn: 'come kill 1800', bastigon: 'main weaken 400 rest',
  // Bird
  tytonelle: 'flip kill 2000', alcyrix: 'hurt draw 1', casquarion: 'win grow 300', pavorion: 'light tire', kondorath: 'light row 1',
  // Kitchen: only the dishes
  clubossus: 'come row 5', grilled_cheese: 'hurt draw 1', fish_sandwich: 'win grow 300', garden_club: 'hold heal 1000', cheeseburger: 'win draw 1',
  // Hero: the forms
  lancerin: 'leave draw 1', galerin: 'come twice', murarin: 'come guard', alarin: 'come past', cinderin: 'come kill 2000', aurorin: 'come row 5 card',
  // Made way for better ones: only the tests still play them (tools/rest.txt), as with Arcade above
  razorfin: 'stand pierce', corallance: 'come draw 1', lanternmaw: 'flip kill 2400', harborclaw: 'stand hard', maridelle: 'stand aura 200', maelstra: 'come return', thalgrim: 'main return 0 give', nerivane: 'win draw 1', abyssel: 'flip return', pagurix: 'flip draw 1', cyanelle: 'stand double',
  mantissa: 'main kill 2000 life 1000', sprocket: 'hurt draw 1', gyrelle: 'flip return', pistonne: 'stand pierce', zeppelord: 'main row 1 rest', boilerheart: 'main grow 800 life 800', fusilex: 'come burn 400', carillette: 'stand double', prismyr: 'stand double', embrath: 'win burn 400', oriflam: 'come draw 1', wraithel: 'come drop', knellis: 'stand toll 400', gravemir: 'flip token 2', mortiva: 'come token 2', hollowmere: 'main kill 2000 give', mammorth: 'stand pierce', charonyx: 'main raise 0 life 500', cornuphon: 'stand aura 100', karnoth: 'hurt burn 300', tarrok: 'come raise', pterastorm: 'come row 1', skjalda: 'fall heal 700', hrimgard: 'come tire', bramblit: 'fall burn 500', pollenna: 'flip draw 1', scarabront: 'stand hard', thornwick: 'stand double',
  jellop: 'flip weaken 400', pretzelot: 'stand double', soufflara: 'main burn 800 card', sorbelle: 'come tire', nougarde: 'stand hard', licorath: 'win grow 300', bonbaron: 'come kill 1600',
  inkit: 'flip draw 1', tanukage: 'stand double', kagerune: 'main hide 0 rest', gekkora: 'main row 1 card', corvaine: 'stand dread 100', hayabane: 'stand pierce',
}).map(([slug, line]) => { const [when, deed, n, cost, pay] = line.split(' '); return [slug, { when, deed, n: +n || 0, ...(cost ? { cost, pay: +pay || 0 } : {}) }]; }));

const WHEN = { come: 'When you summon it', flip: 'When it is turned over', win: 'When it destroys a monster in battle', hurt: 'When its attack takes life', fall: 'When it falls in battle', gone: 'When it falls', turn: 'When your turn begins', light: 'When it lands', bench: 'When it comes from the bench', given: 'When you give it up for a giant', sprout: 'When it grows back', dock: 'When it is docked', leave: 'When the hero leaves this form', hold: 'When it is attacked and still stands' };
const DEED = {
  draw: (n) => (n > 1 ? `draw ${n} cards` : 'draw a card'), burn: (n) => `your rival loses ${n} life`, heal: (n) => `you gain ${n} life`, row: (n) => (n > 1 ? 'destroy all cards behind your rival’s monsters' : 'destroy a card behind your rival’s monsters'),
  kill: (n) => `destroy your rival’s strongest face-up monster with ${n} ATK or less`, return: (n) => `your rival’s strongest face-up monster${n ? ` with ${n} ATK or less` : ''} goes back to the hand`, call: (n) => `a small monster with ${n} ATK or less comes from your deck`,
  raise: () => 'another small fallen monster comes back', tire: () => 'your rival’s strongest face-up monster cannot attack next turn', weaken: (n) => `all face-up rival monsters lose ${n} ATK`, drop: () => 'your rival loses a card from the hand',
  grow: (n) => `it gains ${n} ATK`, avenge: () => 'the monster that beat it falls as well',
  aura: (n) => `While it stands open: your other monsters have ${n} more ATK`, peal: (n) => `When the bell strikes: it gains ${n} ATK`, dread: (n) => `While it stands open: rival monsters have ${n} less ATK`, hard: () => 'When it loses a battle: it survives, once each turn', pierce: () => 'When it beats a defender: the difference is lost as life', lord: (n) => `While it stands open: your pupils have ${n} more ATK`, toll: (n) => `When a pupil of yours falls in battle: your rival loses ${n} life`, token: (n) => (n > 1 ? `${n} pupils rise at your side` : 'a pupil rises at your side'),
  double: () => 'When you give it up for a bigger monster: it counts as two', past: () => 'it may attack past the defenders this turn', guard: () => 'it turns to defence, also after an attack', yank: () => 'your rival’s strongest face-up defender is pulled into attack',
  surge: (n) => `if it is your second this turn, it gains ${n} ATK until the turn ends`,
  feed: (n) => `that one gains ${n} ATK`, tick: (n) => (n > 1 ? `the hand moves ${n} more hours on` : 'the hand moves one more hour on'), wrap: () => 'your rival’s strongest fallen monster becomes a mummy as well',
  glue: (n) => `your rival’s ${n > 1 ? `${n > 2 ? n : 'two'} strongest face-up monsters` : 'strongest face-up monster'} cannot attack next turn`, up: () => 'it goes up a level', gift: () => 'another monster of yours goes up a level', plant: () => 'a small plant from your deck lies behind as a seed',
  muster: (n) => `When one lands: it gains ${n} ATK`, snip: (n) => `When you pull a string: the one on it loses ${n} ATK`, strings: () => 'Once a turn: you may pull a second string', pass: () => 'your strongest other monster goes up a level',
  land: () => 'the rider lands on his feet and defends',
  face: () => 'While it stands open: the monster that faces it cannot attack',
  lock: () => 'take aim at a face-up rival monster; if that one still stands open when your next turn begins, it is destroyed',
  gear: () => 'While it stands open: it drives one gear higher',
};
// The same deeds when their owner starts them and chooses what they hit; and what he gives for them.
const CHOSEN = {
  kill: (n) => `destroy a face-up rival monster with ${n} ATK or less`, return: () => 'a rival monster goes back to the hand', tire: () => 'a face-up rival monster cannot attack next turn', row: () => 'destroy a card behind your rival’s monsters, or your rival’s field spell',
  raise: () => 'a small fallen monster comes back', spit: () => 'a swallowed shark swims out in attack at its side', veil: () => 'another face-up monster turns face-down in defence', hide: () => 'it turns face-down in defence', twice: () => 'it may attack twice this turn',
};
DEED.twice = CHOSEN.twice;
const FORM = 'When the hero takes this form', DISH = 'When it is served'; // for those that wait beside the deck and are brought by a spell
const PRICE = { card: () => 'give a card from your hand', life: (n) => `pay ${n} life`, give: (n) => ['give up another of your monsters', 'give up a pupil', 'give up an ink creature'][n], rest: () => 'instead of attacking', tier: () => 'give the top tier', seed: () => 'give up a seed', part: () => 'throw off a docked part' };
// role: of the monster, as in its file.
export const effectText = (slug, role) => plain(sentence(slug, role)), sentence = (slug, role) => { const f = EFFECTS[slug], pay = f?.cost && f.when !== 'main' ? (f.cost === 'card' ? 'Costs a card from your hand. ' : `Costs ${f.pay} life. `) : ''; return !f ? '' : f.when === 'stand' ? `${pay}${DEED[f.deed](f.n)}.` : f.when === 'main' ? `Once a turn${f.cost === 'free' ? '' : `, ${PRICE[f.cost](f.pay)}`}: ${(CHOSEN[f.deed] ?? DEED[f.deed])(f.n)}.` : `${pay}${(f.when === 'come' && { form: FORM, recipe: DISH }[role]) || WHEN[f.when]}: ${DEED[f.deed](f.n)}.`; };

// The deeds. d: the duel, p: whose monster, m: the monster, z: its zone, x: the zone of the monster it fought, at: what its owner chose
// (see Duel.marks); without it the strongest face-up monster is hit. Nothing done: an empty list.
const best = (d, p, at, n) => at ?? d.top(1 - p, n);
export const DO = {
  draw: (d, p, n) => d.side[p].deck.splice(0, Math.min(n, d.side[p].deck.length - 1)).map((card) => { d.side[p].hand.push(card); return { e: 'draw', p, card }; }),
  burn: (d, p, n) => d.hurt(1 - p, n),
  heal: (d, p, n) => d.gain(p, n),
  row: (d, p, n, m, z, x, at) => { const l = at === undefined ? d.behind(1 - p).slice(0, n) : [at]; return l.length ? d.blow(1 - p, l) : []; },
  kill: (d, p, n, m, z, x, at) => { const t = best(d, p, at, n); return t < 0 ? [] : [d.destroy(1 - p, t, 'effect')]; },
  return: (d, p, n, m, z, x, at) => { const t = best(d, p, at, n || undefined); return t < 0 ? [] : [d.bounce(1 - p, t)]; },
  call: (d, p, n) => d.bid(p, 'deck', n),
  raise: (d, p, n, m) => d.bid(p, 'grave', undefined, m?.id),
  tire: (d, p, n, m, z, x, at) => { const t = best(d, p, at); if (t < 0) return []; d.side[1 - p].field[t].stuck = p === d.player ? 1 : 2; return [{ e: 'tire', p: 1 - p, z: t }]; },
  weaken: (d, p, n) => { const f = d.side[1 - p].field.filter((m) => m && !m.hidden); for (const m of f) m.plus = (m.plus ?? 0) - n; return f.length ? [{ e: 'boost', p: 1 - p, by: -n }] : []; },
  drop: (d, p) => { const h = d.side[1 - p].hand; if (!h.length) return []; const [card] = h.splice(Math.floor(d.rnd() * h.length), 1); d.side[1 - p].grave.push(card); return [{ e: 'drop', p: 1 - p, card }]; },
  land: (d, p, n, m, z) => { const g = d.side[p].grave, i = g.findLastIndex((c) => c.slug === d.info(m).needs?.[0]); return i < 0 || d.side[p].field[z] ? [] : [d.rise(p, g.splice(i, 1)[0], 'def', 'land', z)]; }, // who rode the dragon
  grow: (d, p, n, m, z) => { m.plus = (m.plus ?? 0) + n; return [{ e: 'boost', p, z, by: n }]; },
  avenge: (d, p, n, m, z, x) => (x !== undefined && d.side[1 - p].field[x] ? [d.destroy(1 - p, x, 'effect')] : []),
  veil: (d, p, n, m, z, x, at) => [at > 4 ? d.veil(p, at - 5) : d.veil(1 - p, at)],
  hide: (d, p, n, m, z) => [d.veil(p, z)],
  token: (d, p, n) => Array.from({ length: n }).flatMap(() => d.servant(p)),
  twice: (d, p, n, m) => { m.twice = true; return []; },
  yank: (d, p) => { const f = d.side[1 - p].field, z = [0, 1, 2, 3, 4].filter((q) => f[q] && !f[q].hidden && f[q].pos === 'def').sort((a, b) => d.def(1 - p, f[b]) - d.def(1 - p, f[a]))[0]; if (z === undefined) return []; f[z].pos = 'atk'; return [{ e: 'position', p: 1 - p, z, pos: 'atk', forced: true, slug: f[z].slug }]; },
  past: (d, p, n, m) => { m.past = true; return []; },
  feed: (d, p, n, m, z) => DO.grow(d, p, n, m, z), // m: the giant it was given up for
  glue: (d, p, n) => d.ranks(1 - p).slice(0, n).map((t) => { d.side[1 - p].field[t].stuck = p === d.player ? 1 : 2; return { e: 'tire', p: 1 - p, z: t }; }),
  plant: (d, p) => { const s = d.side[p], i = s.deck.findIndex((c) => c.type === 'monster' && !d.tier(c)); if (i < 0 || s.deck.length < 2 || !d.is(p, 'Garden') || !s.back.includes(null)) return []; const [c] = s.deck.splice(i, 1); return d.sow(p, c); },
  tick: (d, p, n) => d.tick(p, n),
  up: (d, p, n, m, z) => (d.is(p, 'Arcade') ? d.climb(p, z, 1) : []),
  pass: (d, p, n, m) => { const z = d.ranks(p).find((q) => d.side[p].field[q] !== m); return z === undefined ? [] : DO.up(d, p, n, m, z); },
  gift: (d, p, n, m, z, x, at) => DO.up(d, p, n, m, at - 5),
  wrap: (d, p) => { const l = d.side[1 - p].grave.filter((c) => c.type === 'monster').sort((a, b) => d.info(b).atk - d.info(a).atk); return l.length ? d.wrap(1 - p, l[0].slug) : []; },
  spit: (d, p, n, m) => { const c = m.parts.reduce((a, b) => (d.info(b).atk > d.info(a).atk ? b : a)); m.parts = m.parts.filter((x) => x !== c); const e = d.rise(p, { type: 'monster', ...c }, 'atk', 'belly'); d.side[p].field[e.z].late = d.turn; return [e]; }, // it hunts from the next turn on
  soar: (d, p, n, m, z) => { const s = d.side[p]; s.field[z] = null; s.sky = [...(s.sky ?? []), { m, z }]; return [{ e: 'soar', p, z, slug: m.slug, id: m.id }]; }, // it comes back in begin()
  lock: (d, p, n, m, z, x, at) => { const s = d.side[p]; s.aims = [...(s.aims ?? []), { id: d.side[1 - p].field[at].id, by: m.id }]; return [{ e: 'aim', p, z, t: at, id: d.side[1 - p].field[at].id }]; }, // the shot falls in upkeep()
  surge: (d, p, n, m, z) => { if (!d.side[p].pulled) return []; m.dash = (m.dash ?? 0) + n; return [{ e: 'boost', p, z, by: n }]; },
  guard: (d, p, n, m, z) => { if (m.pos === 'def') return []; m.pos = 'def'; m.turned = true; return [{ e: 'position', p, z, pos: 'def', slug: m.slug, forced: true }]; },
};
