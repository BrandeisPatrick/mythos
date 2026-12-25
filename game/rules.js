// The duel itself: early-style rules, no screen code. Every action returns a list of events for the screen to show.
import { EFFECTS, DO } from './effects.js';

export const RULES = {
  life: 8000, hand: 5, zones: 5, copies: 3,
  tributes: (level) => (level >= 7 ? 2 : level >= 5 ? 1 : 0),
  firstTurnBattle: false,
};

// Spells and traps. The field spell takes its name from the deck. n: the number in the text.
export const SPELLS = {
  field: { kind: 'field', n: 500, name: 'Hallowed Ground', text: 'Your monsters gain 500 ATK and DEF.' },
  equip: { kind: 'equip', n: 700, name: 'Oathbound Blade', text: 'One of your face-up monsters gains 700 ATK. If it was set, you may open it when that monster is attacked.' },
  smite: { kind: 'smite', n: 1000, name: 'Star of Ruin', text: 'Pay 1000 life. Destroy the rival monster with the highest ATK.' },
  mend: { kind: 'mend', n: 1000, name: 'Sacred Spring', text: 'Gain 1000 life.' },
  burn: { kind: 'burn', n: 800, name: 'Rain of Cinders', text: 'Your rival loses 800 life.' },
  draw: { kind: 'draw', n: 2, name: 'Vault of Ages', text: 'Draw two cards.' },
  revive: { kind: 'revive', name: 'Dawn of the Fallen', text: 'Your strongest fallen monster returns in defence.' },
  hush: { kind: 'hush', name: 'Bell of Silence', text: 'Your rival cannot attack next turn. If it was set, you may open it when the rival attacks: the battle ends at once.' },
  gale: { kind: 'gale', name: 'Sundering Gale', text: 'Destroy every card behind your rival’s monsters, open or set.' },
  mirror: { kind: 'mirror', trap: true, name: 'Vengeful Mirror', text: 'Set it. When a rival monster attacks, you may open it: the attacker is destroyed.' },
  pit: { kind: 'pit', trap: true, n: 1500, name: 'Maw of the Deep', text: 'Set it. When your rival summons a monster with 1500 ATK or more, you may open it: that monster is destroyed.' },
  way: { kind: 'way', stay: true, name: 'Way', text: 'The power of a deck. It works while the card lies on the table. See STYLES.' },
  sign: { kind: 'sign', name: 'Signature', text: 'Every deck has its own. See STYLES.' },
};
// The face of a spell: the signature card takes its name and text from the deck.
export const spellOf = (kind, style) => (kind === 'sign' && STYLES[style]?.sign ? { kind, ...STYLES[style].sign } : kind === 'way' && STYLES[style] ? { kind, stay: true, n: STYLES[style].n, name: STYLES[style].name, text: STYLES[style].text } : SPELLS[kind]);

// Every deck plays its own way: one rule that is always on, three copies or fewer of a signature card (kind 'sign') that no
// other deck has, and its own mix of small, middle and boss monsters and common spells. win and weak: the plan in a few words.
// n: the strength of the rule, as written in the text. tools/balance.mjs checks that all of them are fair.
export const STYLES = {
  Dragon: { way: 'Giants', name: 'Wyrmblood', text: 'Your monsters of level 7 and up need one tribute instead of two.',
    win: 'Bring a giant early and crush everything.', weak: 'All its strength in one giant. Traps and spells.',
    sign: { name: 'Call of the Elder Wyrm', text: 'You may summon one more monster this turn.' },
    mix: [14, 4, 3], spells: { sign: 3, field: 1, draw: 2, smite: 1, revive: 1, gale: 1 } },
  Magician: { way: 'Spells', n: 100, name: 'Arcane Rite', text: 'Every spell you play leaves a rune. Each rune gives all your monsters 100 ATK. Your first spell each turn also draws a card.',
    win: 'Chain spells, gather runes, then let them fall.', weak: 'Slow to start. Fast attacks before the runes are many.',
    sign: { n: 500, name: 'Falling Constellation', text: 'Spend all your runes. Your rival loses 500 life for each.' },
    mix: [13, 4, 2], spells: { sign: 3, field: 2, draw: 2, burn: 2, smite: 1, hush: 1 } },
  Fish: { way: 'Swarm', name: 'Endless Tide', text: 'When one of your monsters falls in battle, the weakest small one in your deck takes its place. Once a turn.',
    win: 'Flood the field and wash the big ones away.', weak: 'Small monsters. Attacks through defenders.',
    sign: { name: 'Drowning Current', text: 'The rival monster with the highest ATK returns to the hand.' },
    mix: [18, 3, 2], spells: { sign: 2, field: 1, gale: 1, burn: 2, hush: 1 } },
  Tech: { way: 'Machine', n: 300, name: 'Iron Ascent', text: 'When your turn begins, all your monsters gain 300 ATK and DEF.',
    win: 'Build one machine that nothing can match.', weak: 'All in one body. Whatever removes it.',
    sign: { name: 'Core Salvage', text: 'Your strongest fallen monster returns to the deck. One of your monsters gains half its ATK, rounded to a hundred.' },
    mix: [13, 5, 2], spells: { sign: 2, field: 2, equip: 3, draw: 2, mirror: 1 } },
  Sports: { way: 'Tag team', n: 300, name: 'Fresh Legs', text: 'When your turn ends, a monster that attacked changes places with one of the same size from your deck. The new one stands in defence with 300 more ATK and DEF.',
    win: 'Strike, tag out, and send in the ace.', weak: 'Nothing it builds stays. Strong walls.',
    sign: { name: 'Call the Champion', text: 'One of your monsters changes places with one of the next size from your deck, ready to attack.' },
    mix: [17, 3, 1], spells: { sign: 2, field: 2, draw: 1, smite: 1, gale: 1, pit: 1, mend: 1 } },
  Myth: { way: 'Fortress', n: 900, name: 'Unbroken Wall', text: 'Your monsters in defence have 900 more DEF.',
    win: 'Play the Seals of Dawn and hold the walls until the last one is lit.', weak: 'Hardly attacks. Losing defenders, or the Seals themselves, puts them out.',
    sign: { n: 5, stay: true, name: 'The Seals of Dawn', text: 'Stays on the table. Each turn you end with a defender lights a seal. 5 seals win the duel. A defender lost in battle puts one out.' },
    mix: [14, 3, 1], spells: { sign: 3, draw: 2, mirror: 3, pit: 1, burn: 2, field: 1 } },
  Undead: { way: 'Graveyard', name: 'Restless Dead', text: 'When your turn begins, the top card of your deck goes to your graveyard. If you have fewer than two monsters, a small one comes back from there.',
    win: 'Fill the graves and raise what lies there, from either side.', weak: 'Its own deck runs out. Machines and sticky rivals.',
    sign: { name: 'Grave Dominion', text: 'The strongest fallen monster of either side rises for you, ready to attack.' },
    mix: [13, 5, 2], spells: { sign: 3, gale: 1, burn: 2, smite: 1, mend: 1, revive: 2 } },
  Garden: { way: 'Drain', n: 500, name: 'Blood Thorns', text: 'When your turn begins, you gain 500 life for each of your monsters. Whatever life you gain, your rival loses.',
    win: 'Stay alive and bleed the rival dry.', weak: 'Slow. Losing its monsters.',
    sign: { n: 600, name: 'Crimson Harvest', text: 'Gain 600 life for each monster on the field, yours and your rival’s.' },
    mix: [15, 3, 2], spells: { sign: 3, field: 3, draw: 1, smite: 1, pit: 2 } },
  Dino: { way: 'Force', n: 200, name: 'Crushing Advance', text: 'Your monsters attack with 200 more ATK. When they beat a defender, the difference is lost as life.',
    win: 'Attack every turn. No wall helps.', weak: 'No traps and poor defence. Bigger monsters and ambushes.',
    sign: { name: 'Primal Fury', text: 'One of your monsters may attack twice this turn.' },
    mix: [13, 5, 4], spells: { sign: 2, field: 3, equip: 1, draw: 1, smite: 1 } },
  Shadow: { way: 'Ambush', n: 1900, name: 'Veiled Blade', text: 'When one of your face-down monsters turns over, your rival’s strongest monster with 1900 ATK or less is destroyed.',
    win: 'Wait unseen, strike first, leave traps behind.', weak: 'Giants above the blade. Destroyed traps.',
    sign: { name: 'Moonless Arrival', text: 'A small monster from your deck is set face-down on your side.' },
    mix: [14, 5, 1], spells: { sign: 2, draw: 1, smite: 1, gale: 1, mirror: 2, pit: 1, equip: 2 } },
  Candy: { way: 'Sticky', n: 500, name: 'Honeyed Chains', text: 'A rival monster that fights one of yours loses 500 ATK and cannot attack next turn.',
    win: 'Slow the rival down until nothing bites.', weak: 'Little force of its own. Many small attackers.',
    sign: { n: 400, name: 'Melting Crown', text: 'All rival monsters lose 400 ATK and DEF.' },
    mix: [15, 4, 1], spells: { sign: 2, field: 3, draw: 1, smite: 1, gale: 1, burn: 2 } },
  Clockwork: { way: 'Patience', n: 600, name: 'Gathering Hour', text: 'When your turn ends, your face-up monsters that did not attack gain 600 ATK.',
    win: 'Wind up, wait, and strike once.', weak: 'The first turns. Attacks while it waits.',
    sign: { name: 'The Stopped Hour', text: 'Your rival cannot summon monsters next turn.' },
    mix: [13, 4, 3], spells: { sign: 2, field: 2, equip: 1, smite: 1, hush: 1, gale: 2, burn: 1 } },
  Arcade: { way: 'Lives', n: 200, name: 'Twice Risen', text: 'Each of your monsters survives its first lost battle and gains 200 ATK.',
    win: 'Lose, stand up, and come back stronger.', weak: 'Spells and traps, which take every life at once.',
    sign: { n: 300, name: 'One More Life', text: 'One of your monsters gains one more life and 300 ATK.' },
    mix: [14, 4, 2], spells: { sign: 3, field: 1, burn: 2, smite: 1, gale: 2, mend: 1 } },
  Racer: { way: 'Speed', n: 1200, name: 'First Blood', text: 'A monster has 1200 more ATK on the turn it is summoned.',
    win: 'Hit first and overtake the defenders.', weak: 'Out of breath after the first strike.',
    sign: { name: 'Overtake', text: 'One of your monsters may attack past the defenders this turn.' },
    mix: [15, 2, 4], spells: { sign: 3, field: 1, equip: 1, draw: 1, burn: 2, gale: 1 } },
  Band: { way: 'Combo', n: 600, name: 'Battle Hymn', text: 'Once a turn, a monster that destroys another in battle gains 600 ATK. If that one stood in attack, it may attack again.',
    win: 'Gather the band and end it in one great turn.', weak: 'Alone, each is weak. Losing members early.',
    sign: { n: 500, name: 'Crescendo', text: 'This turn each of your monsters gains 500 ATK for every monster on your side.' },
    mix: [14, 4, 2], spells: { sign: 3, field: 3, equip: 2, smite: 2 } },
  Western: { way: 'Luck', n: 2000, name: 'High Noon', text: 'Every attack tosses a coin. Heads: 2000 more ATK for that battle.',
    win: 'Raise the stakes and trust the coin.', weak: 'Tails.',
    sign: { n: 1200, name: 'All or Nothing', text: 'Toss a coin. Heads: the strongest rival monster is destroyed. Tails: you lose 1200 life.' },
    mix: [14, 4, 2], spells: { sign: 3, field: 2, equip: 1, draw: 1, mirror: 3 } },
};
const PLAIN = { mix: [9, 3, 4], spells: { field: 2, equip: 2, smite: 1, mend: 1, burn: 1, mirror: 1 } };

