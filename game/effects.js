// What single monsters can do, in the manner of 2009: a moment and a deed. One line each; monsters that are not listed simply fight.
// when: come (you summon it face-up) | flip (it is turned over) | win (it destroys a monster in battle) | hurt (its attack takes life)
//       | fall (it falls in battle) | turn (your turn begins) | stand (as long as it lies open on the field)
export const EFFECTS = Object.fromEntries(Object.entries({
  // Dragon
  quarrix: 'fall call 1400', frostvane: 'come tire', dravenna: 'stand pierce', shenlao: 'turn burn 300', cindermaw: 'come row 1', tricoryx: 'stand hard', embrath: 'win burn 400', scorvane: 'flip burn 800', oriflam: 'come draw 1', ashkarion: 'come kill 2400',
  // Magician
  morelin: 'fall avenge', pyrelle: 'come burn 300', ozymar: 'come kill 1800', kaleida: 'stand hard', vesper: 'come draw 1', bibliarch: 'turn draw 1', sigrune: 'hurt draw 1', astrowl: 'flip tire', candelorn: 'fall draw 1', arcanthe: 'come draw 2',
  // Fish
  razorfin: 'stand pierce', corallance: 'come draw 1', lanternmaw: 'flip kill 2400', harborclaw: 'stand hard', maridelle: 'stand aura 200', maelstra: 'come return', thalgrim: 'turn raise', nerivane: 'win draw 1', abyssel: 'flip return', pagurix: 'flip draw 1', cyanelle: 'come heal 500', tidewrath: 'come return',
  // Tech
  voltlynx: 'come burn 500', apix: 'come draw 1', arachnode: 'come row 1', kaizuro: 'stand pierce', nullblade: 'hurt drop', ignis07: 'win burn 500', tyrannode: 'stand dread 200', ronix: 'come tire', bulwarq: 'flip burn 800', falkrin: 'hurt burn 300', omnistar: 'come row 1',
  // Sports
  kitsune: 'come draw 1', boundra: 'stand pierce', strikara: 'hurt burn 500', slapshot: 'stand hard', clobberack: 'come kill 1800', gridrhino: 'win grow 500', uppercroc: 'come burn 800', volleira: 'win burn 500', halcyra: 'win draw 1', grappolin: 'flip tire', grandslam: 'stand pierce',
  // Myth
  gargolet: 'fall call 1800', heliandros: 'come heal 500', vipera: 'flip kill 2400', gorrath: 'stand hard', solhart: 'stand aura 200', anubrax: 'come kill 1800', hoplyon: 'stand aura 100', sphyrra: 'flip draw 1', petasyr: 'come draw 1', heliantheon: 'stand aura 300',
  // Undead
  skullip: 'fall draw 1', wraithel: 'come drop', gravemir: 'flip raise', mortiva: 'come raise', hollowmere: 'win grow 300', mammorth: 'stand pierce', charonyx: 'win raise', knellis: 'fall weaken 400', ossuard: 'fall raise', cairnhound: 'fall drop', necrolance: 'turn raise',
  // Garden
  mantissa: 'stand pierce', bramblit: 'fall burn 500', pollenna: 'flip draw 1', rosabriar: 'hurt heal 500', snaptrix: 'flip kill 2200', scarabront: 'stand hard', sylvagrand: 'turn heal 500', thornwick: 'win heal 500', nymphaedra: 'flip heal 1000', verdantis: 'come heal 1000',
  // Dino
  pipraptor: 'fall call 1800', ankylord: 'stand hard', tarrok: 'come raise', pterastorm: 'come row 1', tricerion: 'stand aura 200', spinarok: 'win grow 300', karnoth: 'hurt burn 300', stegorin: 'flip weaken 400', cornuphon: 'stand aura 100', karnarok: 'win grow 500',
  // Shadow
  inkit: 'flip draw 1', tanukage: 'fall call 1600', shizuren: 'hurt drop', gekkora: 'come burn 300', corvaine: 'stand dread 100', onibara: 'come kill 1800', hayabane: 'stand pierce', chochinra: 'flip drop', kasaguro: 'flip burn 500', shikigon: 'come drop',
  // Candy
  jellop: 'flip weaken 400', pretzelot: 'come heal 500', macarella: 'flip return', soufflara: 'come burn 800', torteron: 'stand dread 200', sorbelle: 'come tire', nougarde: 'stand hard', licorath: 'win grow 300', bonbaron: 'come kill 1600', confectra: 'come weaken 500',
  // Clockwork
  tickit: 'fall draw 1', sprocket: 'hurt draw 1', gyrelle: 'flip return', pistonne: 'stand pierce', zeppelord: 'come row 1', boilerheart: 'win burn 300', fusilex: 'come burn 400', pendulux: 'flip tire', carillette: 'stand aura 100', chronomarch: 'come tire',
  // Arcade
  joystrix: 'come draw 1', glitchara: 'come drop', blockard: 'fall call 1700', vectorion: 'come burn 800', hiscorion: 'come kill 2400', parryx: 'win draw 1', galaxira: 'come row 1', cabinox: 'flip burn 800', tiltaron: 'win burn 400', ultimax: 'come burn 800',
}).map(([slug, line]) => { const [when, deed, n] = line.split(' '); return [slug, { when, deed, n: +n || 0 }]; }));

