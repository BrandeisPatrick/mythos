// What single monsters can do, in the manner of 2009: a moment and a deed. One line each; monsters that are not listed simply fight.
// when: come (you summon it face-up) | flip (it is turned over) | win (it destroys a monster in battle) | hurt (its attack takes life)
//       | fall (it falls in battle) | turn (your turn begins) | stand (as long as it lies open on the field)
//       | main (its owner starts it, once a turn, for a price: card (one from the hand) | life n | give (another monster of his) | rest (it does not attack) | rune n)
export const EFFECTS = Object.fromEntries(Object.entries({
  // Dragon
  quarrix: 'fall call 1400', scorvane: 'flip burn 800', rimelda: 'hurt drop', kaivorn: 'stand double', geodrun: 'win grow 300', frostvane: 'come tire', dravenna: 'stand pierce', shenlao: 'main row 1 life 500', cindermaw: 'main kill 2400 rest', tricoryx: 'stand hard', ashkarion: 'come kill 2400', glacendra: 'come weaken 500', kaishenar: 'come row 1',
  // Magician
  morelin: 'fall avenge', pyrelle: 'stand double', ozymar: 'come kill 1800', kaleida: 'main return 0 rune 2', vesper: 'main veil 0 life 800', bibliarch: 'turn draw 1', sigrune: 'hurt draw 1', astrowl: 'flip tire', candelorn: 'fall draw 1', arcanthe: 'come draw 2',
  quartowl: 'flip draw 1', leafgnaw: 'main grow 500 card', blottle: 'come weaken 300', markadder: 'hurt draw 1', chaptelain: 'stand double', foldenburg: 'stand hard', snaptome: 'come drop', folianix: 'main burn 800 rune 2',
  // Fish
  serrath: 'stand double', shagrune: 'flip tire', gobrilith: 'hurt drop', malleor: 'stand pierce', threscia: 'come return', carcharion: 'win grow 300', rhincora: 'stand aura 200', megalorn: 'main kill 2400 life 800', tidewrath: 'come return',
  // Tech
  voltlynx: 'come burn 500', apix: 'come draw 1', arachnode: 'main row 1 rest', kaizuro: 'stand pierce', nullblade: 'hurt drop', ignis07: 'main grow 1500 give', tyrannode: 'stand dread 200', ronix: 'come tire', bulwarq: 'flip burn 800', falkrin: 'stand double', omnistar: 'come row 1',
  lodegar: 'stand pierce', medusync: 'flip tire', coilopter: 'flip return', palmagon: 'come yank', solenake: 'stand double', repulsar: 'come kill 2000', fluxara: 'come weaken 300', polarion: 'main return 0 card',
  // Sports
  kitsune: 'come draw 1', boundra: 'stand pierce', strikara: 'hurt burn 500', slapshot: 'stand hard', clobberack: 'come kill 1800', gridrhino: 'win grow 500', uppercroc: 'main twice 0 life 1000', volleira: 'stand double', halcyra: 'win draw 1', grappolin: 'flip tire', grandslam: 'stand pierce',
  jabberclaw: 'main twice 0 life 500', fairquill: 'fall burn 600', volanta: 'come past', laceron: 'stand double', bullmitt: 'win draw 1', blitzhorn: 'stand pierce', courtoise: 'stand hard', stadiodon: 'stand aura 200',
  // Myth
  gargolet: 'fall call 1800', heliandros: 'main tire 0 card', vipera: 'flip kill 2400', gorrath: 'stand hard', solhart: 'stand aura 200', anubrax: 'main kill 2500 life 1000', zephrax: 'stand double', hoplyon: 'stand aura 100', sphyrra: 'flip draw 1', petasyr: 'come draw 1', heliantheon: 'stand aura 300',
  tholodon: 'stand hard', strixaspis: 'flip tire', aurippos: 'stand double', amphorax: 'flip draw 1', trileon: 'fall call 1800', asterax: 'stand pierce', cerbaros: 'stand dread 200', stylodrax: 'main tire 0 rest',
  // Undead
  skullip: 'stand double', ossuard: 'fall raise', cairnhound: 'stand lord 300', threnold: 'stand toll 400', umbrisse: 'come drop', foliander: 'flip token 2', loamund: 'come token 2', obsequia: 'main kill 2000 give', necrolance: 'turn token 1', mothilde: 'fall raise', selvedine: 'stand double', catafalco: 'stand lord 300', threnumbra: 'turn token 1',
  // Puppet
  gantodile: 'win weaken 300', springald: 'flip burn 500', paladrel: 'stand double', matronyx: 'fall call 1400', hobbarion: 'stand pierce', umbrelace: 'come tire', kernelith: 'stand hard', maestrigon: 'main weaken 600 rest',
  // Garden
  rosabriar: 'hurt heal 500', sylvagrand: 'main heal 1000 rest', verdantis: 'come heal 1000', nymphaedra: 'flip heal 1000', snaptrix: 'flip kill 2200', saguardian: 'stand hard', amanitor: 'win weaken 300', nepelikar: 'come heal 600', taraxleon: 'stand double', cucurbaron: 'main grow 600 rest', girasolde: 'come heal 600', bambusar: 'stand pierce',
  // Dino
  stegorin: 'flip weaken 400', domelet: 'stand double', pipraptor: 'fall call 1800', lyrhadon: 'stand aura 100', ankylord: 'stand hard', tricerion: 'stand aura 200', spinarok: 'main twice 0 card', regnath: 'win grow 500', karnarok: 'come weaken 600',
  // Shadow
  chochinra: 'flip drop', sarakappa: 'flip tire', shizuren: 'hurt drop', kasaguro: 'flip burn 500', origamune: 'stand double', kurohane: 'main row 1 card', kohakura: 'main hide 0 rest', onibara: 'come kill 1800', shikigon: 'come drop',
  // Candy
  macarella: 'flip return', torteron: 'main tire 0 rest', confectra: 'come weaken 500', cupalier: 'stand hard', rouladon: 'stand double', krullor: 'hurt heal 400', crostaceus: 'come tire', slicerath: 'main kill 2000 card',
  // Clockwork
  tickit: 'fall draw 1', pendulux: 'flip tire', cuculore: 'stand double', clepsamir: 'come burn 400', horleon: 'stand pierce', tintamar: 'flip return', campanorex: 'main grow 800 life 800', chronomarch: 'come tire', metrantis: 'win grow 300',
  // Arcade
  joystrix: 'come draw 1', glitchara: 'main drop 0 life 800', blockard: 'fall call 1700', vectorion: 'main burn 800 rest', hiscorion: 'come kill 2400', parryx: 'win draw 1', galaxira: 'come row 1', cabinox: 'flip burn 800', tiltaron: 'stand double', ultimax: 'come burn 800',
  // Pixel
  gelbit: 'flip draw 1', pinxel: 'hurt burn 300', rotorix: 'come tire', lupixel: 'stand double', tesserax: 'main drop 0 life 800', voxalier: 'stand hard', cubolossus: 'stand pierce', draxelor: 'main row 1 rest',
  // Topology
  torulon: 'flip draw 1', catenyx: 'stand double', sellaphyr: 'come return', bitorvane: 'stand hard', strophane: 'hurt burn 300', trefyrn: 'stand aura 200', ampulvora: 'come return', nodurath: 'main grow 600 life 600',
  // Starship
  vigilette: 'flip draw 1', velocyne: 'stand double', bombarque: 'come row 1', remendra: 'main heal 800 rest', corvantis: 'stand hard', hangarde: 'come call 1700', tridorne: 'stand pierce', dawnkeel: 'stand aura 200',
  // Racer
  kartouche: 'come draw 1', gravelope: 'stand hard', monopard: 'hurt burn 300', driftara: 'stand double', quartermane: 'win grow 300', endurion: 'come burn 500', behemotor: 'stand aura 200', torquebull: 'main grow 600 life 600',
  // Egypt
  khepsol: 'stand hard', selkarth: 'flip kill 1800', akridos: 'come drop', mantepher: 'stand double', libelunet: 'flip draw 1', vespharia: 'hurt burn 300', papyrath: 'come draw 1', khepharon: 'main grow 500 life 500',
  // Norse
  skaldvegg: 'stand hard', skvaldur: 'flip draw 1', hrafnor: 'hurt drop', ambolt: 'fall heal 700', attefax: 'stand double', vargrim: 'win grow 300', steinbjorn: 'come tire', himmelhorn: 'come heal 800', verdorm: 'come weaken 500', drakhavn: 'main weaken 500 rest',
  // Puppy
  barrowick: 'stand hard', fennock: 'come draw 1', delvern: 'flip return', kinaro: 'stand double', hallmar: 'fall heal 600', tocsin: 'stand aura 200', brunstock: 'come tire', aldermast: 'main grow 600 rest',
  // Trooper
  skirrow: 'come draw 1', pavisard: 'stand hard', salvard: 'fall heal 800', ordnar: 'come burn 400', arcwright: 'stand double', vexillor: 'stand aura 200', meteorn: 'come kill 1800', bastigon: 'main burn 700 rest',
  // Bird
  tytonelle: 'flip kill 2000', rondivane: 'stand double', alcyrix: 'hurt draw 1', balaenor: 'stand hard', casquarion: 'win burn 400', sagittane: 'stand pierce', pavorion: 'main tire 0 rest', kondorath: 'main row 1 life 800',
  // Kitchen: the ingredients, then the sandwiches
  tomatoad: 'fall draw 1', emmentail: 'hurt draw 1', porkullis: 'stand pierce', mantamelt: 'come draw 1', bunkertoise: 'stand hard', submoray: 'come kill 2000', sandwyrm: 'stand pierce', clubossus: 'come row 5',
  // Hero: the forms
  galerin: 'come twice', murarin: 'come guard', lancerin: 'stand pierce', alarin: 'come past', cinderin: 'come kill 2000', aurorin: 'come row 5 life 3000',
  // Made way for better ones: only the tests still play them (tools/rest.txt), as with Arcade above
  razorfin: 'stand pierce', corallance: 'come draw 1', lanternmaw: 'flip kill 2400', harborclaw: 'stand hard', maridelle: 'stand aura 200', maelstra: 'come return', thalgrim: 'main return 0 give', nerivane: 'win draw 1', abyssel: 'flip return', pagurix: 'flip draw 1', cyanelle: 'stand double',
  mantissa: 'main kill 2000 life 1000', sprocket: 'hurt draw 1', gyrelle: 'flip return', pistonne: 'stand pierce', zeppelord: 'main row 1 rest', boilerheart: 'main grow 800 life 800', fusilex: 'come burn 400', carillette: 'stand double', prismyr: 'stand double', embrath: 'win burn 400', oriflam: 'come draw 1', wraithel: 'come drop', knellis: 'stand toll 400', gravemir: 'flip token 2', mortiva: 'come token 2', hollowmere: 'main kill 2000 give', mammorth: 'stand pierce', charonyx: 'main raise 0 life 500', cornuphon: 'stand aura 100', karnoth: 'hurt burn 300', tarrok: 'come raise', pterastorm: 'come row 1', skjalda: 'fall heal 700', hrimgard: 'come tire', bramblit: 'fall burn 500', pollenna: 'flip draw 1', scarabront: 'stand hard', thornwick: 'stand double',
  jellop: 'flip weaken 400', pretzelot: 'stand double', soufflara: 'main burn 800 card', sorbelle: 'come tire', nougarde: 'stand hard', licorath: 'win grow 300', bonbaron: 'come kill 1600',
  inkit: 'flip draw 1', tanukage: 'stand double', kagerune: 'main hide 0 rest', gekkora: 'main row 1 card', corvaine: 'stand dread 100', hayabane: 'stand pierce',
}).map(([slug, line]) => { const [when, deed, n, cost, pay] = line.split(' '); return [slug, { when, deed, n: +n || 0, ...(cost ? { cost, pay: +pay || 0 } : {}) }]; }));

