// Why something cannot be done just now: a few words for the place beside the button, which stays where it is and stands dim.
// why(d, x) for whoever plays; x: a card from his hand or one he has set, the zone of one of his monsters, or somebody who waits beside his deck, as Duel.recipe gives him. The answer names what is not possible by its button
// (Summon, Set, Play, Dock, Wind; Attack, Turn, Power, Wind; Call), each with a sentence or, where his monsters do not pay for it, { cost, rider }. What is not named can be done, or is nothing for this card.
// changed: this monster has changed its position in this turn; the rules only know that it may not move any more. by: the rival's zone that stops the attack.
import { CALL, STYLES, SPELLS, NEEDS, isAce } from './rules.js';
import { EFFECTS } from './effects.js';
import { pt } from './points.js';

const FULL = 'No free place', LIFE = 'Costs more life than you have', NONE = 'No monster of yours', OPEN = 'No face-up monster of yours', RIVAL = 'No face-up rival monster', WORKS = 'It works already', LATE = 'From your second turn on', ONCE = 'Once a turn: used', ONE = 'It stands there already', ONLY = 'Only face-down this turn', GONE = 'Nobody waits beside your deck', KILL = 'Nobody to destroy', IDLE = 'Nobody can attack now';
export const why = (d, x, changed) => (typeof x === 'number' ? { ...ofMonster(d, x, changed), ...ofGear(d, { z: x }) } : x.missing ? ofAce(d, x) : x.type === 'monster' ? { ...ofGreat(d, x), ...ofGear(d, { id: x.id }), ...ofPart(d, x) } : ofSpell(d, x));
// What one of your set cards would do about what is going on just now, in at most five words, and what stands at the foot of the two answers. use: who would fall by it, or that it costs a card; pass: what it brings to let it happen, your monster that falls or the life it takes. Asked of the owner of the card (d.ask).
const DOES = { mirror: 'Destroy the attacker.', pit: 'Destroy it.', deny: 'That card does nothing.', hush: 'The battle ends at once.', equip: `Yours gains ${SPELLS.equip.n} ATK.`, bolt: 'Destroy that card.' }, SIGNS = { Puppet: 'It strikes its own side.', Hero: 'Another hero steps in.' };
export function brief(d, kind) {
  const { p, when, z, t } = d.ask, a = d.player, m = when === 'fall' ? null : d.side[a].field[z], f = when === 'attack' ? d.forecast(z, t, true) : null, sure = f && f !== 'unknown', x = sure ? f.theirs.includes(t) && d.side[p].field[t] : when === 'spell' && d.chain.card.kind === 'smite' && d.side[p].field[d.chain.at];
  return { does: kind === 'dusk' ? (when === 'attack' ? 'The attacker turns face-down.' : 'It turns face-down.') : kind === 'sign' ? SIGNS[d.side[p].style] : DOES[kind], use: ['mirror', 'pit'].includes(kind) && m && !d.side[a].shield ? ['skull', pt(d.strike(a, m))] : kind === 'deny' ? ['hand', '−1'] : undefined,
    pass: x ? ['skull', pt(x.pos === 'def' ? d.def(p, x) : d.atk(p, x))] : sure && f.foe < 0 ? ['heart', `−${pt(-f.foe)}`] : undefined };
}
const own = (d) => d.me.field.filter(Boolean), open = (l) => l.some((m) => m && !m.hidden), NUMBER = ['', 'One', 'Two', 'Three', 'Four', 'Five'];