const WHEN = { come: 'When you summon it', flip: 'When it is turned over', win: 'When it destroys a monster in battle', hurt: 'When its attack takes life', fall: 'When it falls in battle', turn: 'When your turn begins' };
const DEED = {
  draw: (n) => (n > 1 ? `draw ${n} cards` : 'draw a card'), burn: (n) => `your rival loses ${n} life`, heal: (n) => `you gain ${n} life`, row: (n) => (n > 1 ? 'destroy all cards behind your rival’s monsters' : 'destroy a card behind your rival’s monsters'),
  kill: (n) => `destroy your rival’s strongest monster with ${n} ATK or less`, return: () => 'your rival’s strongest monster goes back to the hand', call: (n) => `a small monster with ${n} ATK or less comes from your deck`,
  raise: () => 'another small fallen monster comes back', tire: () => 'your rival’s strongest monster cannot attack next turn', weaken: (n) => `all face-up rival monsters lose ${n} ATK`, drop: () => 'your rival loses a card from the hand',
  grow: (n) => `it gains ${n} ATK`, avenge: () => 'the monster that beat it falls as well',
  aura: (n) => `Your other monsters have ${n} more ATK`, dread: (n) => `Rival monsters have ${n} less ATK`, hard: () => 'Survives one lost battle each turn', pierce: () => 'When it beats a defender, the difference is lost as life',
};
export const effectText = (slug) => { const f = EFFECTS[slug]; return !f ? '' : f.when === 'stand' ? `${DEED[f.deed](f.n)}.` : `${WHEN[f.when]}: ${DEED[f.deed](f.n)}.`; };
// The same as signs (see viewer/signs.js), and the moment in front of them where there is room.
const MOMENT = { come: 'Summoned', flip: 'Turned over', win: 'Victory', hurt: 'Damage', fall: 'Fallen', turn: 'Each turn' };
const WORD = {
  draw: '"Draw #"', burn: 'heart-#!', heal: 'heart+#', row: '"Clear one"!', kill: '"Destroy"!', return: '"Return"!', call: '"Reinforce"', raise: '"Revive"', tire: '"No attack"!', weaken: 'atk-#!', drop: '"Discard"!', grow: 'atk+#',
  avenge: '"Avenge"!', aura: '"Team" atk+#', dread: '"Theirs"! atk-#!', hard: '"Tough"', pierce: '"Pierce"',
};
export function effectSign(slug) { const f = EFFECTS[slug]; return f ? { moment: MOMENT[f.when] ?? '', line: f.deed === 'row' && f.n > 1 ? '"Clear row"!' : WORD[f.deed], n: f.n } : null; }

// The deeds. d: the duel, p: whose monster, m: the monster, z: its zone, x: the zone of the monster it fought. Nothing done: an empty list.
export const DO = {
  draw: (d, p, n) => d.side[p].deck.splice(0, Math.min(n, d.side[p].deck.length - 1)).map((card) => { d.side[p].hand.push(card); return { e: 'draw', p, card }; }),
  burn: (d, p, n) => d.hurt(1 - p, n),
  heal: (d, p, n) => d.gain(p, n),
  row: (d, p, n) => { const b = d.side[1 - p].back, all = b.map((c, i) => i).filter((i) => b[i]).sort((i, j) => !!b[i].up - !!b[j].up); return all.length ? d.blow(1 - p, all.slice(0, n)) : []; },
  kill: (d, p, n) => { const t = d.top(1 - p, n); return t < 0 ? [] : [d.destroy(1 - p, t, 'effect')]; },
  return: (d, p) => { const q = 1 - p, t = d.top(q); if (t < 0) return []; const { hidden } = d.side[q].field[t], e = d.bounce(q, t); return [hidden ? { ...e, hidden } : e]; },
  call: (d, p, n) => { const s = d.side[p], i = d.free(p) === undefined ? -1 : s.deck.findIndex((c) => c.type === 'monster' && !d.tier(c) && d.info(c).atk <= n); return i < 0 ? [] : [d.rise(p, s.deck.splice(i, 1)[0], 'def', 'deck')]; },
  raise: (d, p, n, m) => { const g = d.side[p].grave, i = d.free(p) === undefined ? -1 : g.reduce((b, c, q) => (c.type === 'monster' && c.id !== m?.id && !d.tier(c) && (b < 0 || d.info(c).defense > d.info(g[b]).defense) ? q : b), -1); return i < 0 ? [] : [d.rise(p, g.splice(i, 1)[0], 'def', 'grave')]; },
  tire: (d, p) => { const t = d.top(1 - p); if (t < 0) return []; d.side[1 - p].field[t].stuck = p === d.player ? 1 : 2; return [{ e: 'tire', p: 1 - p, z: t }]; },
  weaken: (d, p, n) => { const f = d.side[1 - p].field.filter((m) => m && !m.hidden); for (const m of f) m.plus = (m.plus ?? 0) - n; return f.length ? [{ e: 'boost', p: 1 - p, by: -n }] : []; },
  drop: (d, p) => { const h = d.side[1 - p].hand; if (!h.length) return []; const [card] = h.splice(Math.floor(d.rnd() * h.length), 1); d.side[1 - p].grave.push(card); return [{ e: 'drop', p: 1 - p, card }]; },
  grow: (d, p, n, m, z) => { m.plus = (m.plus ?? 0) + n; return [{ e: 'boost', p, z, by: n }]; },
  avenge: (d, p, n, m, z, x) => (x !== undefined && d.side[1 - p].field[x] ? [d.destroy(1 - p, x, 'effect')] : []),
};