const WHEN = { come: 'When you summon it', flip: 'When it is turned over', win: 'When it destroys a monster in battle', hurt: 'When its attack takes life', fall: 'When it falls in battle', turn: 'When your turn begins' };
const DEED = {
  draw: (n) => (n > 1 ? `draw ${n} cards` : 'draw a card'), burn: (n) => `your rival loses ${n} life`, heal: (n) => `you gain ${n} life`, row: (n) => (n > 1 ? 'destroy all cards behind your rival’s monsters' : 'destroy a card behind your rival’s monsters'),
  kill: (n) => `destroy your rival’s strongest face-up monster with ${n} ATK or less`, return: () => 'your rival’s strongest face-up monster goes back to the hand', call: (n) => `a small monster with ${n} ATK or less comes from your deck`,
  raise: () => 'another small fallen monster comes back', tire: () => 'your rival’s strongest face-up monster cannot attack next turn', weaken: (n) => `all face-up rival monsters lose ${n} ATK`, drop: () => 'your rival loses a card from the hand',
  grow: (n) => `it gains ${n} ATK`, avenge: () => 'the monster that beat it falls as well',
  aura: (n) => `Your other monsters have ${n} more ATK`, dread: (n) => `Rival monsters have ${n} less ATK`, hard: () => 'Survives one lost battle each turn', pierce: () => 'When it beats a defender, the difference is lost as life', lord: (n) => `Your servants have ${n} more ATK`, toll: (n) => `When a servant of yours falls in battle, your rival loses ${n} life`, token: (n) => (n > 1 ? `${n} servants rise on your side` : 'a servant rises on your side'),
  double: () => 'Counts as two when you give it up for a bigger monster', past: () => 'it may attack past the defenders this turn', guard: () => 'it turns to defence, also after an attack', yank: () => 'your rival’s strongest face-up defender is pulled into attack',
};
// The same deeds when their owner starts them and chooses what they hit; and what he gives for them.
const CHOSEN = {
  kill: (n) => `destroy a face-up rival monster with ${n} ATK or less`, return: () => 'a rival monster goes back to the hand', tire: () => 'a face-up rival monster cannot attack next turn', row: () => 'destroy a card behind your rival’s monsters, or your rival’s field spell',
  raise: () => 'a small fallen monster comes back', veil: () => 'another face-up monster turns face-down in defence', hide: () => 'it turns face-down in defence', twice: () => 'it may attack twice this turn',
};
DEED.twice = CHOSEN.twice;
const FORM = 'When the hero takes this form', DISH = 'When it is served'; // for those that wait beside the deck and are brought by a spell
const PRICE = { card: () => 'give a card from your hand', life: (n) => `pay ${n} life`, give: () => 'give up another of your monsters', rest: () => 'instead of attacking', rune: (n) => `spend ${n} runes` };
// role: of the monster, as in its file.
export const effectText = (slug, role) => { const f = EFFECTS[slug], pay = f?.cost && f.when !== 'main' ? `Costs ${f.pay} life. ` : ''; return !f ? '' : f.when === 'stand' ? `${pay}${DEED[f.deed](f.n)}.` : f.when === 'main' ? `Once a turn, ${PRICE[f.cost](f.pay)}: ${(CHOSEN[f.deed] ?? DEED[f.deed])(f.n)}.` : `${pay}${(f.when === 'come' && { form: FORM, recipe: DISH }[role]) || WHEN[f.when]}: ${DEED[f.deed](f.n)}.`; };
// The same as signs (see viewer/signs.js), and the moment in front of them where there is room.
const MOMENT = { come: 'Summoned', flip: 'Turned over', win: 'Victory', hurt: 'Damage', fall: 'Fallen', turn: 'Each turn' };
const WORD = {
  draw: '"Draw #"', burn: 'heart-#!', heal: 'heart+#', row: '"Clear one"!', kill: '"Destroy"!', return: '"Return"!', call: '"Reinforce"', raise: '"Revive"', tire: '"No attack"!', weaken: 'atk-#!', drop: '"Discard"!', grow: 'atk+#',
  avenge: '"Avenge"!', aura: '"Team" atk+#', dread: '"Theirs"! atk-#!', hard: '"Tough"', pierce: '"Pierce"', double: '"2 tributes"', lord: '"Servants" atk+#', toll: '"Per servant" heart-#!', token: '"+# servants"', veil: '"Face-down"', hide: '"Face-down"', twice: '"2 attacks"', past: '"Slip past"', guard: '"Defends"', yank: '"To attack"!',
}, PAID = { card: '"−1 card:"', life: 'heart-#:', give: '"Give one:"', rest: '"Rests:"', rune: 'rune-#:' }; // the price stands where the moment does
export function effectSign(slug) { const f = EFFECTS[slug]; return f ? { moment: MOMENT[f.when] ?? '', line: f.deed === 'row' && f.n > 1 ? '"Clear row"!' : f.deed === 'token' && f.n === 1 ? '"+1 servant"' : WORD[f.deed], n: f.n, ...(f.cost ? { cost: PAID[f.cost], pay: f.pay } : {}) } : null; }

