// What single monsters can do, in the manner of 2009: a moment and a deed. One line each; monsters that are not listed simply fight.
// when: come (you summon it face-up) | flip (it is turned over) | win (it destroys a monster in battle) | hurt (its attack takes life)
//       | bench (it comes from the bench) | stack (it is stacked into a sandwich) | given (it is given up for a giant) | dock (it is docked onto a machine) | sprout (it grows back from its seed) | leave (the hero leaves this form) | hold (it is attacked and still stands) | back (it swims back to the hand) | fall (it falls in battle) | turn (your turn begins) | stand (as long as it lies open on the field)
//       | main (its owner starts it, once a turn, for a price: card (one from the hand) | life n | give (another monster of his; give 1: a servant) | rest (it does not attack) | rune n | seal n | seed n | part n | free: nothing, and also after an attack)
import { plain } from './points.js';
export const EFFECTS = Object.fromEntries(Object.entries({
  // Dragon
  scorvane: 'given feed 600', quarrix: 'given feed 400', rimelda: 'hurt drop', geodrun: 'win grow 300', frostvane: 'come tire', shenlao: 'main row 1 rest', cindermaw: 'main kill 2400 rest', ashkarion: 'gone land', glacendra: 'gone land', kaishenar: 'gone land',
  // Magician
  morelin: 'fall avenge', pyrelle: 'stand double', ozymar: 'come kill 1800', kaleida: 'main return 0 rune 2', vesper: 'main veil 0 life 800', bibliarch: 'turn draw 1', sigrune: 'hurt draw 1', astrowl: 'flip tire', candelorn: 'fall draw 1', arcanthe: 'come draw 2',
  quartowl: 'main draw 1 rune 1', vellumyr: 'main recall 0 rune 2', blottle: 'come weaken 300', markadder: 'hurt draw 1', snaptome: 'come drop', folianix: 'main kill 2400 rune 3',
  // Fish
  serrath: 'back drop', shagrune: 'flip tire', malleor: 'come surge 600', threscia: 'come return 2000', carcharion: 'win grow 300', rhincora: 'stand aura 200', megalorn: 'main kill 2400 card', tidewrath: 'come return',
  // Tech
  lodegar: 'dock grow 400', voltlynx: 'come burn 500', apix: 'come draw 1', arachnode: 'main row 1 rest', kaizuro: 'stand pierce', nullblade: 'hurt drop', ignis07: 'main grow 1500 give', tyrannode: 'stand dread 200', ronix: 'come tire', bulwarq: 'flip burn 800', falkrin: 'stand double', omnistar: 'come row 1',
  medusync: 'flip tire', coilopter: 'flip return', palmagon: 'dock yank', solenake: 'stand double', repulsar: 'main kill 2000 part 1', fluxara: 'come weaken 300', polarion: 'main return 0 part 1',
  // Sports
  kitsune: 'come draw 1', boundra: 'stand pierce', strikara: 'hurt burn 500', slapshot: 'stand hard', clobberack: 'come kill 1800', gridrhino: 'win grow 500', uppercroc: 'main twice 0 life 1000', volleira: 'stand double', halcyra: 'win draw 1', grappolin: 'flip tire', grandslam: 'win grow 500',
  jabberclaw: 'main twice 0 card', fairquill: 'bench grow 600', volanta: 'come past', helikar: 'bench draw 1', stadiodon: 'stand aura 200',
  // Myth
  amphorax: 'stand hard', gargolet: 'fall call 1800', heliandros: 'main tire 0 card', vipera: 'flip kill 2400', gorrath: 'stand hard', solhart: 'stand aura 200', anubrax: 'main kill 2500 life 1000', zephrax: 'stand double', hoplyon: 'stand aura 100', sphyrra: 'flip draw 1', petasyr: 'come draw 1', heliantheon: 'stand aura 300',
  tholodon: 'hold seal', strixaspis: 'hold seal', trileon: 'main raise 0 seal 1', asterax: 'stand hard', cerbaros: 'stand dread 200', stylodrax: 'main tire 0 rest',
  // Undead
  skullip: 'stand double', ossuard: 'fall raise', cairnhound: 'stand lord 300', threnold: 'come token 1', umbrisse: 'come drop', foliander: 'flip token 2', loamund: 'come token 2', obsequia: 'main kill 2000 give 1', necrolance: 'turn token 1', mothilde: 'fall raise', selvedine: 'main raise 0 give 1', catafalco: 'stand lord 300', threnumbra: 'turn token 1',
  // Puppet
  kernelith: 'stand strings', gantodile: 'stand snip 500', matronyx: 'fall avenge', umbrelace: 'come weaken 400', maestrigon: 'main weaken 600 rest',
  // Garden
  bambusar: 'come plant', rosabriar: 'hurt heal 500', sylvagrand: 'main heal 1000 seed 1', verdantis: 'come plant', nymphaedra: 'fall heal 600', snaptrix: 'flip kill 2200', amanitor: 'win weaken 300', cucurbaron: 'come plant', girasolde: 'sprout grow 500',
  // Dino
  stegorin: 'flip weaken 400', lyrhadon: 'stand aura 100', tricerion: 'stand aura 200', spinarok: 'main twice 0 card', regnath: 'win grow 500', karnarok: 'come weaken 600',
  // Shadow
  chochinra: 'flip drop', sarakappa: 'flip tire', shizuren: 'hurt drop', kasaguro: 'main hide 0 rest', origamune: 'main hide 0 rest', kurohane: 'main row 1 card', kohakura: 'main hide 0 rest', onibara: 'come kill 1800', shikigon: 'come drop',
  // Candy
  macarella: 'flip return', torteron: 'main tire 0 rest', confectra: 'come weaken 500', krullor: 'hurt heal 400', crostaceus: 'come glue 2', slicerath: 'main kill 2000 card',
  // Clockwork
  pendulux: 'turn wind', tintamar: 'flip return', campanorex: 'stand chime', chronomarch: 'come crank 2', metrantis: 'win grow 300',
  // Arcade
  joystrix: 'come draw 1', glitchara: 'main drop 0 life 800', blockard: 'fall call 1700', vectorion: 'main burn 800 rest', hiscorion: 'come kill 2400', parryx: 'win draw 1', galaxira: 'come row 1', cabinox: 'flip burn 800', tiltaron: 'stand double', ultimax: 'come burn 800',
  // Pixel
  voxalier: 'win life', pinxel: 'fall pass', rotorix: 'win life', tesserax: 'main drop 0 rest', draxelor: 'main gift 0 rest',
  // Topology
  strophane: 'stand face', sellaphyr: 'come return 2000', trefyrn: 'stand face', ampulvora: 'come return', nodurath: 'main grow 600 card',
  // Starship
  tridorne: 'main lock 0 rest', corvantis: 'main lock 0 rest', bombarque: 'come row 1', remendra: 'main burn 400 rest', hangarde: 'come call 1700', dawnkeel: 'stand aura 200',
  // Racer
  kartouche: 'stand gear', quartermane: 'win grow 300', endurion: 'stand gear', behemotor: 'stand aura 200', torquebull: 'stand slip',
  // Egypt
  selkarth: 'flip kill 1800', akridos: 'come drop', vespharia: 'fall burn 600', papyrath: 'come weaken 400', khepharon: 'stand embalm',
  // Norse
  hrafnor: 'hurt drop', attefax: 'main twice 0 life 800', vargrim: 'win grow 300', steinbjorn: 'come tire', himmelhorn: 'main grow 800 life 800', verdorm: 'come weaken 500', drakhavn: 'main kill 2400 life 1000',
  // Puppy
  barrowick: 'stand hard', fennock: 'come draw 1', delvern: 'flip return', kinaro: 'stand double', hallmar: 'fall heal 600', tocsin: 'stand aura 200', brunstock: 'come tire', aldermast: 'main grow 600 rest',
  // Trooper
  salvard: 'fall call 1900', vexillor: 'stand muster 500', meteorn: 'come kill 1800', bastigon: 'main weaken 400 rest',
  // Bird
  tytonelle: 'flip kill 2000', alcyrix: 'main soar 0 free', casquarion: 'win grow 300', pavorion: 'main soar 0 free', kondorath: 'main soar 1 free',
  // Kitchen: the ingredients, then the sandwiches
  sandwyrm: 'fall scrap', bunkertoise: 'fall scrap', porkullis: 'stack spice 300', tomatoad: 'stack draw 1', emmentail: 'stack spice 500', mantamelt: 'come draw 1', submoray: 'come kill 2000', clubossus: 'come row 5',
  // Hero: the forms
  lancerin: 'leave draw 1', galerin: 'come twice', murarin: 'come guard', alarin: 'come past', cinderin: 'come kill 2000', aurorin: 'come row 5 card',
  // Made way for better ones: only the tests still play them (tools/rest.txt), as with Arcade above
  razorfin: 'stand pierce', corallance: 'come draw 1', lanternmaw: 'flip kill 2400', harborclaw: 'stand hard', maridelle: 'stand aura 200', maelstra: 'come return', thalgrim: 'main return 0 give', nerivane: 'win draw 1', abyssel: 'flip return', pagurix: 'flip draw 1', cyanelle: 'stand double',
  mantissa: 'main kill 2000 life 1000', sprocket: 'hurt draw 1', gyrelle: 'flip return', pistonne: 'stand pierce', zeppelord: 'main row 1 rest', boilerheart: 'main grow 800 life 800', fusilex: 'come burn 400', carillette: 'stand double', prismyr: 'stand double', embrath: 'win burn 400', oriflam: 'come draw 1', wraithel: 'come drop', knellis: 'stand toll 400', gravemir: 'flip token 2', mortiva: 'come token 2', hollowmere: 'main kill 2000 give', mammorth: 'stand pierce', charonyx: 'main raise 0 life 500', cornuphon: 'stand aura 100', karnoth: 'hurt burn 300', tarrok: 'come raise', pterastorm: 'come row 1', skjalda: 'fall heal 700', hrimgard: 'come tire', bramblit: 'fall burn 500', pollenna: 'flip draw 1', scarabront: 'stand hard', thornwick: 'stand double',
  jellop: 'flip weaken 400', pretzelot: 'stand double', soufflara: 'main burn 800 card', sorbelle: 'come tire', nougarde: 'stand hard', licorath: 'win grow 300', bonbaron: 'come kill 1600',
  inkit: 'flip draw 1', tanukage: 'stand double', kagerune: 'main hide 0 rest', gekkora: 'main row 1 card', corvaine: 'stand dread 100', hayabane: 'stand pierce',
}).map(([slug, line]) => { const [when, deed, n, cost, pay] = line.split(' '); return [slug, { when, deed, n: +n || 0, ...(cost ? { cost, pay: +pay || 0 } : {}) }]; }));