// Whoever waits beside the deck. What is still missing is told in the deck's own word for those who pay (n: how many; l: their cards), a certain one by its name.
const some = (one, many) => (n) => (n > 1 ? `${NUMBER[n] ?? n} ${many} are missing` : `${NUMBER[1]} ${one} is missing`), named = (d, slug) => `${d.cards[slug].name.split(',')[0]} is missing`;
const PAYS = {
  Fish: some('small shark', 'small sharks'), Candy: some('small cake', 'small cakes'), Tech: some('machine', 'machines'), Arcade: some('small monster', 'small monsters'), Puppet: some('small puppet', 'small puppets'), Trooper: some('soldier', 'soldiers'), Undead: some('pupil', 'pupils'), Bird: some('small bird', 'small birds'),
  Racer: (n, l) => (l[0].level === 3 ? 'A three that leads is missing' : 'A four that follows is missing'), Sports: (n, l, d) => (l[0].slug === STYLES.Sports.first ? named(d, l[0].slug) : some('player', 'players')(n)), Starship: (n, l) => (l[0].level === 2 ? 'The scout is missing' : some('ship', 'ships')(n)), Shadow: (n, l, d) => (l[0].slug === 'chochinra' ? named(d, l[0].slug) : some('of level 3', 'of level 3')(n)),
  Clockwork: (n, l, d) => d.me.pulled ? ONCE : 'The clock is not at twelve', Garden: (n, l, d) => (own(d).length ? 'No plant in bloom yet' : 'No plant of yours'), Magician: some('ink creature', 'ink creatures'), Egypt: (n) => (n > 1 ? 'Two of yours have to fall first' : 'One more of yours has to fall'), Dino: (n, l, d) => (own(d).some((m) => !m.token) ? 'No fallen rival monster' : 'No dinosaur of yours'),
  Norse: some('beast', 'beasts'), Myth: some('statue', 'statues'),
};
const all_ = (l, names) => { const say = `${names.map((c) => c.name.split(',')[0]).join(' and ')} ${names.length > 1 ? 'are' : 'is'} missing`; return l.length > names.length || say.length > 34 ? `${NUMBER[l.length] ?? l.length} are missing` : say; }; // of a dish, a knot, a rider and his dragon: by their names, as long as that is short
function ofAce(d, x) {
  const s = d.me, way = CALL[STYLES[s.style].call], ace = isAce(d.info(x.card)), tool = way.free || s.hand.some((c) => d.brings(c.kind)), of_ = STYLES[s.style].make, l = x.missing.map((slug) => d.cards[slug]), names = [...new Set(l)];
  const no = { turn: LATE, one: ONE, barred: ONLY }[x.why] ?? (!tool ? `No ${of_.name} in your hand` : l.length ? (ace ? PAYS[s.style](l.length, l, d) : d.info(x.card).role === 'form' ? 'No hero of yours' : all_(l, names))
    : x.why ? FULL : s.life <= d.fee(x.card) ? LIFE : d.asks(x.card) && s.hand.length < 2 ? 'Costs a card from your hand' : undefined); return no ? { Call: no } : {};
}
// What goes once a turn: a gear into the clock, a machine or a tier onto another.
function ofGear(d, x) {
  const s = d.me; if (s.style !== 'Clockwork' || d.winds(x) !== null || (x.z === undefined ? !s.hand.some((c) => c.slug && c.id === x.id) : s.field[x.z].token || isAce(d.info(s.field[x.z])))) return {};
  return { Wind: s.pulled ? ONCE : d.stood(d.player) ? ONE : !s.extra.length ? GONE : s.barred ? ONLY : why(d, d.recipe(s.extra[0], undefined, d.player, [x])).Call ?? LATE };
}
const loose = (d) => (!own(d).some((m) => !m.hidden && !m.token && !isAce(d.info(m))) ? 'No open machine of yours' : d.me.extra.length ? why(d, { ...d.recipe(d.me.extra[0]), missing: [] }).Call ?? FULL : GONE); // Tech: nothing can snap onto one of them
function ofPart(d, c) {
  const s = d.me, cake = s.style === 'Candy'; if (!(cake ? s.field.some((m) => d.has(m, 'tiers')) : s.style === 'Tech') || d.canDock(c)) return {};
  return { Dock: s.pulled ? ONCE : cake ? 'Five tiers at most' : loose(d) };
}