// The deeds. d: the duel, p: whose monster, m: the monster, z: its zone, x: the zone of the monster it fought, at: what its owner chose
// (see Duel.marks); without it the strongest face-up monster is hit. Nothing done: an empty list.
const best = (d, p, at, n) => at ?? d.top(1 - p, n);
export const DO = {
  draw: (d, p, n) => d.side[p].deck.splice(0, Math.min(n, d.side[p].deck.length - 1)).map((card) => { d.side[p].hand.push(card); return { e: 'draw', p, card }; }),
  burn: (d, p, n) => d.hurt(1 - p, n),
  heal: (d, p, n) => d.gain(p, n),
  row: (d, p, n, m, z, x, at) => { const l = at === undefined ? d.behind(1 - p).slice(0, n) : [at]; return l.length ? d.blow(1 - p, l) : []; },
  kill: (d, p, n, m, z, x, at) => { const t = best(d, p, at, n); return t < 0 ? [] : [d.destroy(1 - p, t, 'effect')]; },
  return: (d, p, n, m, z, x, at) => { const t = best(d, p, at); return t < 0 ? [] : [d.bounce(1 - p, t)]; },
  call: (d, p, n) => { const s = d.side[p], i = d.free(p) === undefined ? -1 : s.deck.findIndex((c) => c.type === 'monster' && !d.tier(c) && d.info(c).atk <= n); return i < 0 ? [] : [d.rise(p, s.deck.splice(i, 1)[0], 'def', 'deck')]; },
  raise: (d, p, n, m) => { const g = d.side[p].grave, i = d.free(p) === undefined ? -1 : g.reduce((b, c, q) => (c.type === 'monster' && c.id !== m?.id && !d.tier(c) && (b < 0 || d.info(c).defense > d.info(g[b]).defense) ? q : b), -1); return i < 0 ? [] : [d.rise(p, g.splice(i, 1)[0], 'def', 'grave')]; },
  tire: (d, p, n, m, z, x, at) => { const t = best(d, p, at); if (t < 0) return []; d.side[1 - p].field[t].stuck = p === d.player ? 1 : 2; return [{ e: 'tire', p: 1 - p, z: t }]; },
  weaken: (d, p, n) => { const f = d.side[1 - p].field.filter((m) => m && !m.hidden); for (const m of f) m.plus = (m.plus ?? 0) - n; return f.length ? [{ e: 'boost', p: 1 - p, by: -n }] : []; },
  drop: (d, p) => { const h = d.side[1 - p].hand; if (!h.length) return []; const [card] = h.splice(Math.floor(d.rnd() * h.length), 1); d.side[1 - p].grave.push(card); return [{ e: 'drop', p: 1 - p, card }]; },
  grow: (d, p, n, m, z) => { m.plus = (m.plus ?? 0) + n; return [{ e: 'boost', p, z, by: n }]; },
  avenge: (d, p, n, m, z, x) => (x !== undefined && d.side[1 - p].field[x] ? [d.destroy(1 - p, x, 'effect')] : []),
  veil: (d, p, n, m, z, x, at) => [at > 4 ? d.veil(p, at - 5) : d.veil(1 - p, at)],
  hide: (d, p, n, m, z) => [d.veil(p, z)],
  token: (d, p, n) => Array.from({ length: n }).flatMap(() => d.servant(p)),
  twice: (d, p, n, m) => { m.twice = true; return []; },
  yank: (d, p) => { const f = d.side[1 - p].field, z = [0, 1, 2, 3, 4].filter((q) => f[q] && !f[q].hidden && f[q].pos === 'def').sort((a, b) => d.def(1 - p, f[b]) - d.def(1 - p, f[a]))[0]; if (z === undefined) return []; f[z].pos = 'atk'; return [{ e: 'position', p: 1 - p, z, pos: 'atk', forced: true, slug: f[z].slug }]; },
  past: (d, p, n, m) => { m.past = true; return []; },
  guard: (d, p, n, m, z) => { if (m.pos === 'def') return []; m.pos = 'def'; m.turned = true; return [{ e: 'position', p, z, pos: 'def', slug: m.slug, forced: true }]; },
};