// 30 cards in the mix of the deck's style and two copies of the spell that carries its power; monsters marked extra (fusions) come after them and never into the main deck.
// It is (tools/balance.mjs checks that it is fair); every monster of a size turns up equally often.
export function buildDeck(monsters, style) {
  const { mix, spells } = STYLES[style] ?? PLAIN, by = monsters.filter((m) => !m.extra).sort((a, b) => a.level - b.level || (a.slug < b.slug ? -1 : 1)), out = [];
  mix.forEach((n, t) => {
    const tier = by.filter((m) => RULES.tributes(m.level) === t), pool = tier.length ? tier : by;
    for (let i = 0; i < n; i++) out.push({ type: 'monster', slug: pool[i % pool.length].slug });
  });
  for (const [k, n] of Object.entries(STYLES[style] ? { way: 2, ...spells } : spells)) for (let i = 0; i < n; i++) out.push({ type: 'spell', kind: k });
  for (const m of monsters) if (m.extra) out.push({ type: 'monster', slug: m.slug, extra: true });
  return out;
}

export function random(seed) { // small repeatable generator, so that a duel can be replayed in tests
  let s = seed >>> 0 || 1;
  return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// The signature cards. ok: may it be played. aim: on which of your own monsters (then z is needed). run: does it, returns the events.
const grown = (m, atk, def = 0) => { m.plus = (m.plus ?? 0) + atk; m.guard = (m.guard ?? 0) + def; };
const all = (d) => d.me.field.filter(Boolean);
const SIGN = {
  Dragon: { ok: () => true, run: (d) => { d.me.more++; return []; } },
  Magician: { ok: (d) => d.me.count > 0, run: (d, z, m, n) => { const k = d.me.count; d.me.count = 0; return [{ e: 'count', p: d.player, now: 0 }, ...d.hurt(1 - d.player, k * n)]; } },
  Fish: { ok: (d) => d.foe.field.some(Boolean), run: (d) => { const p = 1 - d.player, z = d.top(p), { hidden } = d.foe.field[z], e = d.bounce(p, z); return [hidden ? { ...e, hidden } : e]; } },
  Tech: { aim: (d, m) => !m.hidden && d.me.grave.some((c) => c.type === 'monster'), run: (d, z, m) => {
    const g = d.me.grave, i = g.reduce((b, c, q) => (c.type === 'monster' && (b < 0 || d.info(c).atk > d.info(g[b]).atk) ? q : b), -1), [c] = g.splice(i, 1), by = Math.round(d.info(c).atk / 200) * 100;
    d.stow(d.player, 'deck', c); grown(m, by);
    return [{ e: 'boost', p: d.player, by, z }];
  } },
  Sports: { aim: (d, m) => d.bench(m, 1) >= 0, run: (d, z, m) => { const out = d.swap(z, d.bench(m, 1), 'atk'); delete d.me.field[z].late; return out; } },
  Myth: { ok: (d, lies) => !d.seals(d.player) && (lies || d.me.back.some((b) => !b)), run: (d) => { d.me.count = 0; return [{ e: 'count', p: d.player, now: 0 }]; } }, // it lies open among the set cards, see seals()
  Undead: { ok: (d) => d.free(d.player) !== undefined && d.side.some((s) => s.grave.some((c) => c.type === 'monster')), run: (d) => {
    const dead = d.side.flatMap((s) => s.grave.filter((c) => c.type === 'monster').map((c) => ({ s, c }))), { s, c } = dead.reduce((a, b) => (d.info(b.c).atk > d.info(a.c).atk ? b : a));
    s.grave.splice(s.grave.indexOf(c), 1);
    const e = d.rise(d.player, c, 'atk', 'grave'), m = d.me.field[e.z]; delete m.late; if (s !== d.me) m.of = d.side.indexOf(s);
    return [e];
  } },
  Garden: { ok: (d) => d.side.some((s) => s.field.some(Boolean)), run: (d, z, m, n) => d.gain(d.player, n * d.side.flatMap((s) => s.field).filter(Boolean).length) },
  Dino: { aim: (d, m, z) => d.canAttack(z) && !m.twice, run: (d, z, m) => { m.twice = true; return []; } },
  Shadow: { ok: (d) => d.free(d.player) !== undefined && d.me.deck.some((c) => c.type === 'monster' && !d.tier(c)), run: (d) => {
    const [c] = d.me.deck.splice(d.me.deck.findIndex((x) => x.type === 'monster' && !d.tier(x)), 1), { p, z, slug } = d.rise(d.player, c, 'def', 'deck');
    d.me.field[z].hidden = true;
    return [{ e: 'summon', p, z, hidden: true, slug }];
  } },
  Candy: { ok: (d) => d.foe.field.some(Boolean), run: (d, z, m, n) => { for (const x of d.foe.field) if (x) grown(x, -n, -n); return [{ e: 'boost', p: 1 - d.player, by: -n }]; } },
  Clockwork: { ok: (d) => !d.foe.barred, run: (d) => { d.foe.barred = true; return []; } },
  Arcade: { aim: (d, m) => !m.hidden, run: (d, z, m, n) => { m.lives = (m.lives ?? 1) + 1; grown(m, n); return [{ e: 'boost', p: d.player, by: n, z }]; } },
  Racer: { aim: (d, m, z) => d.canAttack(z) && !d.direct(z), run: (d, z, m) => { m.past = true; return []; } },
  Band: { ok: (d) => all(d).length > 0, run: (d, z, m, n) => { const by = n * all(d).length; for (const x of all(d)) x.dash = (x.dash ?? 0) + by; return [{ e: 'boost', p: d.player, by }]; } },
  Western: { ok: (d) => d.foe.field.some(Boolean) && d.me.life > STYLES.Western.sign.n, run: (d, z, m, n) => { const heads = d.rnd() < 0.5, p = d.player; return [{ e: 'coin', p, heads }, ...(heads ? [d.destroy(1 - p, d.top(1 - p), 'spell')] : d.hurt(p, n))]; } },
};

export class Duel {
  constructor(cards, deckA, deckB, seed = Date.now(), styles = []) {
    this.cards = Object.fromEntries(cards.map((c) => [c.slug, c]));
    const roll = random(seed); this.rolls = 0;
    this.rnd = () => { this.rolls++; return roll(); };
    this.ids = 0;
    this.side = [deckA, deckB].map((d, i) => ({
      style: styles[i] ?? null, life: RULES.life, deck: this.shuffle(d.filter((c) => !c.extra).map((c) => ({ ...c, id: ++this.ids }))), hand: [],
      extra: d.filter((c) => c.extra).map((c) => ({ ...c, id: ++this.ids })), // fused monsters: open to their owner, never drawn
      field: Array(RULES.zones).fill(null), back: Array(RULES.zones).fill(null), ground: null, grave: [], summoned: false, more: 0, count: 0, hushed: false, barred: false,
    }));
    this.turn = 0; this.player = 0; this.phase = 'main'; this.winner = null;
    this.ask = null; this.minds = [null, null]; // see moment()
    for (const p of this.side) { // the opening hand always holds the deck's own spell
      const i = p.deck.findIndex((c) => c.kind === 'way'); if (i >= RULES.hand) [p.deck[i], p.deck[RULES.hand - 1]] = [p.deck[RULES.hand - 1], p.deck[i]];
      const low = (c) => c.type === 'monster' && !this.tier(c), j = p.deck.findIndex(low); // and, for both players alike, a monster that can be summoned at once
      if (j >= RULES.hand) { const k = p.deck[0].kind === 'way' ? 1 : 0; [p.deck[j], p.deck[k]] = [p.deck[k], p.deck[j]]; }
      p.hand = p.deck.splice(0, RULES.hand);
    }
  }

  shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  get me() { return this.side[this.player]; }
  get foe() { return this.side[1 - this.player]; }
  info(m) { return this.cards[m.slug]; }
  bonus(side) { return side.ground ? SPELLS.field.n : 0; }
  n(p) { return STYLES[this.side[p].style].n; }
  on(p) { return this.side[p].back.some((b) => b?.up && b.kind === 'way'); } // the deck's own spell lies on the table: only then its power works
  is(p, style) { return this.side[p].style === style && this.on(p); }
  atk(p, m) { return Math.max(0, this.info(m).atk + (m.plus ?? 0) + (m.dash ?? 0) + this.bonus(this.side[p]) + (this.is(p, 'Magician') ? this.n(p) * this.side[p].count : 0) + this.air(p, m)); }
  def(p, m) { return Math.max(0, this.info(m).defense + (m.guard ?? 0) + this.bonus(this.side[p]) + (this.is(p, 'Myth') && m.pos === 'def' ? this.n(p) : 0)); }
  seals(p) { return this.side[p].back.some((b) => b?.up && b.kind === 'sign'); } // the Seals of Dawn lie on the table
  // What open monsters do to the ATK of the others, on both sides.
  air(p, m) { let n = 0; for (const q of [0, 1]) for (const x of this.side[q].field) if (x && x !== m && !x.hidden) { const f = EFFECTS[x.slug]; if (f?.deed === (q === p ? 'aura' : 'dread')) n += q === p ? f.n : -f.n; } return n; }
  has(m, deed) { return !!m && !m.hidden && EFFECTS[m.slug]?.deed === deed; }
  // A monster's own effect, if this is its moment.
  fire(when, p, m, z, x) {
    const f = EFFECTS[m.slug]; if (f?.when !== when || this.winner !== null) return [];
    const out = DO[f.deed](this, p, f.n, m, z, x); return out.length ? [{ e: 'effect', p, z, slug: m.slug }, ...out] : [];
  }
  // Cards behind the monsters are blown away; with the Seals of Dawn all their light goes out.
  blow(p, list) {
    const f = this.side[p], lit = this.seals(p); for (const i of list) { const { up, ...c } = f.back[i]; f.grave.push(c); f.back[i] = null; }
    const out = [{ e: 'gale', p, n: list.length }]; if (lit && !this.seals(p)) { f.count = 0; out.push({ e: 'count', p, now: 0, out: true }); } return out;
  }
  strike(p, m) { return this.atk(p, m) + (this.is(p, 'Dino') ? this.n(p) : 0); } // the ATK it attacks with
  tier(x) { return RULES.tributes(this.info(x).level); } // 0 small, 1 middle, 2 boss
  power(p, m) { return m.pos === 'atk' ? this.atk(p, m) : this.def(p, m); }

  // ---- turn
  begin() {
    const p = this.me;
    this.turn++; this.phase = 'main'; p.summoned = false; p.more = 0; this.studied = false; for (const s of this.side) s.called = false;
    for (const m of p.field) if (m) { m.attacked = m.again = m.fought = false; m.turned = false; }
    if (this.turn === 1) return this.upkeep(); // whoever starts does not draw: that makes up for the first move
    if (!p.deck.length) return this.end(1 - this.player, 'deck');
    const card = p.deck.shift();
    p.hand.push(card);
    const out = [{ e: 'draw', p: this.player, card }];
    return [...out, ...this.upkeep()];
  }
  // What the deck's own rule does at the start of the turn.
  upkeep() { const out = this.power1(); for (const [z, m] of this.me.field.entries()) if (m && !m.hidden) out.push(...this.fire('turn', this.player, m, z)); return out; }
  power1() {
    const n = this.player, p = this.me, own = p.field.filter(Boolean);
    if (this.is(n, 'Tech') && own.length) {
      for (const m of own) { m.plus = (m.plus ?? 0) + this.n(n); m.guard = (m.guard ?? 0) + this.n(n); }
      return [{ e: 'style', p: n }, { e: 'boost', p: n, by: this.n(n) }];
    }
    if (this.is(n, 'Garden') && own.length) return [{ e: 'style', p: n }, ...this.gain(n, this.n(n) * own.length)];
    if (this.is(n, 'Undead')) { // the top card is buried first, so that it can rise at once
      const out = [];
      if (p.deck.length > 1) { p.grave.push(p.deck.shift()); out.push({ e: 'draw', p: n, buried: true }); }
      const i = own.length < 2 ? p.grave.reduce((b, c, q) => (c.type === 'monster' && !this.tier(c) && (b < 0 || this.info(c).defense > this.info(p.grave[b]).defense) ? q : b), -1) : -1;
      if (i >= 0) { const [c] = p.grave.splice(i, 1); out.push({ e: 'style', p: n }, this.rise(n, c, 'def', 'grave')); }
      return out;
    }
    return [];
  }
  finish() {
    if (this.winner !== null) return [];
    const p = this.player, own = this.me.field.filter(Boolean), out = [], idle = own.filter((m) => !m.attacked && !m.hidden);
    if (this.is(p, 'Clockwork') && idle.length) { for (const m of idle) m.plus = (m.plus ?? 0) + this.n(p); out.push({ e: 'style', p }, { e: 'boost', p, by: this.n(p) }); }
    if (this.is(p, 'Sports')) for (const [z, m] of this.me.field.entries()) { // who attacked makes way for a fresh teammate
      const i = m?.attacked && !this.info(m).extra ? this.bench(m) : -1; // the fused captain stays
      if (i >= 0) { if (!out.length) out.push({ e: 'style', p }); out.push(...this.swap(z, i, 'def')); grown(this.me.field[z], this.n(p), this.n(p)); }
    }
    for (const m of own) { m.dash = 0; m.twice = m.past = false; if (m.stuck) m.stuck--; }
    if (this.seals(p) && own.some((m) => m.pos === 'def')) {
      out.push({ e: 'count', p, now: ++this.me.count });
      if (this.me.count >= STYLES.Myth.sign.n) return [...out, ...this.end(p, 'seals')];
    }
    this.me.hushed = this.me.barred = false;
    this.player = 1 - p;
    return [...out, { e: 'turn', p: this.player }, ...this.begin()];
  }
  canBattle() { return RULES.firstTurnBattle || this.turn > 1; }
  end(w, why) { this.winner = w; return [{ e: 'win', p: w, why }]; }
  free(p) { return [2, 1, 3, 0, 4].find((q) => !this.side[p].field[q]); }
  // How many of your monsters it costs to bring this one.
  cost(card, p = this.player) { const n = RULES.tributes(this.info(card).level); return n === 2 && this.is(p, 'Dragon') ? 1 : n; }
  // A monster comes from the deck or the graveyard without a summon.
  rise(p, c, pos, from, z = this.free(p)) {
    this.side[p].field[z] = { id: c.id, slug: c.slug, pos, hidden: false, attacked: false, turned: true, plus: 0, guard: 0, ...this.late };
    return { e: 'rise', p, z, slug: c.slug, from };
  }
  // Where in your deck a monster of the same size waits (up: one, for the next size), or -1. Who is stuck stays.
  bench(m, up = 0) { return m.stuck ? -1 : this.me.deck.findIndex((c) => c.type === 'monster' && this.tier(c) === this.tier(m) + up); }
  swap(z, i, pos) { // your monster goes under the deck, card i of the deck takes its place
    const p = this.me, m = p.field[z], [c] = p.deck.splice(i, 1);
    p.field[z] = null; this.stow(m.of ?? this.player, 'deck', { type: 'monster', slug: m.slug, id: m.id });
    return [{ e: 'destroy', p: this.player, z, slug: m.slug, why: 'return', ...(m.hidden ? { hidden: true } : {}) }, this.rise(this.player, c, pos, 'deck', z)];
  }
  // A set monster turns over. From the Shadow deck it strikes at once.
  reveal(p, m) {
    if (!m.hidden) return [];
    m.hidden = false;
    const z = this.is(p, 'Shadow') ? this.top(1 - p, this.n(p)) : -1, out = z < 0 ? [] : [{ e: 'style', p }, this.destroy(1 - p, z, 'ambush')];
    return [...out, ...this.fire('flip', p, m, this.side[p].field.indexOf(m))];
  }
  // Zone of the monster with the highest ATK, not above max; -1 if there is none.
  top(p, max = Infinity) { const f = this.side[p].field; return f.reduce((b, m, q) => (m && this.atk(p, m) <= max && (b < 0 || this.atk(p, m) > this.atk(p, f[b])) ? q : b), -1); }
  need(ok, why) { if (!ok) throw new Error(why); }

  // ---- the same duel on two screens: plain data in, and a short sum of the whole state to compare
  // One move of the player whose turn it is: { a: 'summon', id, hidden, tributes, to (the zone, if chosen) } | { a: 'play', id, z } | { a: 'attack', z, t }
  // | { a: 'turn', z } | { a: 'set', id } | { a: 'fuse', id, tributes, to } | { a: 'finish' }, and { a: 'answer', z } of the player who is asked. With p, the move is refused unless it is that player's turn. A bad move throws and changes nothing.
  do({ a, p, id, z, t, hidden, tributes, to } = {}) {
    const zone = (q) => Number.isInteger(q) && q >= 0 && q < RULES.zones;
    this.need(this.winner === null, 'The duel is over.');
    if (a === 'answer') { this.need(this.ask && (p === undefined || p === this.ask.p), 'There is nothing to answer.'); return this.answer(z ?? null); }
    this.need(!this.ask, 'The rival is asked first.');
    this.need(p === undefined || p === this.player, 'It is not your turn.');
    if (a === 'set') return this.set(id);
    if (a === 'fuse') { const g = tributes ?? []; this.need(Array.isArray(g) && g.every(zone) && (to === undefined || to === null || zone(to)), 'There is no such zone.'); return this.fuse(id, g, to ?? undefined); }
    if (a === 'summon') { const g = tributes ?? []; this.need(Array.isArray(g) && g.every(zone) && (to === undefined || to === null || zone(to)), 'There is no such zone.'); return this.summon(id, { hidden: hidden === true, tributes: g, zone: to ?? undefined }); }
    if (a === 'play') { this.need(z === undefined || z === null || zone(z), 'There is no such zone.'); return this.play(id, z ?? undefined); }
    if (a === 'attack') { this.need(zone(z) && (t === undefined || t === null || zone(t)), 'There is no such zone.'); return this.attack(z, t ?? null); }
    if (a === 'turn') { this.need(zone(z), 'There is no such zone.'); return this.turnTo(z); }
    this.need(a === 'finish', 'Unknown move.');
    return this.finish();
  }
  check() {
    const s = JSON.stringify([this.turn, this.player, this.phase, this.winner, !!this.studied, this.rolls, this.ask, this.side]);
    let h = 0x811c9dc5, g = 0x9e3779b9;
    for (let i = 0; i < s.length; i++) { h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0; g = Math.imul(g ^ h, 0x85ebca6b) >>> 0; }
    return (h * 0x100000 + (g >>> 12)).toString(36);
  }

  // ---- cards are played before the battle and after it; whoever arrives after the first attack waits until the next turn
  get late() { return this.phase === 'battle' ? { late: this.turn } : {}; }
  // A card goes back to the hand or the deck; a fused monster always to its own place. A stolen monster (of: whose it is) falls to the graveyard, and goes back to the hand, of its owner.
  stow(p, where, c) { const s = this.side[p]; (c.type === 'monster' && this.info(c).extra ? s.extra : s[where]).push(c); }
  bounce(p, z) { const e = this.destroy(p, z, 'return'); this.stow(e.to ?? p, 'hand', this.side[e.to ?? p].grave.pop()); return e; }
  // Fusion: two of your open monsters whose levels together reach that of the fused one become it. That is no normal summon.
  // Which zones may (still) be chosen for it, one of them already given or none.
  partners(card, give = []) {
    const f = this.me.field, n = this.info(card).level, open = f.map((m, z) => z).filter((z) => f[z] && !f[z].hidden && !this.info(f[z]).extra), fit = (a, b) => a !== b && this.info(f[a]).level + this.info(f[b]).level >= n;
    return open.filter((a) => (give.length ? !give.includes(a) && fit(a, give[0]) : open.some((b) => fit(a, b))));
  }
  canFuse(card) { return this.winner === null && !this.me.barred && this.me.extra.some((c) => c.id === card.id) && this.partners(card).length > 1; }
  fuse(id, give, zone) {
    const p = this.me, i = p.extra.findIndex((c) => c.id === id), card = p.extra[i], [a, b] = give;
    this.need(card && this.canFuse(card), 'You cannot fuse now.'); this.need(give.length === 2 && this.partners(card).includes(a) && this.partners(card, [a]).includes(b), 'These two do not fit together.');
    this.need(zone === undefined || !p.field[zone] || give.includes(zone), 'That zone is taken.');
    const out = give.map((z) => this.destroy(this.player, z, 'fuse')), z = zone ?? a; p.extra.splice(i, 1);
    p.field[z] = { id: card.id, slug: card.slug, pos: 'atk', hidden: false, attacked: false, turned: true, plus: 0, guard: 0, dash: 0, ...this.late };
    return [...out, { e: 'summon', p: this.player, z, hidden: false, slug: card.slug, fuse: true }, ...this.moment('summon', z)];
  }
  canSummon(card) {
    if (card.type !== 'monster' || (this.me.summoned && !this.me.more) || this.me.barred || this.winner !== null) return false;
    const cost = this.cost(card), have = this.me.field.filter(Boolean).length;
    return cost ? have >= cost : have < RULES.zones;
  }
  // hidden: set face-down in defence. tributes: zones of your own monsters to give up.
  summon(id, { hidden = false, tributes = [], zone } = {}) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), card = p.hand[i];
    this.need(card && this.canSummon(card), 'You cannot summon that now.');
    const cost = this.cost(card), pick = [...new Set(tributes)];
    this.need(pick.length === cost && pick.every((z) => p.field[z]), `Choose ${cost} of your monsters to give up.`);
    this.need(zone === undefined || !p.field[zone] || pick.includes(zone), 'That zone is taken.');
    const out = pick.map((z) => this.destroy(this.player, z, 'tribute'));
    const z = zone ?? this.free(this.player);
    this.need(z !== undefined && !p.field[z], 'That zone is taken.');
    p.hand.splice(i, 1); if (p.summoned) p.more--; p.summoned = true;
    p.field[z] = { id: card.id, slug: card.slug, pos: hidden ? 'def' : 'atk', hidden, attacked: false, turned: true, plus: 0, guard: 0, dash: !hidden && this.is(this.player, 'Racer') ? this.n(this.player) : 0, ...this.late };
    out.push({ e: 'summon', p: this.player, z, hidden, slug: card.slug });
    return hidden ? out : [...out, ...this.moment('summon', z)];
  }
  // ---- answers: whoever is attacked, or sees a monster arrive, may open one of the cards set before.
  // Which of p's set cards fit. when: 'summon' (z arrived) or 'attack' (z attacks zone t, or null for the player).
  replies(p, when, z, t = null) {
    const s = this.side[p], m = this.me.field[z], x = t === null ? null : s.field[t], fit = when === 'summon' ? { pit: this.atk(this.player, m) >= SPELLS.pit.n } : { mirror: true, hush: true, equip: !!x && !x.hidden && x.pos === 'atk' };
    return s.back.map((b, i) => i).filter((i) => s.back[i] && !s.back[i].up && fit[s.back[i].kind]);
  }
  // minds[p]: how p answers. A function decides at once (the computer), 'ask' stops the duel until { a: 'answer' } comes (a person);
  // without one, the first trap that fits goes off by itself.
  moment(when, z, t = null) {
    const p = 1 - this.player, may = this.replies(p, when, z, t), mind = this.minds[p];
    if (may.length && mind === 'ask') { this.ask = { p, when, z, t, may }; return [{ e: 'ask', ...this.ask }]; }
    const i = !may.length ? null : mind ? mind(this, { p, when, z, t, may }) : may.find((q) => SPELLS[this.side[p].back[q].kind].trap) ?? null;
    return this.after(when, z, t, may.includes(i) ? i : null);
  }
  answer(i) {
    const q = this.ask; this.need(i === null || q.may.includes(i), 'That card cannot answer this.');
    this.ask = null; return this.after(q.when, q.z, q.t, i);
  }
  // The answer is given (i: the zone of the opened card, or null): it works, and what was interrupted goes on.
  after(when, z, t, i) {
    const a = this.player, p = 1 - a, s = this.side[p], m = this.me.field[z], out = [];
    if (i !== null) {
      const { kind } = s.back[i]; s.grave.push(s.back[i]); s.back[i] = null;
      out.push({ e: 'snare', p, z: i, kind, ...(when === 'attack' ? { attacker: { p: a, z, slug: m.slug } } : {}) });
      if (this.is(p, 'Magician') && !SPELLS[kind].trap) { out.push({ e: 'count', p, now: ++s.count }); if (s.field.some(Boolean)) out.push({ e: 'boost', p, by: this.n(p) }); }
      if (kind === 'mirror' || kind === 'pit') return [...out, this.destroy(a, z, 'trap')];
      if (kind === 'hush') { this.me.hushed = true; return [...out, { e: 'hush', p: a }]; }
      if (kind === 'equip') { s.field[t].plus = (s.field[t].plus ?? 0) + SPELLS.equip.n; out.push({ e: 'boost', p, by: SPELLS.equip.n, z: t }); }
    }
    return [...out, ...(when === 'summon' ? this.fire('come', a, m, z) : this.clash(z, t))];
  }
  // Switch between attack and defence once a turn, not on the turn it arrived and not after attacking.
  canTurn(z) { const m = this.me.field[z]; return !!m && !m.turned && !m.attacked && !m.fought && this.winner === null; }
  turnTo(z) {
    this.need(this.canTurn(z), 'That monster cannot change position now.');
    const m = this.me.field[z];
    m.pos = m.pos === 'atk' ? 'def' : 'atk'; m.turned = true;
    const struck = this.reveal(this.player, m);
    return [{ e: 'position', p: this.player, z, pos: m.pos }, ...struck];
  }
  // The zones of your own monsters that a card can be played on, or null for a card that needs no monster chosen.
  aims(card) {
    const ok = card.kind === 'equip' ? (d, m) => !m.hidden : card.kind === 'sign' ? SIGN[this.me.style].aim : null;
    return ok ? this.me.field.map((m, z) => z).filter((z) => this.me.field[z] && ok(this, this.me.field[z], z)) : null;
  }
  // Any spell can lie face-down first, to be played from there later or only to be feared.
  canSet(card) { return card?.type === 'spell' && this.winner === null && this.me.hand.includes(card) && this.me.back.some((b) => !b); }
  set(id) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), z = p.back.indexOf(null);
    this.need(this.canSet(p.hand[i]), 'You cannot set that now.');
    [p.back[z]] = p.hand.splice(i, 1); return [{ e: 'set', p: this.player, z }];
  }
  canPlay(card) {
    if (card.type !== 'spell' || this.winner !== null || (card.kind === 'sign' && !SIGN[this.me.style])) return false;
    const aims = this.aims(card);
    if (aims) return aims.length > 0;
    const lies = this.me.back.includes(card), room = lies || this.me.back.some((b) => !b); // a set card needs no further place
    if (card.kind === 'way') return !this.on(this.player) && room;
    if (card.kind === 'sign') return SIGN[this.me.style].ok(this, lies);
    if (card.kind === 'smite') return this.foe.field.some(Boolean) && this.me.life > SPELLS.smite.n;
    if (SPELLS[card.kind].trap) return !lies && room;
    if (card.kind === 'draw') return this.me.deck.length >= 2;
    if (card.kind === 'gale') return this.foe.back.some(Boolean);
    if (card.kind === 'revive') return this.free(this.player) !== undefined && this.me.grave.some((c) => c.type === 'monster');
    return true;
  }
  play(id, target) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), from = i < 0 ? p.back.findIndex((c) => c?.id === id && !c.up) : -1, card = p.hand[i] ?? p.back[from];
    this.need(card && this.canPlay(card), 'You cannot play that now.');
    this.need(this.aims(card)?.includes(target) ?? true, 'Choose one of your monsters for it.');
    if (i < 0) p.back[from] = null; else p.hand.splice(i, 1);
    const out = [{ e: 'spell', p: this.player, kind: card.kind, z: target, ...(i < 0 ? { from } : {}) }];
    if (SPELLS[card.kind].trap) { const z = p.back.indexOf(null); p.back[z] = card; return [{ e: 'set', p: this.player, z }]; }
    if (this.is(this.player, 'Magician') && card.kind !== 'sign') {
      out.push({ e: 'count', p: this.player, now: ++p.count });
      if (p.field.some(Boolean)) out.push({ e: 'boost', p: this.player, by: this.n(this.player) });
    }
    if (this.is(this.player, 'Magician') && p.deck.length > 1 && !this.studied) {
      this.studied = true;
      const c = p.deck.shift();
      p.hand.push(c); out.push({ e: 'draw', p: this.player, card: c });
    }
    if (card.kind === 'field') { if (p.ground) p.grave.push(p.ground); p.ground = card; return out; }
    if (card.kind === 'revive') {
      const j = p.grave.reduce((b, c, q) => (c.type === 'monster' && (b < 0 || this.info(c).atk > this.info(p.grave[b]).atk) ? q : b), -1), [c] = p.grave.splice(j, 1);
      out.push(this.rise(this.player, c, 'def', 'grave'));
    }
    if (spellOf(card.kind, p.style).stay) p.back[p.back.indexOf(null)] = { ...card, up: true }; else p.grave.push(card);
    if (card.kind === 'sign') out.push(...SIGN[p.style].run(this, target, p.field[target], STYLES[p.style].sign.n));
    if (card.kind === 'draw') for (const c of p.deck.splice(0, 2)) { p.hand.push(c); out.push({ e: 'draw', p: this.player, card: c }); }
    if (card.kind === 'hush') { this.foe.hushed = true; out.push({ e: 'hush', p: 1 - this.player }); }
    if (card.kind === 'gale') {
      const b = this.foe.back; out.push(...this.blow(1 - this.player, b.map((c, i) => i).filter((i) => b[i])));
    }
    if (card.kind === 'equip') p.field[target].plus = (p.field[target].plus ?? 0) + SPELLS.equip.n;
    if (card.kind === 'mend') out.push(...this.gain(this.player, SPELLS.mend.n));
    if (card.kind === 'burn') out.push(...this.hurt(1 - this.player, SPELLS.burn.n));
    if (card.kind === 'smite') {
      const z = this.top(1 - this.player);
      out.push(...this.hurt(this.player, SPELLS.smite.n), this.destroy(1 - this.player, z, 'spell'));
    }
    return out;
  }

  // ---- battle
  canAttack(z) { const m = this.me.field[z]; return !!m && this.canBattle() && !this.me.hushed && m.pos === 'atk' && !m.attacked && !m.stuck && m.late !== this.turn && this.winner === null; }
  // May this monster strike the rival directly? Always when no monster is in the way.
  direct(z) { return !this.foe.field.some(Boolean) || !!this.me.field[z]?.past; }
  attack(z, target = null) {
    this.need(this.canAttack(z), 'That monster cannot attack now.');
    const m = this.me.field[z];
    this.need(target === null ? this.direct(z) : this.foe.field[target], target === null ? 'A monster is in the way.' : 'There is no monster there.');
    this.phase = 'battle'; m.attacked = m.fought = true;
    return this.moment('attack', z, target);
  }
  // The blow itself, once nothing stops it any more.
  clash(z, target) {
    const a = this.player, d = 1 - a, m = this.me.field[z], t = target === null ? null : this.foe.field[target], out = [], flipped = !!t?.hidden;
    if (flipped) {
      const struck = this.reveal(d, t);
      if (struck.length) out.push({ e: 'position', p: d, z: target, pos: t.pos }, ...struck);
      if (this.winner !== null || !this.me.field[z]) return out; // the ambush ended the duel, or took the attacker
    }
    const heads = this.is(a, 'Western') && this.rnd() < 0.5, A = this.strike(a, m) + (heads ? this.n(a) : 0);
    if (this.is(a, 'Western')) out.push({ e: 'coin', p: a, heads });
    const blow = (p, n) => { const l = this.hurt(p, n); l[0].blow = true; return l; }; // marked: this life was lost in the fight itself, not by an effect
    if (!t) out.push({ e: 'battle', p: a, z, slug: m.slug, direct: true, atk: A, loss: A }, ...blow(d, A), ...this.fire('hurt', a, m, z));
    else {
      const pos = t.pos, B = this.power(d, t), from = out.length;
      out.push({ e: 'battle', p: a, z, target, slug: m.slug, foe: t.slug, pos, flipped, atk: A, against: B, result: A > B ? 'win' : A < B ? 'lose' : 'tie' });
      const fell = (p, q) => { // an extra life is used up first
        const x = this.side[p].field[q], own = this.is(p, 'Arcade'), all = x.lives ?? 1, lives = this.side[p].style !== 'Arcade' ? 0 : own ? all : all - (x.spent ? 0 : 1); // without the deck's own spell only the lives from the signature card count
        if (this.has(x, 'hard') && x.held !== this.turn) { x.held = this.turn; out.push({ e: 'effect', p, z: q, slug: x.slug }); return; }
        if (!lives) {
          out.push(this.destroy(p, q, 'battle'));
          if (x.pos === 'def' && this.seals(p) && this.side[p].count) out.push({ e: 'count', p, now: --this.side[p].count, out: true });
          return;
        }
        x.lives = all - 1; if (own) { x.spent = true; x.plus = (x.plus ?? 0) + this.n(p); } out.push({ e: 'style', p, ...(own ? {} : { kind: 'sign' }) });
      };
      if (pos === 'atk') {
        if (A >= B) fell(d, target);
        if (A <= B) fell(a, z);
        if (A !== B) out.push(...blow(A > B ? d : a, Math.abs(A - B)));
      } else if (A > B) {
        fell(d, target);
        if (this.is(a, 'Dino') || this.has(m, 'pierce')) out.push(...blow(d, A - B));
      } else if (A < B) out.push(...blow(a, B - A));
      const left = [this.side[a].field[z] === m ? m : null, this.side[d].field[target] === t ? t : null], loss = out.slice(from).some((q) => q.e === 'life' && q.p === d); // who still stands
      if (!left[1]) out.push(...this.fire('fall', d, t, target, left[0] ? z : undefined)); if (!left[0]) out.push(...this.fire('fall', a, m, z, left[1] ? target : undefined));
      if (left[0] && this.side[a].field[z] === m) { if (!left[1]) out.push(...this.fire('win', a, m, z)); if (loss) out.push(...this.fire('hurt', a, m, z)); }
      if (left[1] && !left[0] && this.side[d].field[target] === t) out.push(...this.fire('win', d, t, target));
      if (this.is(d, 'Candy') && left[0] && this.winner === null) { left[0].stuck = 2; left[0].plus = (left[0].plus ?? 0) - this.n(d); out.push({ e: 'style', p: d }); }
      if (this.is(a, 'Candy') && left[1] && this.winner === null) { left[1].stuck = 1; left[1].plus = (left[1].plus ?? 0) - this.n(a); out.push({ e: 'style', p: a }); }
      if (this.is(a, 'Band') && left[0] && !left[1] && !m.again && this.winner === null) { m.again = true; if (pos === 'atk') m.attacked = false; m.plus = (m.plus ?? 0) + this.n(a); out.push({ e: 'style', p: a }); }
      if (this.winner === null) for (const x of out.slice(from).filter((q) => q.e === 'destroy' && q.why === 'battle')) out.push(...this.shoal(x.p));
    }
    if (m.twice && this.me.field[z] === m && this.winner === null) m.twice = m.attacked = false;
    return out;
  }
  shoal(p) {
    const s = this.side[p], i = this.is(p, 'Fish') && !s.called && this.free(p) !== undefined ? s.deck.map((c, k) => [c, k]).filter(([c]) => c.type === 'monster' && !this.tier(c)).sort((x, y) => this.info(x[0]).atk - this.info(y[0]).atk)[0]?.[1] ?? -1 : -1;
    if (i < 0) return [];
    s.called = true;
    const [c] = s.deck.splice(i, 1);
    return [{ e: 'style', p }, this.rise(p, c, 'def', 'deck')];
  }
  destroy(p, z, why) {
    const s = this.side[p], m = s.field[z];
    const to = m.of ?? p; s.field[z] = null; this.side[to].grave.push({ type: 'monster', slug: m.slug, id: m.id });
    return { e: 'destroy', p, z, slug: m.slug, why, ...(to === p ? {} : { to }) }; // to: whose graveyard, if it is not the one of this side
  }
  gain(p, n) {
    const s = this.side[p];
    s.life += n;
    return [{ e: 'life', p, by: n, now: s.life }, ...(this.is(p, 'Garden') ? this.hurt(1 - p, n) : [])];
  }
  hurt(p, n) {
    const s = this.side[p];
    s.life = Math.max(0, s.life - n);
    const out = [{ e: 'life', p, by: -n, now: s.life }];
    if (!s.life) out.push(...this.end(1 - p, 'life'));
    return out;
  }
}

