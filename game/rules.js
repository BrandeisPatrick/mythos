// The duel itself: early-style rules, no screen code. Every action returns a list of events for the screen to show.
export const RULES = {
  life: 8000, hand: 5, zones: 5, copies: 3,
  tributes: (level) => (level >= 7 ? 2 : level >= 5 ? 1 : 0),
  firstTurnBattle: false,
  rally: true, // a player who starts a turn with no monsters and at least 2000 less life than the rival draws one card more
};

// Spells and traps. The field spell takes its name from the deck. n: the number in the text.
export const SPELLS = {
  field: { kind: 'field', n: 500, name: 'Hallowed Ground', text: 'Your monsters gain 500 ATK and DEF.' },
  equip: { kind: 'equip', n: 700, name: 'Oathbound Blade', text: 'One of your face-up monsters gains 700 ATK.' },
  smite: { kind: 'smite', n: 1000, name: 'Star of Ruin', text: 'Pay 1000 life. Destroy the rival monster with the highest ATK.' },
  mend: { kind: 'mend', n: 1000, name: 'Sacred Spring', text: 'Gain 1000 life.' },
  burn: { kind: 'burn', n: 800, name: 'Rain of Cinders', text: 'Your rival loses 800 life.' },
  draw: { kind: 'draw', n: 2, name: 'Vault of Ages', text: 'Draw two cards.' },
  revive: { kind: 'revive', name: 'Dawn of the Fallen', text: 'Your strongest fallen monster returns in defence.' },
  hush: { kind: 'hush', name: 'Bell of Silence', text: 'Your rival cannot attack next turn.' },
  gale: { kind: 'gale', name: 'Sundering Gale', text: 'Destroy every card your rival has set behind the monsters.' },
  mirror: { kind: 'mirror', trap: true, name: 'Vengeful Mirror', text: 'Set it. The next monster that attacks you is destroyed.' },
  pit: { kind: 'pit', trap: true, n: 1500, name: 'Maw of the Deep', text: 'Set it. The next monster your rival summons with 1500 ATK or more is destroyed.' },
};

