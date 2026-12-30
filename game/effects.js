// What single monsters can do, in the manner of 2009: a moment and a deed. One line each; monsters that are not listed simply fight.
// when: come (you summon it face-up) | flip (it is turned over) | win (it destroys a monster in battle) | hurt (its attack takes life)
//       | given (it is given up for a giant) | leave (the hero leaves this form) | hold (it is attacked and still stands) | fall (it falls in battle) | turn (your turn begins) | stand (as long as it lies open on the field)
//       | main (its owner starts it, once a turn, for a price: card (one from the hand) | life n | give (another monster of his; give 1 or 2: a servant) | rest (it does not attack) | part n | free)
import { plain } from './points.js';
import { skills, conditions } from './skills.js';
export const EFFECTS = Object.fromEntries(Object.entries({
  // Dragon
  scorvane: 'given feed 600', quarrix: 'given feed 400', dravenna: 'come token 1', rimelda: 'hurt drop', geodrun: 'win grow 300', frostvane: 'come tire', shenlao: 'main row 1 rest', cindermaw: 'main kill 2400 rest', ashkarion: 'gone land', glacendra: 'gone land', kaishenar: 'gone land',
  // Magician
  morelin: 'fall avenge', pyrelle: 'stand double', ozymar: 'come kill 1800', vesper: 'main veil 0 life 800', bibliarch: 'turn draw 1', sigrune: 'hurt draw 1', astrowl: 'flip tire', candelorn: 'fall draw 1',
  folianix: 'main draw 1 give 2',
  // Fish
  megalorn: 'main spit 0 free', shagrune: 'flip tire', threscia: 'come return 2000', tidewrath: 'come return',
  // Tech
  voltlynx: 'come burn 500', apix: 'come draw 1', arachnode: 'main row 1 rest', kaizuro: 'stand pierce', nullblade: 'hurt drop', ignis07: 'main grow 1500 give', tyrannode: 'stand dread 200', ronix: 'come tire', bulwarq: 'flip burn 800', falkrin: 'stand double', omnistar: 'come row 1',
  repulsar: 'main kill 2000 part 1', polarion: 'main return 0 part 1',
  // Sports
  kitsune: 'come draw 1', boundra: 'stand pierce', strikara: 'hurt burn 500', slapshot: 'stand hard', clobberack: 'come kill 1800', gridrhino: 'win grow 500', uppercroc: 'main twice 0 life 1000', volleira: 'stand double', halcyra: 'win draw 1', grappolin: 'flip tire', grandslam: 'win grow 500',
  overtime: 'come call 9900',
  jabberclaw: 'main twice 0 card', volanta: 'come past', stadiodon: 'stand aura 200',
  // Myth
  gargolet: 'fall call 1800', heliandros: 'main tire 0 card', vipera: 'flip kill 2400', gorrath: 'stand hard', solhart: 'stand aura 200', anubrax: 'main kill 2500 life 1000', zephrax: 'stand double', hoplyon: 'stand aura 100', sphyrra: 'flip draw 1', petasyr: 'come draw 1', heliantheon: 'stand columns',
  asterax: 'stand hard', cerbaros: 'stand dread 200',
  // Undead
  foliander: 'come pupil', umbrisse: 'come pupil', catafalco: 'come pupil', obsequia: 'main kill 2000 part 1',
  skullip: 'stand double', ossuard: 'fall raise', cairnhound: 'stand lord 300', threnold: 'come token 1', loamund: 'come token 2', necrolance: 'turn token 1', mothilde: 'fall raise', selvedine: 'main raise 0 give 1', threnumbra: 'turn token 1',
  // Puppet
  maestrigon: 'main feud 0 part 1',
  // Garden
  rosabriar: 'hurt heal 500', sylvagrand: 'turn grow 300', nymphaedra: 'fall heal 600',
  // Dino
  lyrhadon: 'stand aura 100', spinarok: 'main twice 0 card', regnath: 'win grow 500', karnarok: 'come weaken 600',
  // Shadow
  chochinra: 'flip drop', sarakappa: 'flip tire', shizuren: 'flip draw 1', kohakura: 'main hide 0 rest',
  // Candy
  torteron: 'stand tiers 300', confectra: 'come weaken 500',
  // Clockwork
  campanorex: 'come bell',
  // Arcade
  joystrix: 'come draw 1', glitchara: 'main drop 0 life 800', blockard: 'fall call 1700', vectorion: 'main burn 800 rest', hiscorion: 'come kill 2400', parryx: 'win draw 1', galaxira: 'come row 1', cabinox: 'flip burn 800', tiltaron: 'stand double', ultimax: 'come burn 800',
  // Pixel
  draxelor: 'main twice 0 part 1',
  // Topology
  strophane: 'stand face', sellaphyr: 'come return 2000', trefyrn: 'stand face', ampulvora: 'come return', nodurath: 'main grow 600 card',
  // Starship
  dawnkeel: 'main mark 300 free',
  // Racer
  torquebull: 'stand pierce',
  // Egypt
  vespharia: 'fall burn 600', khepharon: 'stand wrap',
  // Norse
  attefax: 'main twice 0 life 800', steinbjorn: 'come tire', himmelhorn: 'main grow 800 life 800', drakhavn: 'main kill 2400 life 1000',
  // Puppy
  barrowick: 'stand hard', fennock: 'come draw 1', delvern: 'flip return', kinaro: 'stand double', hallmar: 'fall heal 600', tocsin: 'stand aura 200', brunstock: 'come tire', aldermast: 'main grow 600 rest',
  // Trooper
  bastigon: 'main kill 9900 part 1',
  // Bird
  casquarion: 'win grow 300', kondorath: 'main lift 0 part 1',
  // Kitchen: only the dishes
  clubossus: 'come row 5', grilled_cheese: 'hurt draw 1', fish_sandwich: 'win grow 300', garden_club: 'hold heal 1000', cheeseburger: 'win draw 1',
  // Hero: the forms
  lancerin: 'leave draw 1', galerin: 'come twice', murarin: 'come guard', alarin: 'come past', cinderin: 'come kill 2000', aurorin: 'come row 5 card',
  // Made way for better ones: only the tests still play them (tools/rest.txt), as with Arcade above
  tridorne: 'main lock 0 rest', remendra: 'main burn 400 rest',
  razorfin: 'stand pierce', corallance: 'come draw 1', lanternmaw: 'flip kill 2400', harborclaw: 'stand hard', maridelle: 'stand aura 200', maelstra: 'come return', thalgrim: 'main return 0 give', nerivane: 'win draw 1', abyssel: 'flip return', pagurix: 'flip draw 1', cyanelle: 'stand double',
  metrantis: 'win grow 300', mantissa: 'main kill 2000 life 1000', sprocket: 'hurt draw 1', gyrelle: 'flip return', pistonne: 'stand pierce', zeppelord: 'main row 1 rest', boilerheart: 'main grow 800 life 800', fusilex: 'come burn 400', carillette: 'stand double', prismyr: 'stand double', embrath: 'win burn 400', oriflam: 'come draw 1', wraithel: 'come drop', knellis: 'stand toll 400', gravemir: 'flip token 2', mortiva: 'come token 2', hollowmere: 'main kill 2000 give', mammorth: 'stand pierce', charonyx: 'main raise 0 life 500', cornuphon: 'stand aura 100', karnoth: 'hurt burn 300', tarrok: 'come raise', pterastorm: 'come row 1', skjalda: 'fall heal 700', hrimgard: 'come tire', bramblit: 'fall burn 500', pollenna: 'flip draw 1', scarabront: 'stand hard', thornwick: 'stand double',
  jellop: 'flip weaken 400', pretzelot: 'stand double', soufflara: 'main burn 800 card', sorbelle: 'come tire', nougarde: 'stand hard', licorath: 'win grow 300', bonbaron: 'come kill 1600',
  kasaguro: 'main hide 0 rest', onibara: 'come kill 1800', shikigon: 'come drop', inkit: 'flip draw 1', tanukage: 'stand double', kagerune: 'main hide 0 rest', gekkora: 'main row 1 card', corvaine: 'stand dread 100', hayabane: 'stand pierce',
}).map(([slug, line]) => { const [when, deed, n, cost, pay] = line.split(' '); return [slug, { when, deed, n: +n || 0, ...(cost ? { cost, pay: +pay || 0 } : {}) }]; }));