// ---- the rival: plays one step at a time, so that the screen can show each. Returns null when its turn is over.
// When to play the signature card: s is what the rival sees of the table (see think). Returns the zone it is meant for, or true.
const WHEN = {
  Dragon: (d, s) => d.me.summoned && !d.me.more && d.me.hand.some((c) => c.type === 'monster' && s.worthy(c)),
  Magician: (d, s) => { const k = d.me.count, n = STYLES.Magician.sign.n; return k * n >= d.foe.life || (k >= 5 && !s.spells) || (k >= 3 && !s.own.length && !s.spells); },
  Fish: (d, s) => (s.wall >= 2000 && (d.tier(d.foe.field[d.top(s.q)]) > 0 || s.wall > s.best)) || (s.seen.length === 1 && d.canBattle() && !d.me.hushed && s.own.filter((x) => d.canAttack(x.z)).length > 1), // or the last one in the way of many
  Tech: (d, s) => s.own.filter((x) => !x.m.hidden && (x.m.pos === 'atk' || d.canTurn(x.z))).at(-1)?.z,
  Sports: (d, s) => { const o = d.aims({ kind: 'sign' }).map((z) => ({ z, up: d.info(d.me.deck[d.bench(d.me.field[z], 1)]).atk - d.atk(s.p, d.me.field[z]) + d.bonus(d.me) })).sort((a, b) => b.up - a.up)[0]; return o.up > 0 ? o.z : null; },
  Myth: () => true,
  Undead: (d) => d.side.some((x) => x.grave.some((c) => c.type === 'monster' && d.info(c).atk >= 2300)),
  Garden: (d, s) => (s.own.length + s.seen.length) * STYLES.Garden.sign.n >= Math.min(d.foe.life, 4 * STYLES.Garden.sign.n) || (d.me.life < 3000 && s.seen.length > 1),
  Dino: (d, s) => { const o = s.own.at(-1); return o && d.canAttack(o.z) && (!s.seen.length || s.seen.some((m) => m.hidden || d.power(s.q, m) < d.strike(s.p, o.m))) ? o.z : null; },
  Shadow: () => true,
  Candy: (d, s) => s.seen.length > 1 || s.wall >= s.best,
  Clockwork: (d, s) => s.own.length > 0,
  Arcade: (d, s) => s.own.filter((x) => !x.m.hidden && x.m.pos === 'atk').at(-1)?.z ?? null,
  Racer: (d, s) => s.own.filter((x) => d.canAttack(x.z)).at(-1)?.z ?? null,
  Band: (d, s) => { // when it wins a battle that would be lost, or many or free attackers profit
    const go = d.canBattle() && !d.me.hushed ? s.own.filter((x) => d.canAttack(x.z) || (x.m.pos === 'def' && d.canTurn(x.z))) : [], by = STYLES.Band.sign.n * s.own.length;
    return go.length > 0 && s.best + by > s.wall && (!s.seen.length || s.best <= s.wall || s.own.length > 1);
  },
  Western: (d, s) => s.wall >= 2000 && d.me.life > 2500,
};
// An attack that wins, or the first of several that do with nobody in the way. Set cards may still spoil it.
function deadly(d) {
  if (!d.canBattle() || d.me.hushed) return null;
  const p = d.player, q = 1 - p, life = d.foe.life, ready = d.me.field.map((m, z) => z).filter((z) => d.canAttack(z)), hit = (z) => d.strike(p, d.me.field[z]), free = ready.filter((z) => d.direct(z));
  if (free.reduce((a, z) => a + hit(z), 0) >= life) return () => d.attack(free[0]);
  for (const z of ready) for (const [t, m] of d.foe.field.entries()) if (m && !m.hidden && (m.pos === 'atk' || d.is(p, 'Dino') || d.has(d.me.field[z], 'pierce')) && hit(z) - d.power(q, m) >= life) return () => d.attack(z, t);
  return null;
}
// How the computer answers: { when, z, t, may } as in moment(). It opens a card when that saves something worth it.
export function reply(d, { p, when, z, t, may }) {
  const s = d.side[p], a = 1 - p, m = d.side[a].field[z], A = d.strike(a, m), at = (kind) => may.find((i) => s.back[i].kind === kind) ?? null;
  if (when === 'summon') return A >= 1800 || d.tier(m) || !s.field.some((x) => x && !x.hidden && d.power(p, x) >= A) ? at('pit') : null;
  const x = t === null ? null : s.field[t], B = x ? d.power(p, x) : 0, open = !!x && !x.hidden, falls = !!x && (open ? A >= B : true), loss = x && !(open && x.pos === 'atk') ? 0 : Math.max(0, A - B);
  if (open && x.pos === 'atk' && A >= B && B + SPELLS.equip.n >= A && at('equip') !== null) return at('equip');
  const dear = falls && (d.atk(p, x) >= 1800 || d.tier(x) > 0 || (d.seals(p) && x.pos === 'def')); // more than a small one is at stake
  if (at('mirror') !== null && (A >= 1700 || loss >= 1000 || loss >= s.life || dear)) return at('mirror');
  return dear || loss >= 1500 || loss >= s.life ? at('hush') : null;
}
// What a rival may know besides monsters and its deck's power, in the order in which a tour teaches it: every new one knows one more.
export const TRICKS = ['field', 'burn', 'equip', 'sign', 'fuse', 'mend', 'smite', 'draw', 'mirror', 'gale', 'pit', 'revive', 'hush', 'set'];
export function think(d, tricks = TRICKS.length) { // tricks: how many of them it knows
  const p = d.player, me = d.me, foe = d.foe, q = 1 - p, way = me.style;
  if (d.winner !== null) return null;
  const knows = (k) => { const i = TRICKS.indexOf(k); return i < tricks; };
  const top = (list, f) => list.reduce((a, b) => (a === null || f(b) > f(a) ? b : a), null);
  const seen = foe.field.filter(Boolean), wall = Math.max(0, ...seen.filter((m) => !m.hidden).map((m) => d.power(q, m))) - (d.is(p, 'Dino') ? d.n(p) : 0); // what an attack has to beat
  const plan = (after) => { // after: the battle is over, what is left goes to the table
    const holds = way === 'Myth', worth = (c) => (holds ? d.info(c).defense : d.info(c).atk); // what a monster is good for in this deck
    const own = me.field.map((m, z) => ({ m, z })).filter((x) => x.m).sort((a, b) => (holds ? d.def(p, a.m) - d.def(p, b.m) : d.atk(p, a.m) - d.atk(p, b.m)));
    const threat = Math.max(0, ...seen.filter((m) => !m.hidden).map((m) => d.atk(q, m))); // what may attack a new monster
    const best = Math.max(0, ...own.filter((x) => x.m.pos === 'atk' || d.canTurn(x.z)).map((x) => d.atk(p, x.m))), stand = own.filter((x) => x.m.pos === 'def').length;
    const lies = me.back.filter((b) => b && !b.up), slots = me.back.filter((b) => !b).length, has = (k) => (knows(k) ? [...me.hand, ...lies].find((c) => c.kind === k && d.canPlay(c)) : undefined), spells = me.hand.some((c) => c.type === 'spell' && c.kind !== 'sign' && !SPELLS[c.kind].trap && d.canPlay(c));
    if (has('way')) return () => d.play(has('way').id);
    // Give up the weakest monsters, only for something clearly stronger, and never the last walls or the last drain.
    const worthy = (c) => {
      const n = d.cost(c), give = own.slice(0, n), rest = own.length - n + 1;
      if (own.length < n || (!n && own.length === RULES.zones) || (n && holds && rest < 2)) return false;
      return !n || worth(c) > Math.max(...give.map((x) => worth(x.m) + (d.info(x.m).extra ? 500 : 0) + (x.m.plus ?? 0) + 500 * Math.max(0, (x.m.lives ?? 1) - 1)));
    };
    const s = { p, q, own, best, wall, seen, spells, worthy };
    if (has('sign') && way === 'Magician' && me.count * STYLES.Magician.sign.n >= foe.life) return () => d.play(has('sign').id);
    if (!me.ground && has('field') && (own.length || way === 'Magician')) return () => d.play(has('field').id);
    for (const k of ['mirror', 'pit', 'draw', 'gale']) if (has(k)) return () => d.play(has(k).id);
    if (has('revive') && me.grave.some((c) => c.type === 'monster' && d.info(c).atk >= 1700)) return () => d.play(has('revive').id);
    if (has('smite') && (wall >= 2000 || seen.length > 2 || foe.count > 2)) return () => d.play(has('smite').id);
    if (has('burn')) return () => d.play(has('burn').id);
    const hold = (k) => { const c = me.hand.find((x) => x.kind === k); return c && knows(k) && knows('set') && slots > 1 && !lies.some((x) => x.kind === k) ? () => d.set(c.id) : null; }; // kept for the rival's turn
    if (hold('hush')) return hold('hush');
    if (has('hush') && !lies.includes(has('hush')) && !foe.hushed && seen.some((m) => !m.hidden) && (me.life < 5000 || wall > best || way === 'Clockwork')) return () => d.play(has('hush').id);
    if (has('mend') && (me.life < 7000 || way === 'Garden')) return () => d.play(has('mend').id);
    if (d.is(p, 'Magician') && me.ground && has('field')) return () => d.play(has('field').id); // one more rune
    const kill = deadly(d); if (kill) return kill; // the win lies on the table: nothing is given up or turned first
    // Two that cannot get through alone become one that can: the weakest pair that fits.
    const fused = after || !knows('fuse') ? null : me.extra.filter((c) => d.canFuse(c)).sort((a, b) => d.info(b).atk - d.info(a).atk)[0];
    const F = fused ? d.info(fused).atk + d.bonus(me) : 0;
    if (fused && F > wall && F > best + 300 && (wall + 300 >= best || threat + 200 >= best || own.length > 2)) {
      const l = d.partners(fused), pairs = l.flatMap((a) => d.partners(fused, [a]).filter((b) => a < b).map((b) => [a, b])), sum = ([a, b]) => worth(me.field[a]) + worth(me.field[b]) + (me.field[a].plus ?? 0) + (me.field[b].plus ?? 0), two = pairs.sort((a, b) => sum(a) - sum(b))[0];
      return () => d.fuse(fused.id, two);
    }
    // A set monster turns over when that strikes something: the ambush deck's own, or one with an effect for it.
    const strikes = way === 'Shadow' && d.top(q, d.n(p)) >= 0, trick = (slug) => { const f = EFFECTS[slug]; return f?.when === 'flip' && (f.deed === 'kill' ? d.top(q, f.n) >= 0 : f.deed === 'return' ? seen.length > 0 : true); };
    const pick = () => {
      const can = me.hand.filter((c) => d.canSummon(c) && worthy(c)), free = can.filter((c) => !d.cost(c));
      // Holding a two-tribute monster with one body on the field: bring a second body first, then the giant.
      const giant = me.hand.some((c) => c.type === 'monster' && d.cost(c) === 2);
      return top(giant && own.length === 1 && free.length && best >= wall ? free : can, worth);
    };
    const c = pick();
    if (c) {
      const i = d.info(c), n = d.cost(c), arrives = i.atk + d.bonus(me) + (way === 'Racer' ? d.n(p) : 0) + (way === 'Magician' ? d.n(p) * me.count : 0), weak = arrives < wall;
      const hide = holds ? stand < 2 || weak || !seen.length : (way === 'Shadow' && !n) || EFFECTS[c.slug]?.when === 'flip' ? true : weak && (i.defense >= 1200 || way === 'Garden' || arrives < threat);
      return () => d.summon(c.id, { hidden: hide, tributes: own.slice(0, n).map((x) => x.z) });
    }
    const sign = () => {
      const c = has('sign'), z = c && WHEN[way](d, s), aims = c && d.aims(c);
      return c && (aims ? aims.includes(z) : z === true) ? () => d.play(c.id, aims ? z : undefined) : null;
    }, early = sign();
    if (early) return early;
    for (const { m, z } of own) {
      if (!d.canTurn(z)) continue;
      const strong = d.atk(p, m) >= wall;
      if (!after && m.pos === 'def' && ((strong && !me.hushed && (!holds || stand > 1)) || (m.hidden && (strikes || trick(m.slug))))) return () => d.turnTo(z);
      if (m.pos === 'atk' && ((!strong && d.def(p, m) > d.atk(p, m)) || (holds && !stand) || ((after || !d.canBattle()) && holds))) return () => d.turnTo(z);
    }
    if (has('equip')) {
      const t = top(own.filter((x) => !x.m.hidden && x.m.pos === 'atk'), (x) => d.atk(p, x.m));
      const turns = t && d.atk(p, t.m) <= wall && d.atk(p, t.m) + SPELLS.equip.n > wall; // it wins a battle now
      if (t && !turns && hold('equip')) return hold('equip');
      if (t && (turns || !lies.includes(has('equip')))) return () => d.play(has('equip').id, t.z);
    }
    const late = sign();
    if (late) return late;
    // With nothing set, a card that is of no use just now is laid down: the rival cannot know.
    const bluff = knows('set') && !lies.length && slots > 2 && me.hand.find((c) => c.type === 'spell' && c.kind !== 'way' && c.kind !== 'sign' && !d.canPlay(c));
    if (bluff) return () => d.set(bluff.id);
  };
  const first = d.phase === 'main' && plan(); if (first) return first;
  if (d.canBattle() && !me.hushed) {
    const kill = deadly(d); if (kill) return kill;
    const ready = me.field.map((m, z) => z).filter((z) => d.canAttack(z)).sort((a, b) => d.atk(p, me.field[a]) - d.atk(p, me.field[b]));
    const probe = foe.style === 'Myth' ? 1300 : d.is(q, 'Shadow') ? d.n(q) + 1 : 1700; // how strong a monster has to be to try a face-down one
    for (const z of ready) {
      const A = d.strike(p, me.field[z]);
      if (d.direct(z)) return () => d.attack(z);
      // Beat the strongest thing it can; probe face-down cards only with something solid.
      const t = top(foe.field.map((m, i) => ({ m, i })).filter((x) => x.m && (x.m.hidden ? A >= probe + (d.is(q, 'Myth') ? STYLES.Myth.n : 0) : d.power(q, x.m) < A)), (x) => (x.m.hidden ? 1 : d.power(q, x.m)));
      if (t) return () => d.attack(z, t.i);
    }
  }
  return (d.phase === 'battle' && plan(true)) || null;
}
