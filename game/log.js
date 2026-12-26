// The log of a duel: what happened, turn by turn. One line for each move, what came of it as small signs behind it.
// Nothing the other one has to keep secret gets in: hidden cards stay hidden, their draws are not listed.
import { DECK, BASE, short, artOf, emblemOf, drawn, paintingOf, portrait } from '../viewer/look.js';
import { SPELLS, STYLES } from './rules.js';
import { pt } from './points.js';

const MOST = 400, el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
const STEPS = ['turn', 'summon', 'rise', 'position', 'set', 'spell', 'snare', 'battle', 'style', 'effect', 'win']; // each begins a line; all else is what came of it
const VERB = { summon: 'Summon', rise: 'Revive', set: 'Set', spell: 'Spell', snare: 'Trap', style: 'Power', effect: 'Effect' };

// ctx: { get d, get names, get me, spellName(kind, p), foe(): 'Rival' or 'Friend', see({ p, card }) }
export function createLog(ctx) {
  let rows = [];
  const who = (p) => (p === ctx.me ? 'You' : ctx.foe()), name = (p, c) => (!c ? 'a hidden card' : c.slug ? ctx.d.cards[c.slug]?.name ?? c.slug : ctx.spellName(c.kind, p));
  const called = (p) => (STYLES[ctx.names[p]].ace ? STYLES[ctx.names[p]].name : 'Fuse'); // the deck's own word for it
  const row = (r) => { rows.push({ out: [], ...r }); if (rows.length > MOST) rows.splice(0, rows.length - MOST); return rows.at(-1); };

  function note(events) {
    let given = [], open = false, fight = null; // results without a move of their own (an effect at the start of a turn) join the line before
    for (const [i, e] of events.entries()) {
      const mine = e.p === ctx.me, secret = e.hidden && !mine;
      if (e.e === 'destroy' && ['tribute', 'fuse'].includes(e.why)) { (rows.length && !events.slice(i).some((x) => x.e === 'summon' && !x.token) ? rows.at(-1).out : given).push({ k: 'flame', p: e.p, c: { slug: e.slug }, ...(e.why === 'fuse' ? { fuse: true } : {}) }); continue; } // named with the monster it was given up for, or with the card or the power that asked for it
      if (e.e === 'offer') { given.push({ k: 'flame', p: e.p, c: { slug: e.slug }, fuse: true }); continue; } // what a ritual takes: statues that stay, or somebody out of a graveyard
      if (e.e === 'drop' && e.part) { given.push({ k: 'flame', p: e.p, c: { slug: e.card.slug }, fuse: true }); continue; } // an ingredient from the hand
      if (STEPS.includes(e.e) && !e.token && !(e.e === 'position' && (e.hidden || e.forced))) { // a servant that was called, a monster turned face-down again or turned by the rival: what came of a card or a power
        open = true;
        if (e.e === 'turn') row({ t: 'turn', p: e.p, n: ctx.d.turn });
        else if ((e.fuse || e.form) && rows.at(-1)?.t === 'spell' && rows.at(-1).a.kind === 'make' && rows.at(-1).p === e.p) { const was = rows.pop(); row({ t: 'summon', p: e.p, a: { slug: e.slug }, by: { kind: 'make' }, out: [...was.out, ...given.splice(0)] }); } // the card and whom it calls are one line: Cook, House Burger
        else if (e.e === 'summon' || e.e === 'rise') row({ t: e.e, p: e.p, a: secret ? null : { slug: e.slug }, hidden: !!e.hidden, from: e.fuse ? 'fuse' : e.form ? 'form' : e.from, out: given.splice(0) });
        else if (e.e === 'position') { const m = ctx.d.side[e.p].field[e.z]; row({ t: 'position', p: e.p, a: m && !(m.hidden && !mine) ? { slug: m.slug } : null, pos: e.pos }); }
        else if (e.e === 'set') { const c = ctx.d.side[e.p].back[e.z]; row({ t: 'set', p: e.p, a: mine && c ? { kind: c.kind } : null }); }
        else if (e.e === 'spell' || e.e === 'snare') row({ t: e.e, p: e.p, a: { kind: e.kind } });
        else if (e.e === 'battle') fight = row({ t: 'battle', p: e.p, a: { slug: e.slug }, b: e.direct ? null : { slug: e.foe }, direct: !!e.direct, ...(e.over ? { over: true } : {}), atk: e.atk, against: e.against, pos: e.pos });
        else if (e.e === 'effect') row({ t: 'effect', p: e.p, a: { slug: e.slug } });
        else if (e.e === 'style') row({ t: 'style', p: e.p, a: { kind: e.kind ?? 'way' } });
        else row({ t: 'win', p: e.p, why: e.why });
        continue;
      }
      if (!open && !rows.length) row({ t: 'turn', p: ctx.d.player, n: ctx.d.turn });
      const last = (e.blow && fight ? fight : rows.at(-1)).out; // what a blow costs stands with the blow, also when an effect came in between
      if (e.e === 'life') last.push({ k: 'life', p: e.p, n: e.by });
      else if (e.e === 'destroy') last.push({ k: ['return', 'split'].includes(e.why) ? 'swap' : 'skull', p: e.p, c: secret ? null : { slug: e.slug } }); // a face-down monster that goes back to the hand or the deck was never seen
      else if (e.e === 'boost') last.push({ k: 'atk', p: e.p, n: e.by });
      else if (e.e === 'gear') last.push({ k: 'atk', p: e.p, n: (e.n - e.was) * STYLES.Racer.n });
      else if (e.e === 'lives') last.push({ k: e.up ? 'level' : 'less', p: e.p, n: e.n });
      else if (e.e === 'wrap') last.push({ k: 'wrap', p: e.p, c: { slug: e.slug } });
      else if (e.e === 'aim') last.push({ k: 'mark', p: 1 - e.p, c: { slug: ctx.d.side[1 - e.p].field.find((m) => m?.id === e.id)?.slug } });
      else if (e.e === 'soar') last.push({ k: 'fly', p: e.p, c: { slug: e.slug } });
      else if (e.e === 'alight') last.push({ k: 'back', p: e.p, c: { slug: e.slug } });
      else if (e.e === 'bell' || e.e === 'guns') last.push({ k: e.e, p: e.p });
      else if (e.e === 'dock' || e.e === 'shed') last.push(e.by ? { k: 'atk', p: e.p, n: e.by } : { k: e.e === 'dock' ? 'on' : 'off', p: e.p, c: { slug: e.slug } });
      else if (e.e === 'count' && !e.out) last.push({ k: 'count', p: e.p, n: e.now, of: STYLES[ctx.names[e.p]].n });
      else if (e.e === 'coin') last.push({ k: 'coin', p: e.p, say: e.heads ? 'Heads' : 'Tails' });
      else if (e.e === 'tire') last.push({ k: 'atk', p: e.p, no: true });
      else if (e.e === 'stopped') last.push({ k: 'stop', p: e.p, c: { kind: e.kind } });
      else if (e.e === 'position') last.push({ k: e.hidden ? 'veil' : e.pos === 'def' ? 'down' : 'up', p: e.p, c: { slug: e.slug } });
      else if (e.e === 'summon') last.push({ k: 'token', p: e.p, c: { slug: e.slug } });
      else if (e.e === 'feud') last.push({ k: 'feud', p: e.p, c: e.foe ? { slug: e.foe } : null, by: { slug: e.slug } });
      else if (e.e === 'drop') last.push({ k: e.own ? 'gave' : 'drop', p: e.p, c: e.card.slug ? { slug: e.card.slug } : { kind: e.card.kind } });
      else if (e.e === 'hush') last.push({ k: 'atk', p: e.p, no: true });
      else if (e.e === 'gale') last.push({ k: 'trap', p: e.p, no: true, one: e.n === 1 });
      else if (e.e === 'draw' && e.buried) last.push({ k: 'grave', p: e.p });
      else if (e.e === 'draw' && mine && e.card?.type) last.push({ k: 'hand', p: e.p, c: e.card.slug ? { slug: e.card.slug } : { kind: e.card.kind } });
    }
  }

  const signed = (n) => `${n < 0 ? '−' : '+'}${pt(Math.abs(n))}`;
  function result(o) { // the same in words
    const w = who(o.p);
    return { flame: `${name(o.p, o.c)} given up`, life: `${w} ${signed(o.n)} life`, skull: `${name(o.p, o.c)} destroyed`, swap: `${name(o.p, o.c)} goes back`, atk: o.no ? `${w} cannot attack` : `${w} ATK ${signed(o.n)}`, count: `${w} ${o.n} of ${o.of}`, level: `${w} up to level ${o.n}`, less: `${w} down to level ${o.n}`, wrap: `${name(o.p, o.c)} is wrapped`, mark: `${name(o.p, o.c)} is marked`, fly: `${name(o.p, o.c)} takes off`, back: `${name(o.p, o.c)} lands again`, on: `${name(o.p, o.c)} snaps on`, off: `${name(o.p, o.c)} is spent`, bell: 'The bell strikes', guns: 'The guns fire', coin: o.say, trap: `${w} loses ${o.one ? 'a card behind the monsters' : 'the back row'}`, stop: `${name(o.p, o.c)} is stopped`, veil: `${name(o.p, o.c)} turns face-down`, down: `${name(o.p, o.c)} turns to defence`, up: `${name(o.p, o.c)} turns to attack`, token: `${name(o.p, o.c)} rises`, feud: `${name(o.p, o.by)} strikes ${o.c ? name(o.p, o.c) : w}`, gave: `${w} puts ${name(o.p, o.c)} away`, grave: `${w} buries the top card`, hand: `drew ${name(o.p, o.c)}`, drop: `${w} loses ${name(o.p, o.c)} from the hand` }[o.k];
  }
  function sentence(r) {
    const w = who(r.p), a = r.a ? name(r.p, r.a) : 'a hidden card', b = r.b ? name(1 - r.p, r.b) : '';
    const s = { turn: `Turn ${r.n}, ${w}`, summon: r.by ? `${w}: ${name(r.p, r.by)}: ${a}` : r.hidden ? `${w}: set ${r.a ? a : 'a hidden monster'}` : r.from === 'fuse' ? `${w}: ${called(r.p)}: ${a}` : `${w}: summon ${a}`, rise: `${w}: ${a} comes to the field`, position: `${w}: ${a} to ${r.pos === 'def' ? 'defence' : 'attack'}`, set: `${w}: set ${a}`, spell: `${w}: play ${a}`, snare: `${w}: opens the set card ${a}`, battle: r.direct ? `${w}: ${a} attacks directly with ${pt(r.atk)}` : `${w}: ${a} ${pt(r.atk)} attacks ${b} ${pt(r.against)}${r.pos === 'def' ? ' DEF' : ''}`, style: `${w}: ${a} works`, effect: `${w}: ${a} uses its effect`, win: `${w}: victory (${r.why})` }[r.t];
    return [s, ...r.out.map(result)].join('. ');
  }

  function thumb(p, c) {
    const e = el(c ? 'button' : 'span', 'thumb'), deck = ctx.names[p]; e.style.setProperty('--f', DECK[deck][0]);
    if (!c) { e.classList.add('back'); return e; }
    const m = c.slug && ctx.d.cards[c.slug], i = m && paintingOf(m) ? portrait(m) : new Image(); i.alt = ''; if (!i.src) i.src = m ? `${BASE}${c.slug}/${m.card}` : !drawn(c.kind, deck) ? emblemOf(deck) : artOf(c.kind, deck); if (!m && drawn(c.kind, deck)) e.classList.add('art');
    e.append(i); e.setAttribute('aria-label', name(p, c)); e.onclick = () => ctx.see({ p, card: m ? { type: 'monster', slug: c.slug } : { type: 'spell', kind: c.kind } }); return e;
  }
  const icon = (n, cls = '') => { const e = el('i', `ic ${cls}`); e.style.setProperty('--m', `var(--i-${n})`); return e; };
  function chip(o) {
    const good = o.k === 'life' || o.k === 'atk' ? o.n > 0 : false, e = el('span', `chip${o.k === 'life' && o.n < 0 ? ' bad' : good ? ' good' : ''}`); e.style.setProperty('--f', DECK[ctx.names[o.p]][0]);
    const said = { flame: o.fuse ? 'Used' : 'Tribute', skull: 'Destroyed', swap: 'Returned', hand: 'Drew', drop: 'Discarded', gave: 'Put away', stop: 'Stopped', veil: 'Face-down', down: 'To defence', up: 'To attack', token: 'Rises', feud: 'Turned on', grave: 'Top card to graveyard', trap: o.one ? 'Back card destroyed' : 'Back row cleared', count: STYLES[ctx.names[o.p]].way, level: 'Level up', less: 'Level down', wrap: 'Wrapped', mark: 'Marked', fly: 'Takes off', back: 'Lands', on: 'Snaps on', off: 'Spent', bell: 'The bell strikes', guns: 'The guns fire', coin: 'Coin' }[o.k] ?? (o.no ? 'No attack' : '');
    e.append(said ? el('em', '', said) : icon(o.k === 'life' ? 'heart' : 'atk'));
    const t = o.k === 'life' || (o.k === 'atk' && !o.no) ? signed(o.n) : o.k === 'count' ? `${o.n}/${o.of}` : ['level', 'less'].includes(o.k) ? o.n : o.c ? (o.c.slug ? short(ctx.d.cards[o.c.slug]) : name(o.p, o.c)) : o.say ?? (o.k === 'feud' ? who(o.p) : ''); if (t !== '') e.append(el('span', '', t)); return e;
  }
  function line(r) {
    const e = el('li', r.t === 'turn' ? 'turn' : r.p === ctx.me ? 'us' : 'them'); e.style.setProperty('--f', DECK[ctx.names[r.p]][0]); e.style.setProperty('--ft', DECK[ctx.names[r.p]][1]);
    const say = el('span', 'off', sentence(r)), chips = el('div', 'chips'); chips.append(...r.out.map(chip));
    if (r.t === 'turn') { e.append(el('b', '', r.n), el('span', 'whose', who(r.p)), chips, say); return e; }
    if (r.t === 'win') { e.classList.add('win'); e.append(el('b', '', r.p === ctx.me ? 'Victory' : 'Defeat'), say); return e; }
    const head = el('div', 'head'), text = (p, c) => el('b', '', c ? (c.slug ? short(ctx.d.cards[c.slug]) : name(p, c)) : '?'), verb = r.t === 'position' ? (r.pos === 'def' ? 'To defence' : 'To attack') : r.by ? name(r.p, r.by) : r.t === 'summon' && r.hidden ? 'Set' : r.from === 'deck' ? 'Reinforce' : r.from === 'fuse' ? called(r.p) : r.from === 'land' ? 'Lands' : r.from === 'split' ? 'Back again' : r.from === 'belly' ? 'Swims free' : r.from === 'form' ? (r.t === 'rise' ? 'Stands again' : 'Change') : r.t === 'snare' && !SPELLS[r.a.kind]?.trap ? 'Answer' : VERB[r.t];
    const who1 = text(r.p, r.a); if (!r.a) who1.textContent = 'Hidden card'; head.append(...(verb ? [el('i', 'verb', verb), who1] : [who1, icon('atk')])); if (r.t === 'battle') { head.children[0].append(el('em', '', pt(r.atk))); if (r.b) { const f = text(1 - r.p, r.b), v = el('em', '', pt(r.against)); f.append(v); if (r.pos === 'def') f.append(icon('def', 'tiny')); head.append(f); } else head.append(icon('heart', 'red')); }
    const mid = el('div', 'mid'); mid.append(head); if (r.out.length) mid.append(chips);
    e.append(thumb(r.p, r.a), mid); if (r.b) e.append(thumb(1 - r.p, r.b)); e.append(say); return e;
  }

  return {
    note, sentence,
    start() { rows = []; }, get rows() { return rows; }, set rows(x) { const known = (c) => !c?.slug || ctx.d.cards[c.slug]; rows = (Array.isArray(x) ? x : []).filter((r) => r?.t && Array.isArray(r.out) && [r.a, r.b, ...r.out.map((o) => o?.c)].every(known)); },
    lines: () => rows.map(line),
    text: () => rows.map((r) => (r.t === 'turn' ? `\n${sentence(r)}` : `  ${sentence(r)}`)).join('\n').trim(),
  };
}