// Every deck plays its own way: one rule that is always on, and its own mix of small, middle and boss monsters and spells.
// n: the strength of the rule, as written in the text. tools/balance.mjs checks that all of them are fair.
export const STYLES = {
  Dragon: { way: 'Giants', name: 'Wyrmblood', text: 'Your monsters of level 7 and more need one tribute, not two.', mix: [13, 3, 4], spells: { field: 2, equip: 1, draw: 1, smite: 1, burn: 1, gale: 1, mirror: 1, pit: 1, mend: 1 } },
  Magician: { way: 'Spells', n: 300, name: 'Arcane Rite', text: 'Each spell you play gives your monsters 300 ATK. The first one each turn also draws a card.', mix: [11, 4, 3], spells: { field: 2, draw: 1, burn: 2, smite: 1, equip: 2, mend: 1, gale: 1, mirror: 1, pit: 1 } },
  Fish: { way: 'Swarm', name: 'Endless Tide', text: 'When one of your monsters falls in battle, a small one rises from your deck in defence. Once a turn.', mix: [15, 4, 1], spells: { field: 2, equip: 1, burn: 1, mend: 1, hush: 1, draw: 1, gale: 1, mirror: 1, pit: 1 } },
  Tech: { way: 'Growth', n: 300, name: 'Iron Ascent', text: 'Your monsters gain 300 ATK and DEF at the start of each of your turns.', mix: [12, 4, 4], spells: { field: 2, equip: 1, draw: 1, hush: 1, smite: 1, mirror: 1, pit: 1, gale: 1, burn: 1 } },
  Sports: { way: 'Team', n: 100, name: 'United Front', text: 'Each of your monsters gains 100 ATK for every ally beside it.', mix: [14, 4, 2], spells: { field: 2, equip: 1, draw: 1, burn: 1, mend: 1, hush: 1, gale: 1, mirror: 1, pit: 1 } },
  Myth: { way: 'Fortress', n: 500, name: 'Eternal Bulwark', text: 'Your defenders gain 500 DEF.', mix: [12, 4, 4], spells: { field: 2, mend: 1, mirror: 1, smite: 1, hush: 1, equip: 2, pit: 1, draw: 1 } },
  Undead: { way: 'Return', name: 'Restless Dead', text: 'If you start your turn with fewer than two monsters, a small fallen one rises in defence.', mix: [13, 4, 3], spells: { field: 1, revive: 1, equip: 1, mend: 1, burn: 2, draw: 1, gale: 1, mirror: 1, pit: 1 } },
  Garden: { way: 'Drain', n: 500, name: 'Blood Thorns', text: 'At the start of your turn each of your monsters drains 500 life from your rival.', mix: [12, 4, 4], spells: { field: 2, equip: 1, draw: 1, burn: 1, smite: 1, hush: 1, mirror: 2, pit: 1 } },
  Dino: { way: 'Force', name: 'Trample', text: 'Your attacks deal damage through defenders.', mix: [13, 4, 3], spells: { field: 2, equip: 2, gale: 2, smite: 1, draw: 1, revive: 1, mend: 1 } },
  Shadow: { way: 'Ambush', n: 700, name: 'Veiled Blade', text: 'Your set monsters gain 700 ATK and DEF when they turn over.', mix: [12, 4, 4], spells: { field: 1, mirror: 2, pit: 2, smite: 1, equip: 1, draw: 1, hush: 1, gale: 1 } },
  Candy: { way: 'Sticky', n: 400, name: 'Honeyed Chains', text: 'A monster that battles one of yours cannot attack on its next turn and loses 400 ATK.', mix: [12, 4, 4], spells: { field: 2, mend: 1, equip: 2, draw: 1, smite: 1, revive: 1, mirror: 1, pit: 1 } },
  Clockwork: { way: 'Patience', n: 600, name: 'Gathering Hour', text: 'When your turn ends, each of your monsters that did not attack gains 600 ATK.', mix: [12, 4, 4], spells: { field: 2, equip: 1, hush: 2, mend: 1, smite: 1, gale: 1, mirror: 1, pit: 1 } },
  Arcade: { way: 'Lives', name: 'Defy Death', text: 'Each of your monsters survives the first battle that would destroy it.', mix: [12, 4, 4], spells: { field: 2, equip: 2, draw: 1, mend: 1, burn: 1, gale: 1, mirror: 1, pit: 1 } },
  Racer: { way: 'Speed', n: 1200, name: 'First Blood', text: 'A monster gains 1200 ATK on the turn you summon it.', mix: [13, 4, 3], spells: { field: 2, equip: 2, gale: 1, draw: 1, burn: 1, smite: 1, revive: 1, mirror: 1 } },
  Band: { way: 'Combo', n: 400, name: 'Battle Hymn', text: 'A monster that destroys another in battle gains 400 ATK and may attack once more. Once a turn.', mix: [12, 4, 4], spells: { field: 2, equip: 3, draw: 1, smite: 1, gale: 1, mirror: 1, revive: 1 } },
  Western: { way: 'Luck', n: 1500, name: 'High Noon', text: 'Every attack of yours tosses a coin. Heads: 1500 ATK more for that battle.', mix: [12, 4, 4], spells: { field: 2, equip: 2, draw: 2, smite: 1, mirror: 2, pit: 1 } },
};
const PLAIN = { mix: [9, 3, 4], spells: { field: 2, equip: 2, smite: 1, mend: 1, burn: 1, mirror: 1 } };

// 30 cards in the mix of the deck's style (tools/balance.mjs checks that it is fair); every monster of a size turns up equally often.
export function buildDeck(monsters, style) {
  const { mix, spells } = STYLES[style] ?? PLAIN, by = [...monsters].sort((a, b) => a.level - b.level || (a.slug < b.slug ? -1 : 1)), out = [];
  mix.forEach((n, t) => {
    const tier = by.filter((m) => RULES.tributes(m.level) === t), pool = tier.length ? tier : by;
    for (let i = 0; i < n; i++) out.push({ type: 'monster', slug: pool[i % pool.length].slug });
  });
  for (const [k, n] of Object.entries(spells)) for (let i = 0; i < n; i++) out.push({ type: 'spell', kind: k });
  return out;
}