for (const [slug,[skill,line,condition]] of Object.entries(skills)) {
  if (EFFECTS[slug] || (condition && !conditions[condition])) throw Error('Check skill for '+slug);
  const [when,deed,n,cost,pay]=line.split(' ');
  EFFECTS[slug]={skill,when,deed,n:Number(n)||0,...(cost?{cost,pay:Number(pay)||0}:{}),...(condition?{condition}:{})};
}

const WHEN = { come: 'When you summon it', flip: 'When flipped face up', win: 'After defeating a monster', hurt: 'After dealing battle damage', fall: 'When defeated in battle', gone: 'When destroyed', turn: 'At the start of your turn', given: 'When used as a tribute', leave: 'When the hero leaves this form', hold: 'After surviving an attack' };
const DEED = {
  draw: (n) => (n > 1 ? `draw ${n} cards` : 'draw a card'), burn: (n) => `deal ${n} damage to your rival`, heal: (n) => `recover ${n} life points`, row: (n) => (n > 1 ? `destroy up to ${n} rival cards. Back row first, field spell last` : 'destroy a rival back row card, or the field spell if the row is empty'),
  kill: (n) => `destroy your rival’s strongest face-up monster with ${n} ATK or less`, return: (n) => `your rival’s strongest face-up monster${n ? ` with ${n} ATK or less` : ''} goes back to the hand`, call: (n) => `a small monster${n > 9000 ? '' : ` with ${n} ATK or less`} comes from your deck`,
  raise: () => 'another small fallen monster comes back', tire: () => 'your rival’s strongest face-up monster cannot attack next turn', weaken: (n) => `all face-up rival monsters lose ${n} ATK`, drop: () => 'your rival discards a random card',
  grow: (n) => `it gains ${n} ATK`, avenge: () => 'the monster that beat it falls as well',
  aura: (n) => `While it stands open: your other monsters have ${n} more ATK`, dread: (n) => `While it stands open: rival monsters have ${n} less ATK`, hard: () => 'When it loses a battle: it survives, once each turn', pierce: () => 'When attacking a defending monster, deal any excess damage to your rival', lord: (n) => `While it stands open: your pupils have ${n} more ATK`, toll: (n) => `When a pupil of yours falls in battle: deal ${n} damage to your rival`, token: (n) => (n > 1 ? `${n} pupils rise at your side` : 'a pupil rises at your side'),
  double: () => 'When a bigger monster costs it: it counts as two', past: () => 'it may attack past the defenders this turn', guard: () => 'switch to defense, even after attacking',
  surge: (n) => `if it is your second this turn, it gains ${n} ATK until the turn ends`,
  feed: (n) => `that one gains ${n} ATK`, bell: () => 'destroy all face-up enemy monsters', wrap: () => 'Each enemy defeated in battle becomes a mummy and blocks its zone, up to three',
  pupil: () => 'summon a pupil from your hand, or from your deck if you have none in hand',
  land: () => 'return its rider from your graveyard in defense',
  columns: () => 'As long as you control a column, this monster survives battle',
  tiers: (n) => `Once per turn, add a cake from your hand. Each tier adds ${n} ATK and DEF, up to five tiers`,
  face: () => 'While this card is face up, the monster directly opposite it cannot attack',
  lock: () => 'take aim at a face-up rival monster; if that one still stands open when your next turn begins, it is destroyed',
};
// The same deeds when their owner starts them and chooses what they hit; and what he gives for them.
const CHOSEN = {
  kill: (n) => `destroy a face-up rival monster${n > 9000 ? '' : ` with ${n} ATK or less`}`, return: () => 'return an enemy monster to its owner’s hand', tire: () => 'prevent a face-up enemy from attacking next turn', row: () => 'destroy one card in the rival’s back row or their field spell',
  raise: () => 'a small fallen monster comes back', spit: () => 'release the strongest swallowed shark in attack position. It cannot attack this turn', lift: () => 'fly out of reach until your next turn', mark: (n) => `mark a face-up enemy. It loses ${n} ATK and DEF for each monster you control`, feud: () => 'force an enemy to attack a teammate or its own player if alone', veil: () => 'turn another face-up monster face down in defense', hide: () => 'turn this card face down in defense', twice: () => 'it may attack twice this turn',
};
DEED.twice = CHOSEN.twice;
const FORM = 'When the hero takes this form', DISH = 'When it is served'; // for those that wait beside the deck and are brought by a spell
const PRICE = { card: () => 'a card from your hand', life: (n) => `${n} life`, give: (n) => ['another of your monsters', 'a pupil', 'an ink creature'][n], part: () => 'a part' }; // one word for whatever is given: costs
const SPEND = { draxelor: 'a cube', maestrigon: 'a string', bastigon: 'one soldier', obsequia: 'a pupil', kondorath: 'one of its birds' }; // what an ace gives of its fuel, in the words of its deck
// role: of the monster, as in its file.
export function effectText(slug,role){
  const f=EFFECTS[slug];
  if(!f)return '';
  if(slug==='dravenna')return 'When summoned, call a random egg or hatchling token in defense.';
  if(slug==='overtime')return 'When summoned, choose a player from your deck to join in defense.';
  const name=f.skill?f.skill+' · ':'';
  const pay=f.cost&&f.when!=='main'?(f.cost==='card'?'Costs a card from your hand. ':'Costs '+f.pay+' life. '):'';
  if(f.when==='stand')return plain(pay+DEED[f.deed](f.n)+'.');
  if(f.when==='main'){
    const price=f.cost==='part'&&SPEND[slug] || PRICE[f.cost]?.(f.pay);
    const verb=f.cost==='card'?'discard a card':f.cost==='life'?'pay '+f.pay+' LP':
      f.cost==='give'?'tribute '+price:f.cost==='part'?'spend '+price:'';
    const timing=f.cost==='rest'?'Instead of attacking':'Once per turn';
    const deed=f.deed==='grow'?'gain '+f.n+' ATK':f.deed==='twice'?'attack twice this turn':(CHOSEN[f.deed]??DEED[f.deed])(f.n);
    return plain(name+timing+', '+(verb?verb+' to ':'')+deed+'.');
  }
  const timing=(f.when==='come'&&{form:FORM,recipe:DISH}[role])||WHEN[f.when];
  const condition=f.condition?', if '+conditions[f.condition]:'';
  const link=role==='form' || f.deed==='token'?': ':', ';
  return plain(name+pay+timing+condition+link+DEED[f.deed](f.n)+'.');
}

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
  // A pupil, from the first of these places where one is.
  pupil: (d, p, n, m, z, x, from = ['hand', 'deck']) => { const [k, c] = d.pupil(p, from) ?? []; if (!c || d.free(p) === undefined) return []; const l = d.side[p][k]; l.splice(l.indexOf(c), 1); return [d.rise(p, c, 'def', k)]; },
  token: (d, p, n) => Array.from({ length: n }).flatMap(() => d.servant(p)),
  twice: (d, p, n, m) => { m.twice = true; return []; },
  past: (d, p, n, m) => { m.past = true; return []; },
  feed: (d, p, n, m, z) => DO.grow(d, p, n, m, z), // m: the giant it was given up for
  bell: (d, p) => [{ e: 'bell', p }, ...d.raze(d.ranks(1 - p).map((z) => [1 - p, z]))],
  feud: (d, p, n, m, z, x, at) => (at === undefined ? [] : d.feud(1 - p, at)),
  spit: (d, p, n, m) => { const c = m.parts.reduce((a, b) => (d.info(b).atk > d.info(a).atk ? b : a)); m.parts = m.parts.filter((x) => x !== c); const e = d.rise(p, { type: 'monster', ...c }, 'atk', 'belly'); d.side[p].field[e.z].late = d.turn; return [e]; }, // it hunts from the next turn on
  lift: (d, p, n, m, z) => DO.soar(d, p, n, m, z),
  soar: (d, p, n, m, z) => { const s = d.side[p]; s.field[z] = null; s.sky = [...(s.sky ?? []), { m, z }]; return [{ e: 'soar', p, z, slug: m.slug, id: m.id }]; }, // it comes back in begin()
  mark: (d, p, n, m, z, x, at) => { const { id } = d.side[1 - p].field[at]; d.side[p].mark = id; return [{ e: 'aim', p, z, t: at, id }]; }, // see marked()
  lock: (d, p, n, m, z, x, at) => { const s = d.side[p]; s.aims = [...(s.aims ?? []), { id: d.side[1 - p].field[at].id, by: m.id }]; return [{ e: 'aim', p, z, t: at, id: d.side[1 - p].field[at].id }]; }, // the shot falls in upkeep()
  surge: (d, p, n, m, z) => { if (!d.side[p].pulled) return []; m.dash = (m.dash ?? 0) + n; return [{ e: 'boost', p, z, by: n }]; },
  guard: (d, p, n, m, z) => { if (m.pos === 'def') return []; m.pos = 'def'; m.turned = true; return [{ e: 'position', p, z, pos: 'def', slug: m.slug, forced: true }]; },
};