const WHEN = { come: 'When you summon it', flip: 'When it is turned over', win: 'When it destroys a monster in battle', hurt: 'When its attack takes life', fall: 'When it falls in battle', gone: 'When it falls', turn: 'When your turn begins', back: 'When it swims back', bench: 'When it comes from the bench', stack: 'When it is stacked', given: 'When you give it up for a giant', sprout: 'When it grows back', dock: 'When it is docked', leave: 'When the hero leaves this form', hold: 'When it is attacked and still stands' };
const DEED = {
  draw: (n) => (n > 1 ? `draw ${n} cards` : 'draw a card'), burn: (n) => `your rival loses ${n} life`, heal: (n) => `you gain ${n} life`, row: (n) => (n > 1 ? 'destroy all cards behind your rival’s monsters' : 'destroy a card behind your rival’s monsters'),
  kill: (n) => `destroy your rival’s strongest face-up monster with ${n} ATK or less`, return: (n) => `your rival’s strongest face-up monster${n ? ` with ${n} ATK or less` : ''} goes back to the hand`, call: (n) => `a small monster with ${n} ATK or less comes from your deck`,
  raise: () => 'another small fallen monster comes back', tire: () => 'your rival’s strongest face-up monster cannot attack next turn', weaken: (n) => `all face-up rival monsters lose ${n} ATK`, drop: () => 'your rival loses a card from the hand',
  grow: (n) => `it gains ${n} ATK`, avenge: () => 'the monster that beat it falls as well',
  aura: (n) => `While it stands open: your other monsters have ${n} more ATK`, dread: (n) => `While it stands open: rival monsters have ${n} less ATK`, hard: () => 'When it loses a battle: it survives, once each turn', pierce: () => 'When it beats a defender: the difference is lost as life', lord: (n) => `While it stands open: your servants have ${n} more ATK`, toll: (n) => `When a servant of yours falls in battle: your rival loses ${n} life`, token: (n) => (n > 1 ? `${n} servants rise on your side` : 'a servant rises on your side'),
  double: () => 'When you give it up for a bigger monster: it counts as two', past: () => 'it may attack past the defenders this turn', guard: () => 'it turns to defence, also after an attack', yank: () => 'your rival’s strongest face-up defender is pulled into attack',
  recall: () => 'your last spell returns to your hand', surge: (n) => `if it is your second this turn, it gains ${n} ATK until the turn ends`,
  spice: (n) => `the sandwich gains ${n} ATK`, scrap: () => 'one of its ingredients returns to your hand', feed: (n) => `that one gains ${n} ATK`, wind: () => 'another monster of yours gains a notch', crank: (n) => `it gains ${n} notches`,
  glue: (n) => `your rival’s ${n > 1 ? `${n > 2 ? n : 'two'} strongest face-up monsters` : 'strongest face-up monster'} cannot attack next turn`, life: () => 'it gains one more life', gift: () => 'another monster of yours gains one more life', seal: () => 'it lights a seal', plant: () => 'a small plant from your deck lies behind as a seed',
  muster: (n) => `When one drops in from your reserves: it gains ${n} ATK`, snip: (n) => `When you turn a rival monster: it loses ${n} ATK`, strings: () => 'Once a turn: you may turn a second monster', chime: () => 'When it strikes with three notches: it may strike once more', pass: () => 'your strongest other monster gains one more life',
  land: () => 'the rider lands on his feet and defends',
  face: () => 'While it stands open: the monster that faces it cannot attack',
  lock: () => 'take aim at a face-up rival monster; if that one still stands open when your next turn begins, it is destroyed',
  soar: (n) => `it takes off and is out of reach until your next turn${n ? '; coming back it destroys a card behind your rival’s monsters' : ''}`,
  gear: () => 'While it stands open: it drives one gear higher', slip: () => 'When it attacks in third gear: it may slip past the defenders', embalm: () => 'While it stands open: your mummies have their full strength',
};
// The same deeds when their owner starts them and chooses what they hit; and what he gives for them.
const CHOSEN = {
  kill: (n) => `destroy a face-up rival monster with ${n} ATK or less`, return: () => 'a rival monster goes back to the hand', tire: () => 'a face-up rival monster cannot attack next turn', row: () => 'destroy a card behind your rival’s monsters, or your rival’s field spell',
  raise: () => 'a small fallen monster comes back', veil: () => 'another face-up monster turns face-down in defence', hide: () => 'it turns face-down in defence', twice: () => 'it may attack twice this turn',
};
DEED.twice = CHOSEN.twice;
const FORM = 'When the hero takes this form', DISH = 'When it is served'; // for those that wait beside the deck and are brought by a spell
const PRICE = { card: () => 'give a card from your hand', life: (n) => `pay ${n} life`, give: (n) => (n ? 'give up a servant' : 'give up another of your monsters'), rest: () => 'instead of attacking', seal: () => 'put out a seal', seed: () => 'give up a seed', part: () => 'throw off a docked part', free: () => 'also after an attack', rune: (n) => `spend ${n > 1 ? `${n} runes` : 'a rune'}` };
// role: of the monster, as in its file.
export const effectText = (slug, role) => plain(sentence(slug, role)), sentence = (slug, role) => { const f = EFFECTS[slug], pay = f?.cost && f.when !== 'main' ? (f.cost === 'card' ? 'Costs a card from your hand. ' : `Costs ${f.pay} life. `) : ''; return !f ? '' : f.when === 'stand' ? `${pay}${DEED[f.deed](f.n)}.` : f.when === 'main' ? `Once a turn, ${PRICE[f.cost](f.pay)}: ${(CHOSEN[f.deed] ?? DEED[f.deed])(f.n)}.` : `${pay}${(f.when === 'come' && { form: FORM, recipe: DISH }[role]) || WHEN[f.when]}: ${DEED[f.deed](f.n)}.`; };
// The same as signs (see viewer/signs.js), and the moment in front of them where there is room.
const MOMENT = { come: 'Summoned', flip: 'Turned over', win: 'Victory', hurt: 'Damage', fall: 'Fallen', gone: 'Fallen', turn: 'Each turn', back: 'Swims back', bench: 'From the bench', stack: 'Stacked', given: 'Given up', sprout: 'Grows back', dock: 'Docked', leave: 'Leaves', hold: 'Withstands' };
const WORD = {
  draw: '"Draw #"', burn: 'heart-#!', heal: 'heart+#', row: '"Clear one"!', kill: '"Destroy"!', return: '"Return"!', call: '"Reinforce"', raise: '"Revive"', tire: '"No attack"!', weaken: 'atk-#!', drop: '"Discard"!', grow: 'atk+#',
  avenge: '"Avenge"!', aura: '"Team" atk+#', dread: '"Theirs"! atk-#!', hard: '"Tough"', pierce: '"Pierce"', double: '"Counts as 2"', lord: 'atk+# | "Servants" atk+#', toll: '"Servants" heart-#! | "Per servant" heart-#!', token: '"+# servants"', veil: '"Face-down"', hide: '"Face-down"', twice: '"2 attacks"', past: '"Slip past"', guard: '"Defends"', yank: '"To attack"!',
  spice: 'atk+#', scrap: '"Saves one" | "Ingredient back"', feed: 'atk+# | "Your giant" atk+#', wind: '"Winds another"', crank: '"+# notches"', glue: '"Glue #"! | "Glues two"!', life: '"+1 life"', gift: '"Gives a life"', seal: '"+1 seal"', plant: '"+1 seed"',
  muster: 'atk+# | "Reserves" atk+#', snip: 'atk-#! | "Turned"! atk-#!', strings: '"Turn 2"! | "Turn two"!', chime: '"3: twice" | "3 notches: strikes twice"', pass: '"Gives a life"',
  land: '"Rider lands"', face: '"Bars one"! | "Bars who faces it"!', lock: '"Take aim"! | "Take aim, then destroy"!', soar: '"Take off"', recall: '"Recall" | "Last spell back"', surge: 'atk+# | "As second:" atk+#', gear: '"+1 gear"', slip: '"Slip past" | "3rd gear: slip past"', embalm: '"Strong mummies"',
}, PAID = { card: '"−1 card:"', life: 'heart-#:', give: '"Give one:"', rest: '"Rests:"', rune: 'rune-#:', seal: '"−1 seal:"', seed: '"−1 seed:"', part: '"−1 part:"', free: '' }; // the price stands where the moment does
export function effectSign(slug) { const f = EFFECTS[slug]; return f ? { moment: MOMENT[f.when] ?? '', line: f.deed === 'row' && f.n > 1 ? '"Clear row"!' : f.deed === 'token' && f.n === 1 ? '"+1 servant"' : WORD[f.deed], n: f.n, ...(f.cost ? { cost: f.cost === 'give' && f.pay ? '"−1 servant:"' : PAID[f.cost], pay: f.pay } : {}) } : null; }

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
  recall: (d, p) => { const s = d.side[p], i = s.grave.findLastIndex((c) => c.type === 'spell'); if (i < 0) return []; s.pulled = true; const [card] = s.grave.splice(i, 1); s.hand.push(card); return [{ e: 'draw', p, card, from: 'grave' }]; }, // once a turn, however many can do it
  spice: (d, p, n, m, z) => DO.grow(d, p, n, m, z),
  feed: (d, p, n, m, z) => DO.grow(d, p, n, m, z), // m: the giant it was given up for
  scrap: (d, p, n, m) => { const s = d.side[p], i = s.grave.findLastIndex((c) => c.type === 'monster' && d.info(m).needs?.includes(c.slug)); if (i < 0) return []; const [card] = s.grave.splice(i, 1); s.hand.push(card); return [{ e: 'draw', p, card, from: 'grave' }]; },
  wind: (d, p, n, m) => { const f = d.side[p].field, l = [0, 1, 2, 3, 4].filter((z) => f[z] && f[z] !== m && (f[z].notch ?? 0) < 3).sort((a, b) => (f[b].notch ?? 0) - (f[a].notch ?? 0) || d.atk(p, f[b]) - d.atk(p, f[a])); if (!l.length || !d.is(p, 'Clockwork')) return []; const x = f[l[0]]; x.notch = (x.notch ?? 0) + 1; return [{ e: 'wind', p, z: l[0], n: x.notch }]; },
  crank: (d, p, n, m, z) => { if (!d.is(p, 'Clockwork')) return []; m.notch = Math.min(3, (m.notch ?? 0) + n); return [{ e: 'wind', p, z, n: m.notch }]; },
  glue: (d, p, n) => d.ranks(1 - p).slice(0, n).map((t) => { d.side[1 - p].field[t].stuck = p === d.player ? 1 : 2; return { e: 'tire', p: 1 - p, z: t }; }),
  life: (d, p, n, m, z) => { if (!d.is(p, 'Arcade')) return []; m.lives = (m.lives ?? 1) + 1; return [{ e: 'lives', p, z, n: m.lives }]; },
  pass: (d, p, n, m) => { const z = d.ranks(p).find((q) => d.side[p].field[q] !== m); return z === undefined ? [] : DO.life(d, p, n, d.side[p].field[z], z); },
  gift: (d, p, n, m, z, x, at) => DO.life(d, p, n, d.side[p].field[at - 5], at - 5),
  plant: (d, p) => { const s = d.side[p], i = s.deck.findIndex((c) => c.type === 'monster' && !d.tier(c)); if (i < 0 || s.deck.length < 2 || !d.is(p, 'Garden') || !s.back.includes(null)) return []; const [c] = s.deck.splice(i, 1); return d.sow(p, c); },
  seal: (d, p) => { const s = d.side[p]; if (!d.seals(p)) return []; const out = [{ e: 'count', p, now: ++s.count }]; return s.count >= d.goal ? [...out, ...d.end(p, 'seals')] : out; },
  soar: (d, p, n, m, z) => { const s = d.side[p]; s.field[z] = null; s.sky = [...(s.sky ?? []), { m, z }]; return [{ e: 'soar', p, z, slug: m.slug, id: m.id }]; }, // it comes back in begin()
  lock: (d, p, n, m, z, x, at) => { const s = d.side[p]; s.aims = [...(s.aims ?? []), { id: d.side[1 - p].field[at].id, by: m.id }]; return [{ e: 'aim', p, z, t: at, id: d.side[1 - p].field[at].id }]; }, // the shot falls in upkeep()
  surge: (d, p, n, m, z) => { if (!d.side[p].pulled) return []; m.dash = (m.dash ?? 0) + n; return [{ e: 'boost', p, z, by: n }]; },
  guard: (d, p, n, m, z) => { if (m.pos === 'def') return []; m.pos = 'def'; m.turned = true; return [{ e: 'position', p, z, pos: 'def', slug: m.slug, forced: true }]; },
};