export function random(seed) { // small repeatable generator, so that a duel can be replayed in tests
  let s = seed >>> 0 || 1;
  return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

export class Duel {
  constructor(cards, deckA, deckB, seed = Date.now(), styles = []) {
    this.cards = Object.fromEntries(cards.map((c) => [c.slug, c]));
    const roll = random(seed); this.rolls = 0;
    this.rnd = () => { this.rolls++; return roll(); };
    this.ids = 0;
    this.side = [deckA, deckB].map((d, i) => ({
      style: styles[i] ?? null, life: RULES.life, deck: this.shuffle(d.map((c) => ({ ...c, id: ++this.ids }))), hand: [],
      field: Array(RULES.zones).fill(null), back: Array(RULES.zones).fill(null), ground: null, grave: [], summoned: false, hushed: false,
    }));
    this.turn = 0; this.player = 0; this.phase = 'main'; this.winner = null;
    for (const p of this.side) p.hand = p.deck.splice(0, RULES.hand);
  }

  shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  get me() { return this.side[this.player]; }
  get foe() { return this.side[1 - this.player]; }
  info(m) { return this.cards[m.slug]; }
  bonus(side) { return side.ground ? SPELLS.field.n : 0; }
  n(p) { return STYLES[this.side[p].style].n; }
  is(p, style) { return this.side[p].style === style; }
  atk(p, m) { return this.info(m).atk + (m.plus ?? 0) + (m.dash ?? 0) + this.bonus(this.side[p]) + (this.is(p, 'Sports') ? this.n(p) * Math.max(0, this.side[p].field.filter(Boolean).length - 1) : 0); }
  def(p, m) { return this.info(m).defense + (m.guard ?? 0) + this.bonus(this.side[p]) + (this.is(p, 'Myth') && m.pos === 'def' ? this.n(p) : 0); }
  power(p, m) { return m.pos === 'atk' ? this.atk(p, m) : this.def(p, m); }

  // ---- turn
  begin() {
    const p = this.me;
    this.turn++; this.phase = 'main'; p.summoned = false; this.called = this.studied = false;
    for (const m of p.field) if (m) { m.attacked = m.again = false; m.turned = false; }
    if (this.turn === 1) return this.upkeep(); // whoever starts does not draw: that makes up for the first move
    if (!p.deck.length) return this.end(1 - this.player, 'deck');
    const card = p.deck.shift();
    p.hand.push(card);
    const out = [{ e: 'draw', p: this.player, card }];
    if (RULES.rally && p.deck.length && !p.field.some(Boolean) && p.life + 2000 <= this.foe.life) { const c = p.deck.shift(); p.hand.push(c); out.push({ e: 'draw', p: this.player, card: c }); }
    return [...out, ...this.upkeep()];
  }
  // What the deck's own rule does at the start of the turn.
  upkeep() {
    const n = this.player, p = this.me, own = p.field.filter(Boolean);
    if (p.style === 'Tech' && own.length) {
      for (const m of own) { m.plus = (m.plus ?? 0) + this.n(n); m.guard = (m.guard ?? 0) + this.n(n); }
      return [{ e: 'style', p: n }, { e: 'boost', p: n, by: this.n(n) }];
    }
    if (p.style === 'Garden' && own.length) {
      const k = this.n(n) * own.length;
      p.life += k;
      return [{ e: 'style', p: n }, { e: 'life', p: n, by: k, now: p.life }, ...this.hurt(1 - n, k)];
    }
    if (p.style === 'Undead' && own.length < 2) {
      const i = p.grave.reduce((b, c, q) => (c.type === 'monster' && !RULES.tributes(this.info(c).level) && (b < 0 || this.info(c).defense > this.info(p.grave[b]).defense) ? q : b), -1);
      if (i >= 0) { const [c] = p.grave.splice(i, 1); return [{ e: 'style', p: n }, this.rise(n, c.slug, c.id, 'def', 'grave')]; }
    }
    return [];
  }
  finish() {
    if (this.winner !== null) return [];
    const p = this.player, own = this.me.field.filter(Boolean), out = [], idle = own.filter((m) => !m.attacked && !m.hidden);
    if (this.is(p, 'Clockwork') && idle.length) { for (const m of idle) m.plus = (m.plus ?? 0) + this.n(p); out.push({ e: 'style', p }, { e: 'boost', p, by: this.n(p) }); }
    for (const m of own) { m.dash = 0; if (m.stuck) m.stuck--; }
    this.me.hushed = false;
    this.player = 1 - p;
    return [...out, { e: 'turn', p: this.player }, ...this.begin()];
  }
  canBattle() { return RULES.firstTurnBattle || this.turn > 1; }
  end(w, why) { this.winner = w; return [{ e: 'win', p: w, why }]; }
  free(p) { return [2, 1, 3, 0, 4].find((q) => !this.side[p].field[q]); }
  // How many of your monsters it costs to bring this one.
  cost(card, p = this.player) { const n = RULES.tributes(this.info(card).level); return n === 2 && this.is(p, 'Dragon') ? 1 : n; }
  // A monster comes from the deck or the graveyard without a summon.
  rise(p, slug, id, pos, from) {
    const z = this.free(p);
    this.side[p].field[z] = { id, slug, pos, hidden: false, attacked: false, turned: true, plus: 0, guard: 0 };
    return { e: 'rise', p, z, slug, from };
  }
  reveal(p, m) {
    if (!m.hidden) return;
    m.hidden = false;
    if (this.is(p, 'Shadow')) { m.plus = (m.plus ?? 0) + this.n(p); m.guard = (m.guard ?? 0) + this.n(p); }
  }
  need(ok, why) { if (!ok) throw new Error(why); }

  // ---- the same duel on two screens: plain data in, and a short sum of the whole state to compare
  // One move of the player whose turn it is: { a: 'summon', id, hidden, tributes } | { a: 'play', id, z } | { a: 'attack', z, t }
  // | { a: 'turn', z } | { a: 'finish' }. With p, the move is refused unless it is that player's turn. A bad move throws and changes nothing.
  do({ a, p, id, z, t, hidden, tributes } = {}) {
    const zone = (q) => Number.isInteger(q) && q >= 0 && q < RULES.zones;
    this.need(this.winner === null, 'The duel is over.');
    this.need(p === undefined || p === this.player, 'It is not your turn.');
    if (a === 'summon') { const g = tributes ?? []; this.need(Array.isArray(g) && g.every(zone), 'There is no such zone.'); return this.summon(id, { hidden: hidden === true, tributes: g }); }
    if (a === 'play') { this.need(z === undefined || z === null || zone(z), 'There is no such zone.'); return this.play(id, z ?? undefined); }
    if (a === 'attack') { this.need(zone(z) && (t === undefined || t === null || zone(t)), 'There is no such zone.'); return this.attack(z, t ?? null); }
    if (a === 'turn') { this.need(zone(z), 'There is no such zone.'); return this.turnTo(z); }
    this.need(a === 'finish', 'Unknown move.');
    return this.finish();
  }
  check() {
    const s = JSON.stringify([this.turn, this.player, this.phase, this.winner, !!this.called, !!this.studied, this.rolls, this.side]);
    let h = 0x811c9dc5, g = 0x9e3779b9;
    for (let i = 0; i < s.length; i++) { h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0; g = Math.imul(g ^ h, 0x85ebca6b) >>> 0; }
    return (h * 0x100000 + (g >>> 12)).toString(36);
  }

  // ---- main phase
  canSummon(card) {
    if (card.type !== 'monster' || this.me.summoned || this.phase !== 'main') return false;
    const cost = this.cost(card), have = this.me.field.filter(Boolean).length;
    return cost ? have >= cost : have < RULES.zones;
  }
  // hidden: set face-down in defence. tributes: zones of your own monsters to give up.
  summon(id, { hidden = false, tributes = [], zone } = {}) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), card = p.hand[i];
    this.need(card && this.canSummon(card), 'You cannot summon that now.');
    const cost = this.cost(card), pick = [...new Set(tributes)];
    this.need(pick.length === cost && pick.every((z) => p.field[z]), `Choose ${cost} of your monsters to give up.`);
    const out = pick.map((z) => this.destroy(this.player, z, 'tribute'));
    const z = zone ?? this.free(this.player);
    this.need(z !== undefined && !p.field[z], 'That zone is taken.');
    p.hand.splice(i, 1); p.summoned = true;
    p.field[z] = { id: card.id, slug: card.slug, pos: hidden ? 'def' : 'atk', hidden, attacked: false, turned: true, plus: 0, guard: 0, dash: !hidden && this.is(this.player, 'Racer') ? this.n(this.player) : 0 };
    out.push({ e: 'summon', p: this.player, z, hidden, slug: card.slug });
    if (!hidden && this.atk(this.player, p.field[z]) >= SPELLS.pit.n) { const s = this.spring('pit'); if (s) out.push(s, this.destroy(this.player, z, 'trap')); }
    return out;
  }
  // The rival's set trap goes off, if there is one of this kind.
  spring(kind) {
    const p = 1 - this.player, f = this.side[p], z = f.back.findIndex((b) => b?.kind === kind);
    if (z < 0) return null;
    f.grave.push(f.back[z]); f.back[z] = null;
    return { e: 'snare', p, z, kind };
  }
  // Switch between attack and defence once a turn, not on the turn it arrived and not after attacking.
  canTurn(z) { const m = this.me.field[z]; return !!m && this.phase === 'main' && !m.turned && !m.attacked; }
  turnTo(z) {
    this.need(this.canTurn(z), 'That monster cannot change position now.');
    const m = this.me.field[z];
    m.pos = m.pos === 'atk' ? 'def' : 'atk'; this.reveal(this.player, m); m.turned = true;
    return [{ e: 'position', p: this.player, z, pos: m.pos }];
  }
  canPlay(card) {
    if (card.type !== 'spell' || this.phase !== 'main') return false;
    if (card.kind === 'equip') return this.me.field.some((m) => m && !m.hidden);
    if (card.kind === 'smite') return this.foe.field.some(Boolean) && this.me.life > SPELLS.smite.n;
    if (SPELLS[card.kind].trap) return this.me.back.some((b) => !b);
    if (card.kind === 'draw') return this.me.deck.length >= 2;
    if (card.kind === 'gale') return this.foe.back.some(Boolean);
    if (card.kind === 'revive') return this.free(this.player) !== undefined && this.me.grave.some((c) => c.type === 'monster');
    return true;
  }
  play(id, target) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), card = p.hand[i];
    this.need(card && this.canPlay(card), 'You cannot play that now.');
    if (card.kind === 'equip') this.need(p.field[target] && !p.field[target].hidden, 'Choose one of your face-up monsters.');
    p.hand.splice(i, 1);
    const out = [{ e: 'spell', p: this.player, kind: card.kind, z: target }];
    if (SPELLS[card.kind].trap) { const z = p.back.indexOf(null); p.back[z] = card; return [{ e: 'set', p: this.player, z }]; }
    if (p.style === 'Magician' && p.field.some(Boolean)) {
      for (const m of p.field) if (m) m.plus = (m.plus ?? 0) + this.n(this.player);
      out.push({ e: 'boost', p: this.player, by: this.n(this.player) });
    }
    if (p.style === 'Magician' && p.deck.length > 1 && !this.studied) {
      this.studied = true;
      const c = p.deck.shift();
      p.hand.push(c); out.push({ e: 'draw', p: this.player, card: c });
    }
    if (card.kind === 'field') { if (p.ground) p.grave.push(p.ground); p.ground = card; return out; }
    if (card.kind === 'revive') {
      const j = p.grave.reduce((b, c, q) => (c.type === 'monster' && (b < 0 || this.info(c).atk > this.info(p.grave[b]).atk) ? q : b), -1), [c] = p.grave.splice(j, 1);
      out.push(this.rise(this.player, c.slug, c.id, 'def', 'grave'));
    }
    p.grave.push(card);
    if (card.kind === 'draw') for (const c of p.deck.splice(0, 2)) { p.hand.push(c); out.push({ e: 'draw', p: this.player, card: c }); }
    if (card.kind === 'hush') { this.foe.hushed = true; out.push({ e: 'hush', p: 1 - this.player }); }
    if (card.kind === 'gale') { const f = this.foe; f.grave.push(...f.back.filter(Boolean)); f.back.fill(null); out.push({ e: 'gale', p: 1 - this.player }); }
    if (card.kind === 'equip') p.field[target].plus = (p.field[target].plus ?? 0) + SPELLS.equip.n;
    if (card.kind === 'mend') { p.life += SPELLS.mend.n; out.push({ e: 'life', p: this.player, by: SPELLS.mend.n, now: p.life }); }
    if (card.kind === 'burn') out.push(...this.hurt(1 - this.player, SPELLS.burn.n));
    if (card.kind === 'smite') {
      const f = this.foe.field, z = f.reduce((b, m, q) => (m && (b < 0 || this.atk(1 - this.player, m) > this.atk(1 - this.player, f[b])) ? q : b), -1);
      out.push(...this.hurt(this.player, SPELLS.smite.n), this.destroy(1 - this.player, z, 'spell'));
    }
    return out;
  }

  // ---- battle
  canAttack(z) { const m = this.me.field[z]; return !!m && this.canBattle() && !this.me.hushed && m.pos === 'atk' && !m.attacked && !m.stuck && this.winner === null; }
  attack(z, target = null) {
    this.need(this.canAttack(z), 'That monster cannot attack now.');
    const a = this.player, d = 1 - a, m = this.me.field[z], open = !this.foe.field.some(Boolean);
    this.need(target === null ? open : this.foe.field[target], target === null ? 'A monster is in the way.' : 'There is no monster there.');
    this.phase = 'battle'; m.attacked = true;
    const s = this.spring('mirror');
    if (s) return [{ ...s, attacker: { p: a, z, slug: m.slug } }, this.destroy(a, z, 'trap')];
    const coin = this.is(a, 'Western') ? [{ e: 'coin', p: a, heads: this.rnd() < 0.5 }] : [];
    const A = this.atk(a, m) + (coin[0]?.heads ? this.n(a) : 0);
    if (target === null) return [...coin, { e: 'battle', p: a, z, slug: m.slug, direct: true, atk: A, loss: A }, ...this.hurt(d, A)];
    const t = this.foe.field[target], flipped = t.hidden, pos = t.pos;
    this.reveal(d, t);
    const B = this.power(d, t);
    const ev = { e: 'battle', p: a, z, target, slug: m.slug, foe: t.slug, pos, flipped, atk: A, against: B, result: A > B ? 'win' : A < B ? 'lose' : 'tie' };
    const out = [...coin, ev], fell = (p, q) => { // an extra life is used up first
      const x = this.side[p].field[q];
      if (this.is(p, 'Arcade') && !x.saved) { x.saved = true; out.push({ e: 'style', p }); } else out.push(this.destroy(p, q, 'battle'));
    };
    if (pos === 'atk') {
      if (A >= B) fell(d, target);
      if (A <= B) fell(a, z);
      if (A !== B) out.push(...this.hurt(A > B ? d : a, Math.abs(A - B)));
    } else if (A > B) {
      fell(d, target);
      if (this.is(a, 'Dino')) out.push(...this.hurt(d, A - B));
    }
    else if (A < B) out.push(...this.hurt(a, B - A));
    const left = [this.side[a].field[z], this.side[d].field[target]]; // who still stands
    if (this.is(d, 'Candy') && left[0]) { left[0].stuck = 2; left[0].plus = (left[0].plus ?? 0) - this.n(d); out.push({ e: 'style', p: d }); }
    if (this.is(a, 'Candy') && left[1]) { left[1].stuck = 1; left[1].plus = (left[1].plus ?? 0) - this.n(a); out.push({ e: 'style', p: a }); }
    if (this.is(a, 'Band') && left[0] && !left[1] && !m.again && this.winner === null) { m.again = true; m.attacked = false; m.plus = (m.plus ?? 0) + this.n(a); out.push({ e: 'style', p: a }); }
    if (this.winner === null) for (const x of out.filter((q) => q.e === 'destroy')) out.push(...this.shoal(x.p));
    return out;
  }
  shoal(p) {
    const s = this.side[p], i = s.style === 'Fish' && !this.called && this.free(p) !== undefined ? s.deck.findIndex((c) => c.type === 'monster' && !RULES.tributes(this.info(c).level)) : -1;
    if (i < 0) return [];
    this.called = true;
    const [c] = s.deck.splice(i, 1);
    return [{ e: 'style', p }, this.rise(p, c.slug, c.id, 'def', 'deck')];
  }
  destroy(p, z, why) {
    const s = this.side[p], m = s.field[z];
    s.field[z] = null; s.grave.push({ type: 'monster', slug: m.slug, id: m.id });
    return { e: 'destroy', p, z, slug: m.slug, why };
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
export function think(d) {
  const p = d.player, me = d.me, foe = d.foe, q = 1 - p;
  if (d.winner !== null) return null;
  const seen = foe.field.filter(Boolean), wall = Math.max(0, ...seen.filter((m) => !m.hidden).map((m) => d.power(q, m)));
  const best = (list, f) => list.reduce((a, b) => (a === null || f(b) > f(a) ? b : a), null);
  if (d.phase === 'main') {
    const has = (k) => me.hand.find((c) => c.kind === k && d.canPlay(c));
    if (!me.ground && has('field') && me.field.some(Boolean)) return () => d.play(has('field').id);
    for (const k of ['mirror', 'pit', 'draw', 'gale']) if (has(k)) return () => d.play(has(k).id);
    if (has('revive') && me.grave.some((c) => c.type === 'monster' && d.info(c).atk >= 1700)) return () => d.play(has('revive').id);
    if (has('smite') && (wall >= 2000 || seen.length > 2)) return () => d.play(has('smite').id);
    if (has('burn')) return () => d.play(has('burn').id);
    if (has('hush') && seen.some((m) => !m.hidden) && (me.life < 5000 || wall > Math.max(0, ...me.field.filter(Boolean).map((m) => d.atk(p, m))))) return () => d.play(has('hush').id);
    if (has('mend') && me.life < 7000) return () => d.play(has('mend').id);
    // Give up the weakest monsters, and only for something clearly stronger.
    const own = me.field.map((m, z) => ({ m, z })).filter((x) => x.m).sort((a, b) => d.atk(p, a.m) - d.atk(p, b.m));
    const worth = me.hand.filter((c) => d.canSummon(c)).filter((c) => {
      const cost = own.slice(0, d.cost(c));
      return !cost.length || d.info(c).atk > Math.max(...cost.map((x) => d.info(x.m).atk));
    });
    // Holding a two-tribute monster with one body on the field: bring a second body first, then the giant.
    const giant = me.hand.some((c) => c.type === 'monster' && d.cost(c) === 2), free = worth.filter((c) => !d.cost(c));
    const pick = best(giant && own.length === 1 && free.length && d.atk(p, own[0].m) >= wall ? free : worth, (c) => d.info(c).atk);
    if (pick) {
      const i = d.info(pick), weak = i.atk + d.bonus(me) < wall;
      const hide = (weak && (i.defense >= 1200 || me.style === 'Myth' || me.style === 'Garden')) || (me.style === 'Shadow' && !d.cost(pick) && (weak || d.turn === 1));
      return () => d.summon(pick.id, { hidden: hide, tributes: own.slice(0, d.cost(pick)).map((x) => x.z) });
    }
    if (has('equip')) {
      const t = best(own.filter((x) => !x.m.hidden && x.m.pos === 'atk'), (x) => d.atk(p, x.m));
      if (t) return () => d.play(has('equip').id, t.z);
    }
    for (const { m, z } of own) {
      if (!d.canTurn(z)) continue;
      const strong = d.atk(p, m) + (m.hidden && me.style === 'Shadow' ? d.n(p) : 0) >= wall;
      if (m.pos === 'def' && strong) return () => d.turnTo(z);
      if (m.pos === 'atk' && !strong && d.def(p, m) > d.atk(p, m)) return () => d.turnTo(z);
    }
  }
  if (d.canBattle() && !me.hushed) {
    const ready = me.field.map((m, z) => z).filter((z) => d.canAttack(z)).sort((a, b) => d.atk(p, me.field[a]) - d.atk(p, me.field[b]));
    for (const z of ready) {
      const A = d.atk(p, me.field[z]);
      if (!seen.length) return () => d.attack(z);
      // Beat the strongest thing it can; probe face-down cards only with something solid.
      const t = best(foe.field.map((m, i) => ({ m, i })).filter((x) => x.m && (x.m.hidden ? A >= 1700 : d.power(q, x.m) < A)), (x) => (x.m.hidden ? 1 : d.power(q, x.m)));
      if (t) return () => d.attack(z, t.i);
    }
  }
  return null;
}
