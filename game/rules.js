// The duel itself: early-style rules, no screen code. Every action returns a list of events for the screen to show.
export const RULES = {
  life: 8000, hand: 5, zones: 5, copies: 3,
  tributes: (level) => (level >= 7 ? 2 : level >= 5 ? 1 : 0),
  firstTurnBattle: false,
};

// Plain spells and one trap, the same for every deck. The field spell takes its name from the deck.
export const SPELLS = {
  field: { kind: 'field', name: 'Home Ground', text: 'Your monsters gain 500 ATK and DEF.' },
  equip: { kind: 'equip', name: 'Oathbound Blade', text: 'One of your monsters gains 700 ATK.' },
  smite: { kind: 'smite', name: 'Falling Star', text: 'Destroy the rival monster with the highest ATK.' },
  mend: { kind: 'mend', name: 'Healing Spring', text: 'Gain 1000 life.' },
  burn: { kind: 'burn', name: 'Ember Rain', text: 'Your rival loses 800 life.' },
  mirror: { kind: 'mirror', trap: true, name: 'Mirror Snare', text: 'Set it. The next attack on you destroys the attacker.' },
};
const SPELL_COUNT = { field: 2, equip: 2, smite: 1, mend: 1, burn: 1, mirror: 1 };

// 9 small, 3 middle, 4 boss, 8 spells: 24 cards. Tried against other mixes: bosses turn up in most duels and the length stays about 11 turns.
export function buildDeck(monsters) {
  const by = [...monsters].sort((a, b) => a.level - b.level), out = [];
  const tier = (t) => by.filter((m) => RULES.tributes(m.level) === t);
  for (const [t, n] of [[0, 9], [1, 3], [2, 4]]) {
    const pool = tier(t).length ? tier(t) : by;
    for (let i = 0; i < n; i++) out.push({ type: 'monster', slug: pool[i % pool.length].slug });
  }
  for (const [k, n] of Object.entries(SPELL_COUNT)) for (let i = 0; i < n; i++) out.push({ type: 'spell', kind: k });
  return out;
}