function ofGreat(d, c) {
  if (d.canSummon(c)) return d.openly(c) ? {} : { Summon: ONLY };
  const cost = d.cost(c), rider = d.is(d.player, 'Dragon') && Object.values(NEEDS).find((l) => l[1] === c.slug && d.cards[l[0]])?.[0], no = d.me.summoned ? 'One summon a turn: used' : cost ? { cost, ...(rider ? { rider } : {}) } : FULL;
  return { Summon: no, Set: no };
}
function ofSpell(d, c) {
  const trap = SPELLS[c.kind].trap, out = {}; if (!trap && !d.canPlay(c)) out.Play = stops(d, c); if (d.me.hand.includes(c) && d.answers(c) && !d.canSet(c)) out.Set = FULL; return out;
}
function stops(d, c) {
  const lies = d.me.back.includes(c), room = lies || d.me.back.some((b) => !b);
  return { way: () => (d.on(d.player) ? 'It lies on the table already' : FULL), equip: () => OPEN, smite: () => (d.me.life <= SPELLS.smite.n ? LIFE : KILL), dusk: () => 'No face-up monster there', bolt: () => 'No card to destroy', gale: () => 'No card to destroy', draw: () => 'Too few cards in your deck',
    revive: () => (d.free(d.player) === undefined ? FULL : 'No fallen monster of yours'), make: () => (!d.me.extra.length ? GONE : STYLES[d.me.style].ace ? why(d, d.calls()[0]).Call : d.calls().map((x) => (x.missing.length ? null : why(d, x).Call)).find(Boolean)) ?? 'Something is still missing', sign: () => signed(d) }[c.kind]?.() ?? (room ? 'Nothing to use it on' : FULL);
}
// The signature cards, each with what it cannot do without.
function signed(d) {
  const style = Object.keys(STYLES).find((k) => STYLES[k] === STYLES[d.me.style] && k !== 'Pixel'), l = own(d), n = STYLES[style].sign.n; if (['Dragon', 'Magician', 'Myth', 'Undead', 'Garden', 'Shadow', 'Arcade', 'Topology', 'Hero'].includes(style) && d.free(d.player) === undefined) return FULL;
  return { Dragon: () => (l.some((m) => !m.hidden && Object.values(NEEDS).some((x) => x[0] === m.slug)) ? 'The dragon is not in your deck' : 'No rider of yours stands open'), Fish: () => 'No rival monster there', Tech: () => (d.spare() ? loose(d) : 'No machine left'), Sports: () => (l.length ? 'No other player in your deck' : NONE),
    Myth: () => 'No fallen statue of yours', Undead: () => 'No pupil left', Garden: () => 'No fallen plant of yours', Dino: () => IDLE, Shadow: () => 'No small one in your deck', Candy: () => 'No rival monster there', Clockwork: () => WORKS, Arcade: () => 'No small one in your deck', Racer: () => (l.some((m) => d.canAttack(d.me.field.indexOf(m))) ? 'Nobody stands in the way' : IDLE), Band: () => NONE,
    Western: () => (d.me.life <= n ? 'You have too little life' : RIVAL), Topology: () => 'No small one in your deck', Trooper: () => (l.length ? KILL : { cost: 1 }), Bird: () => (d.foe.hushed ? WORKS : RIVAL), Starship: () => WORKS, Puppy: () => (l.length ? 'Too few cards in your deck' : NONE),
    Egypt: () => (open(d.foe.field) ? 'You have too little life' : KILL), Puppet: () => RIVAL, Norse: () => KILL, Hero: () => 'No hero is left', Kitchen: () => 'Your deck has nothing you lack' }[style]?.() ?? 'Nothing to use it on';
}
function ofMonster(d, z, changed) {
  const m = d.me.field[z], out = {}, acted = 'Has used its power'; if (m.column) return { Attack: BEARS, Turn: BEARS, ...(EFFECTS[m.slug]?.when === 'main' && !d.canStart(z) ? { Power: idle(d, z, m, acted) } : {}) };
  if (m.pos === 'atk' && !d.canAttack(z)) { out.Attack = tired(d, z, m, acted); if (out.Attack === HELD && d.faced(d.player, z)) out.by = d.me.field.length - 1 - z; }
  if (!d.canTurn(z)) out.Turn = m.calm ? acted : m.attacked || m.fought ? 'Has attacked this turn' : changed ? 'Has changed its position' : 'Has just arrived';
  if (EFFECTS[m.slug]?.when === 'main' && !d.canStart(z)) out.Power = idle(d, z, m, acted);
  return out;
}
const HELD = 'Cannot attack this turn', BEARS = 'Carries the sun';
const tired = (d, z, m, acted) => (!d.canBattle() ? 'No attack in the first turn' : m.attacked ? 'Has attacked this turn' : m.calm ? acted : m.late === d.turn && !m.stuck && !d.me.hushed ? 'You already attacked this turn' : HELD);
const SPENT = { draxelor: 'No cube left', maestrigon: 'No string left', bastigon: 'No soldier left on board', obsequia: 'No pupil left with it', kondorath: 'No bird left with it', polarion: 'No part left on it', repulsar: 'No part left on it' }; // the fuel of an ace is used up
function idle(d, z, m, acted) {
  const f = EFFECTS[m.slug], p = d.me, marks = !m.hidden && d.marks(m); if (m.hidden) return 'Only while it stands open'; if (m.used) return acted;
  if (f.cost === 'rest' && (!d.able(m) || m.fought)) return m.fought ? 'Has attacked this turn' : tired(d, z, m, acted);
  const poor = { card: !p.hand.length && 'No card in your hand', life: p.life <= f.pay && LIFE, give: !d.gives(z).length && (f.pay ? `No ${['', 'pupil', 'ink creature'][f.pay]} of yours` : { cost: 1 }), part: (m.parts?.length ?? 0) < f.pay && SPENT[m.slug] }[f.cost]; if (poor) return poor;
  if (f.deed === 'twice') return m.twice ? 'Attacks twice already' : m.pos === 'atk' ? tired(d, z, m, acted) : 'Only in attack'; if (f.deed === 'spit' && !m.parts?.length) return 'No shark left inside'; if (['raise', 'token', 'spit'].includes(f.deed) && d.free(d.player) === undefined) return FULL;
  if (f.deed === 'raise') return 'No small fallen monster'; if (f.deed === 'drop') return 'The rival’s hand is empty';
  return { kill: KILL, row: 'No card to destroy', return: 'No rival monster there', tire: RIVAL, lock: RIVAL, mark: d.foe.field.some((q) => q && !q.hidden) ? 'It is marked already' : RIVAL, feud: RIVAL, veil: 'No other face-up monster'}[marks ? f.deed : ''] ?? 'Nothing to use it on';
}