export function random(seed) { // small repeatable generator, so that a duel can be replayed in tests
  let s = seed >>> 0 || 1;
  return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

export class Duel {
  constructor(cards, deckA, deckB, seed = Date.now()) {
    this.cards = Object.fromEntries(cards.map((c) => [c.slug, c]));
    this.rnd = random(seed);
    this.ids = 0;
    this.side = [deckA, deckB].map((d) => ({
      life: RULES.life, deck: this.shuffle(d.map((c) => ({ ...c, id: ++this.ids }))), hand: [],
      field: Array(RULES.zones).fill(null), back: Array(RULES.zones).fill(null), ground: null, grave: [], summoned: false,
    }));
    this.turn = 0; this.player = 0; this.phase = 'main'; this.winner = null;
    for (const p of this.side) p.hand = p.deck.splice(0, RULES.hand);
  }

  shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  get me() { return this.side[this.player]; }
  get foe() { return this.side[1 - this.player]; }
  info(m) { return this.cards[m.slug]; }
  bonus(side) { return side.ground ? 500 : 0; }
  atk(p, m) { return this.info(m).atk + (m.plus ?? 0) + this.bonus(this.side[p]); }
  def(p, m) { return this.info(m).defense + this.bonus(this.side[p]); }
  power(p, m) { return m.pos === 'atk' ? this.atk(p, m) : this.def(p, m); }

  // ---- turn
  begin() {
    const p = this.me;
    this.turn++; this.phase = 'main'; p.summoned = false;
    for (const m of p.field) if (m) { m.attacked = false; m.turned = false; }
    if (!p.deck.length) return this.end(1 - this.player, 'deck');
    const card = p.deck.shift();
    p.hand.push(card);
    return [{ e: 'draw', p: this.player, card }];
  }
  finish() {
    if (this.winner !== null) return [];
    this.player = 1 - this.player;
    return [{ e: 'turn', p: this.player }, ...this.begin()];
  }
  canBattle() { return RULES.firstTurnBattle || this.turn > 1; }
  end(w, why) { this.winner = w; return [{ e: 'win', p: w, why }]; }
  need(ok, why) { if (!ok) throw new Error(why); }

  // ---- main phase
  canSummon(card) {
    if (card.type !== 'monster' || this.me.summoned || this.phase !== 'main') return false;
    const cost = RULES.tributes(this.info(card).level), have = this.me.field.filter(Boolean).length;
    return cost ? have >= cost : have < RULES.zones;
  }
  // hidden: set face-down in defence. tributes: zones of your own monsters to give up.
  summon(id, { hidden = false, tributes = [], zone } = {}) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), card = p.hand[i];
    this.need(card && this.canSummon(card), 'You cannot summon that now.');
    const cost = RULES.tributes(this.info(card).level), pick = [...new Set(tributes)];
    this.need(pick.length === cost && pick.every((z) => p.field[z]), `Choose ${cost} of your monsters to give up.`);
    const out = pick.map((z) => this.destroy(this.player, z, 'tribute'));
    const z = zone ?? [2, 1, 3, 0, 4].find((q) => !p.field[q]);
    this.need(z !== undefined && !p.field[z], 'That zone is taken.');
    p.hand.splice(i, 1); p.summoned = true;
    p.field[z] = { id: card.id, slug: card.slug, pos: hidden ? 'def' : 'atk', hidden, attacked: false, turned: true, plus: 0 };
    return [...out, { e: 'summon', p: this.player, z, hidden, slug: card.slug }];
  }
  // Switch between attack and defence once a turn, not on the turn it arrived and not after attacking.
  canTurn(z) { const m = this.me.field[z]; return !!m && this.phase === 'main' && !m.turned && !m.attacked; }
  turnTo(z) {
    this.need(this.canTurn(z), 'That monster cannot change position now.');
    const m = this.me.field[z];
    m.pos = m.pos === 'atk' ? 'def' : 'atk'; m.hidden = false; m.turned = true;
    return [{ e: 'position', p: this.player, z, pos: m.pos }];
  }
  canPlay(card) {
    if (card.type !== 'spell' || this.phase !== 'main') return false;
    if (card.kind === 'equip') return this.me.field.some((m) => m && !m.hidden);
    if (card.kind === 'smite') return this.foe.field.some(Boolean);
    if (card.kind === 'mirror') return this.me.back.some((b) => !b);
    return true;
  }
  play(id, target) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), card = p.hand[i];
    this.need(card && this.canPlay(card), 'You cannot play that now.');
    if (card.kind === 'equip') this.need(p.field[target] && !p.field[target].hidden, 'Choose one of your face-up monsters.');
    p.hand.splice(i, 1);
    const out = [{ e: 'spell', p: this.player, kind: card.kind, z: target }];
    if (card.kind === 'mirror') { const z = p.back.indexOf(null); p.back[z] = card; return [{ e: 'set', p: this.player, z }]; }
    if (card.kind === 'field') { if (p.ground) p.grave.push(p.ground); p.ground = card; return out; }
    p.grave.push(card);
    if (card.kind === 'equip') p.field[target].plus += 700;
    if (card.kind === 'mend') { p.life += 1000; out.push({ e: 'life', p: this.player, by: 1000, now: p.life }); }
    if (card.kind === 'burn') out.push(...this.hurt(1 - this.player, 800));
    if (card.kind === 'smite') {
      const f = this.foe.field, z = f.reduce((b, m, q) => (m && (b < 0 || this.atk(1 - this.player, m) > this.atk(1 - this.player, f[b])) ? q : b), -1);
      out.push(this.destroy(1 - this.player, z, 'spell'));
    }
    return out;
  }

  // ---- battle
  canAttack(z) { const m = this.me.field[z]; return !!m && this.canBattle() && m.pos === 'atk' && !m.attacked && this.winner === null; }
  attack(z, target = null) {
    this.need(this.canAttack(z), 'That monster cannot attack now.');
    const a = this.player, d = 1 - a, m = this.me.field[z], open = !this.foe.field.some(Boolean);
    this.need(target === null ? open : this.foe.field[target], target === null ? 'A monster is in the way.' : 'There is no monster there.');
    this.phase = 'battle'; m.attacked = true;
    const s = this.foe.back.findIndex((b) => b?.kind === 'mirror');
    if (s >= 0) {
      this.foe.grave.push(this.foe.back[s]); this.foe.back[s] = null;
      return [{ e: 'snare', p: d, z: s, attacker: { p: a, z, slug: m.slug } }, this.destroy(a, z, 'trap')];
    }
    const A = this.atk(a, m);
    if (target === null) return [{ e: 'battle', p: a, z, slug: m.slug, direct: true, atk: A, loss: A }, ...this.hurt(d, A)];
    const t = this.foe.field[target], flipped = t.hidden, pos = t.pos, B = this.power(d, t);
    t.hidden = false;
    const ev = { e: 'battle', p: a, z, target, slug: m.slug, foe: t.slug, pos, flipped, atk: A, against: B, result: A > B ? 'win' : A < B ? 'lose' : 'tie' };
    const out = [ev];
    if (pos === 'atk') {
      if (A >= B) out.push(this.destroy(d, target, 'battle'));
      if (A <= B) out.push(this.destroy(a, z, 'battle'));
      if (A !== B) out.push(...this.hurt(A > B ? d : a, Math.abs(A - B)));
    } else if (A > B) out.push(this.destroy(d, target, 'battle'));
    else if (A < B) out.push(...this.hurt(a, B - A));
    return out;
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
    if (has('mirror')) return () => d.play(has('mirror').id);
    if (has('smite') && (wall >= 2000 || seen.length > 2)) return () => d.play(has('smite').id);
    if (has('burn')) return () => d.play(has('burn').id);
    if (has('mend') && me.life < 7000) return () => d.play(has('mend').id);
    // Give up the weakest monsters, and only for something clearly stronger.
    const own = me.field.map((m, z) => ({ m, z })).filter((x) => x.m).sort((a, b) => d.atk(p, a.m) - d.atk(p, b.m));
    const worth = me.hand.filter((c) => d.canSummon(c)).filter((c) => {
      const cost = own.slice(0, RULES.tributes(d.info(c).level));
      return !cost.length || d.info(c).atk > Math.max(...cost.map((x) => d.info(x.m).atk));
    });
    // Holding a two-tribute monster with one body on the field: bring a second body first, then the giant.
    const giant = me.hand.some((c) => c.type === 'monster' && RULES.tributes(d.info(c).level) === 2), free = worth.filter((c) => !RULES.tributes(d.info(c).level));
    const pick = best(giant && own.length === 1 && free.length && d.atk(p, own[0].m) >= wall ? free : worth, (c) => d.info(c).atk);
    if (pick) {
      const i = d.info(pick), hide = i.atk + d.bonus(me) < wall && i.defense >= 1200;
      return () => d.summon(pick.id, { hidden: hide, tributes: own.slice(0, RULES.tributes(i.level)).map((x) => x.z) });
    }
    if (has('equip')) {
      const t = best(own.filter((x) => !x.m.hidden && x.m.pos === 'atk'), (x) => d.atk(p, x.m));
      if (t) return () => d.play(has('equip').id, t.z);
    }
    for (const { m, z } of own) {
      if (!d.canTurn(z)) continue;
      const strong = d.atk(p, m) >= wall;
      if (m.pos === 'def' && strong) return () => d.turnTo(z);
      if (m.pos === 'atk' && !strong && d.def(p, m) > d.atk(p, m)) return () => d.turnTo(z);
    }
  }
  if (d.canBattle()) {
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
