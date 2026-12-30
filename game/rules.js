// The duel itself: early-style rules, no screen code. Every action returns a list of events for the screen to show.
import { plain as short } from './points.js';
import { EFFECTS, DO } from './effects.js';
import { ready as skillReady } from './skills.js';

export const RULES = {
  life: 8000, hand: 5, second: 1, most: 6, zones: 5, copies: 3, // most: cards a hand may hold when its turn ends
  spare: 10, // so many cards the deck has to hold for the extra card of an empty table
  tributes: (level) => (level >= 7 ? 2 : level >= 5 ? 1 : 0),
  firstTurnBattle: false,
};

// Spells and traps. The field spell takes its name from the deck. n: the number in the text.
export const SPELLS = {
  field: { kind: 'field', n: 300, name: 'Hallowed Ground', text: 'Your monsters gain 300 ATK and DEF.' },
  equip: { kind: 'equip', n: 700, name: 'Oathbound Blade', text: 'One of your face-up monsters gains 700 ATK. If it was set, you may open it when that monster is attacked.' },
  smite: { kind: 'smite', n: 1000, name: 'Star of Ruin', text: 'Costs 1000 life. Destroy one rival monster.' },
  mend: { kind: 'mend', n: 1000, name: 'Sacred Spring', text: 'Gain 1000 life and draw a card.' },
  burn: { kind: 'burn', n: 800, name: 'Rain of Cinders', text: 'Your rival loses 800 life.' },
  draw: { kind: 'draw', n: 2, name: 'Vault of Ages', text: 'Draw two cards.' },
  revive: { kind: 'revive', name: 'Dawn of the Fallen', text: 'Your strongest fallen monster returns in defence.' },
  hush: { kind: 'hush', name: 'Bell of Silence', text: 'Your rival cannot attack next turn. If it was set, you may open it when the rival attacks: the battle ends at once.' },
  gale: { kind: 'gale', name: 'Sundering Gale', text: 'Destroy every card behind your rival’s monsters, open or set, and your rival’s field spell.' },
  mirror: { kind: 'mirror', trap: true, name: 'Vengeful Mirror', text: 'When a rival monster attacks: destroy the attacker.' },
  pit: { kind: 'pit', trap: true, n: 1500, name: 'Maw of the Deep', text: 'When your rival summons a monster with 1500 ATK or more: destroy it.' },
  deny: { kind: 'deny', trap: true, name: 'Severed Word', text: 'When your rival plays a spell or opens a set card: that card does nothing. Costs a card from your hand.' },
  dusk: { kind: 'dusk', name: 'Curtain of Dusk', text: 'One face-up monster turns face-down in defence. If it was set, you may open it when a rival monster attacks or is summoned.' },
  bolt: { kind: 'bolt', name: 'Storm Needle', text: 'Destroy one card behind your rival’s monsters, or your rival’s field spell. If it was set, you may open it when your rival lays down such a card.' },
  way: { kind: 'way', stay: true, name: 'Way', text: 'The power of a deck. It works while the card lies on the table. See STYLES.' },
  sign: { kind: 'sign', name: 'Signature', text: 'Every deck has its own. See STYLES.' },
  make: { kind: 'make', name: 'Change', text: 'Calls the great ones of a deck. See STYLES and CALL.' }, // every deck with a way to call has its own name for it
};
// The face of a spell: the signature card takes its name and text from the deck.
export const spellOf = (kind, style) => (kind === 'sign' && STYLES[style]?.sign ? { kind, ...STYLES[style].sign } : kind === 'way' && STYLES[style] ? { kind, stay: true, n: STYLES[style].n, name: STYLES[style].name, text: STYLES[style].text } : kind === 'make' && STYLES[style]?.make ? { kind, ...STYLES[style].make } : SPELLS[kind]);

// The cards that can answer in the rival's turn, once they are set.
export const ANSWERS = ['mirror', 'pit', 'deny', 'hush', 'equip', 'dusk', 'bolt'];

// call: how the deck calls its great ones, see CALL; make: the face of the spell that does it, three copies, one of them in the first hand.
// ace: the one great monster of the deck, if the whole deck lives for it. Two copies wait beside the deck, all others are small, nobody is given up as a tribute, and there is no power card: name and text say how the ace is called, see OFFER. first: who is always in the first hand. great: those of a fusion deck who come only from their owner's second turn on, as every ace does. quick: it attacks at once, also when it is called in the middle of a battle.
// Every deck plays its own way: one rule that is always on, three copies or fewer of a signature card (kind 'sign') that no
// other deck has, and its own mix of small, middle and boss monsters and common spells. win and weak: the plan in a few words.
// n: the strength of the rule, as written in the text. tools/balance.mjs checks that all of them are fair.
export const STYLES = {
  Dragon: { way: 'Riders', name: 'Wyrmblood', text: 'With Rimelda face up, Frostvane needs no tribute. Dravenna does the same for Cindermaw. Each still uses your normal summon.',
    win: 'Use Bond to fuse a rider and their matching dragon from hand or field.', weak: 'A rider alone. Traps and spells: only in battle does he land on his feet.',
    call: 'fusion', great: ['ashkarion', 'glacendra'], make: { name: 'Bond', text: 'A rider and their dragon, from your hand or table, become one.' },
    sign: { name: 'Call of the Elder Wyrm', text: 'Bring your rider’s dragon from your deck. Its summon effect does not trigger.' },
    mix: [10, 4, 4], spells: { make: 3, sign: 3, field: 1, draw: 1, revive: 1, bolt: 1, pit: 1, smite: 1 } },
  Magician: { way: 'Write', name: 'Write', text: 'Every spell you play spills an ink creature at your side. Two of them become Folianix, the great book.',
    win: 'Cast spells to make ink tokens. Use Write and two tokens for Folianix.', weak: 'Ink creatures are small. Whatever hits everybody.',
    call: 'ritual', ace: 'folianix', make: { name: 'Write', text: 'Two of your ink creatures become Folianix. This card spills no ink.' },
    sign: { name: 'Falling Constellation', text: 'An ink creature rises at your side, besides the one this spell spills.' },
    mix: [12], spells: { make: 3, sign: 3, field: 2, burn: 2, draw: 2, mend: 2, gale: 1, mirror: 1, dusk: 1, equip: 1, bolt: 1, revive: 1 } },
  Fish: { way: 'Swallow', name: 'Swallow', text: 'Megalorn swallows two of your small sharks. When it leaves the table, they swim free in defence.',
    win: 'Stack two sharks. Release one later to put it back on the field.', weak: 'The first turns. Whatever destroys small sharks before there are two.',
    call: 'stack', ace: 'megalorn',
    sign: { n: 2000, name: 'Drowning Current', text: 'A face-up rival monster with 2000 ATK or less returns to the hand.' },
    mix: [15], spells: { sign: 3, field: 2, bolt: 2, draw: 2, equip: 2, mirror: 2, pit: 2, dusk: 1, revive: 1 } },
  Tech: { way: 'Snap', n: 3, name: 'Snap', text: 'Once a turn, a machine from your hand snaps onto an open one of yours. Three together become the dragon Axivorn.',
    win: 'Dock one machine per turn. Build a stack of three for Axivorn.', weak: 'All in one body: if it falls before the third, everything is lost.',
    call: 'stack', ace: 'polarion',
    sign: { name: 'Core Salvage', text: 'A machine from your graveyard, or else from your deck, snaps onto one of yours.' },
    mix: [15], spells: { sign: 3, field: 2, revive: 2, draw: 2, mirror: 2, deny: 1, hush: 1, dusk: 1, burn: 1, smite: 1, pit: 1 } },
  Sports: { way: 'Line-Up', offer: 3, first: 'holdfast', name: 'Line-Up', text: 'Your goalkeeper Holdfast and two players of level four make eleven: the captain Overtime runs on. One of the two may come from your hand.',
    win: 'Keep Holdfast on the field. Add two Level 4 players, one allowed from hand.', weak: 'Whatever takes the goalkeeper off the field.',
    call: 'sum', ace: 'overtime',
    sign: { name: 'Substitution', text: 'One of your players changes places with one from your deck, ready to attack: the goalkeeper if he is missing, else another player.' },
    mix: [15], spells: { sign: 3, field: 2, draw: 2, mirror: 2, equip: 2, pit: 2, revive: 1, dusk: 1, smite: 1, burn: 1 } },
  Myth: { way: 'Sunrise', name: 'Sunrise', text: 'Two of your statues become columns. Heliantheon rises between them and cannot fall in battle while one stands.',
    win: 'Keep a zone open. Turn two statues into columns that protect Heliantheon.', weak: 'Whatever destroys the columns, or the sun itself without a battle.',
    call: 'ritual', ace: 'heliantheon', make: { name: 'Sunrise', text: 'Two of your statues become columns, and Heliantheon rises.' },
    sign: { name: 'First Light', text: 'Two of your fallen statues stand again in defence.' },
    mix: [15], spells: { make: 3, sign: 3, field: 2, equip: 2, draw: 2, mirror: 1, pit: 1, smite: 1, bolt: 1, mend: 1 } },
  Undead: { way: 'Roll Call', name: 'Roll Call', text: 'Every teacher you summon brings a pupil. When three pupils stand in line, the headmistress Obsequia takes them in.',
    win: 'Stack three Level 1 pupils. Spend one to destroy a face-up foe at 2000 ATK or less.', weak: 'Pupils are small. Whatever hits everybody.',
    call: 'stack', ace: 'obsequia',
    sign: { name: 'Raise the Yard', text: 'Two pupils from your graveyard or your deck rise in defence.' },
    mix: [15], spells: { sign: 3, mend: 2, mirror: 2, burn: 2, draw: 2, hush: 1, bolt: 1, gale: 1, field: 1, pit: 1, equip: 1 } },
  Garden: { way: 'Bloom', name: 'Bloom', text: 'A plant that has stood since your last turn is in bloom. Sylvagrand costs such a plant and grows in its place.',
    win: 'Keep a plant until your next turn. Offer it in bloom to summon Sylvagrand.', weak: 'Fast attacks on the only plant. Whatever removes the tree without a battle.',
    call: 'ritual', ace: 'sylvagrand', make: { name: 'Bloom', text: 'One of your plants in bloom becomes Sylvagrand.' },
    sign: { name: 'Crimson Harvest', text: 'Your strongest fallen plant grows back in defence, already in bloom.' },
    mix: [15], spells: { make: 3, sign: 3, field: 2, mend: 2, pit: 2, mirror: 2, draw: 2, gale: 1 } },
  Dino: { way: 'Feeding Time', name: 'Feeding Time', text: 'One of your dinosaurs eats a monster from your rival’s graveyard and grows into Regnath.',
    win: 'Use Feeding Time with your dinosaur and an eligible monster in the rival’s graveyard.', weak: 'Walls that nobody small gets through: without prey nobody grows.',
    call: 'ritual', ace: 'regnath', make: { name: 'Feeding Time', verb: 'Feed', text: 'One of your dinosaurs eats a fallen rival monster and becomes Regnath.' },
    sign: { name: 'Primal Fury', text: 'One of your monsters may attack twice this turn.' },
    mix: [15], spells: { make: 3, sign: 3, field: 3, revive: 2, smite: 1, bolt: 1, pit: 1, mirror: 1, draw: 1, equip: 1 } },
  Shadow: { way: 'Parade', name: 'Night Parade', text: 'The lantern Chochinra leads two others from your table: nine in all wake the fox Kohakura. Face-down ones turn over first and do their tricks.',
    win: 'Use Chochinra and two Level 3 allies. Face-down allies flip first.', weak: 'Whatever finds the lantern face-down.',
    call: 'sum', ace: 'kohakura',
    sign: { name: 'Moonless Arrival', text: 'A small monster from your deck is set face-down on your side, the lantern first if you have none on the table. It may turn over this turn.' },
    mix: [15], spells: { sign: 3, mirror: 2, pit: 2, equip: 2, draw: 2, dusk: 2, smite: 1, field: 1, gale: 1, burn: 1 } },
  Candy: { way: 'Layer Cake', n: 300, most: 5, name: 'Layer Cake', text: 'Two of your small cakes become the first tiers of Marchipane, which waits beside your deck.',
    win: 'Stack two cakes for Marchipane. Each extra tier adds 300 ATK.', weak: 'Whatever removes it without a battle.',
    call: 'stack', ace: 'torteron',
    sign: { n: 300, name: 'Melting Crown', text: 'All rival monsters lose 300 ATK and DEF.' },
    mix: [15], spells: { sign: 3, field: 2, equip: 2, dusk: 2, draw: 2, mirror: 2, pit: 2, gale: 1, revive: 1 } },
  Clockwork: { way: 'Wind Up', n: 12, name: 'Wind Up', text: 'Once per turn, spend a monster from hand or field to add its level. Exactly twelve summons Campanorex. Past twelve, keep the excess.',
    win: 'Wind to 12 for Campanorex. At 8, Level 4 hits 12. Level 5 wraps to 1.', weak: 'Slow starts can leave your field open.',
    call: 'sum', ace: 'campanorex',
    sign: { name: 'The Stopped Hour', text: 'Next turn your rival can only set monsters, not summon them face-up.' },
    mix: [15], spells: { sign: 3, field: 3, equip: 2, mirror: 2, draw: 2, gale: 1, revive: 1, dusk: 1, bolt: 1, pit: 1 } },
  Arcade: { way: 'Match Three', name: 'Match Three', text: 'Three of your small monsters become three cubes under the boss Draxelor. One of them may come from your hand.',
    win: 'Stack three monsters, one allowed from hand. Spend a cube to attack twice.', weak: 'The dearest price: whatever keeps your table empty.',
    call: 'stack', ace: 'draxelor',
    sign: { name: 'Insert Coin', text: 'A small monster from your deck comes to your side, ready to attack.' },
    mix: [15], spells: { sign: 3, field: 2, mirror: 2, dusk: 2, draw: 2, equip: 2, gale: 1, burn: 1, bolt: 1, pit: 1 } },
  Racer: { way: 'Slipstream', name: 'Slipstream', text: 'A three drives ahead and a four follows: together seven, they become the racer Torquebull, who attacks at once, also in the middle of the battle.',
    win: 'Attack with a Level 3 and a Level 4, then combine them to attack again.', weak: 'Whatever stops one of the two: a three without a four is slow.',
    call: 'sum', ace: 'torquebull', quick: true,
    sign: { name: 'Overtake', text: 'One of your monsters may attack past the defenders this turn.' },
    mix: [15], spells: { sign: 3, field: 2, smite: 2, draw: 2, equip: 2, gale: 1, hush: 1, bolt: 1, mirror: 1, pit: 1, dusk: 1 } },
  Band: { way: 'Combo', n: 600, name: 'Battle Hymn', text: 'Once a turn, a monster that destroys another in battle gains 600 ATK. If that one stood in attack, it may attack again.',
    win: 'Gather the band and end it in one great turn.', weak: 'Alone, each is weak. Losing members early.',
    sign: { n: 500, name: 'Crescendo', text: 'This turn each of your monsters gains 500 ATK for every monster on your side.' },
    mix: [14, 4, 2], spells: { sign: 3, field: 3, equip: 2, smite: 2 } },
  Western: { way: 'Luck', n: 2000, name: 'High Noon', text: 'Every attack tosses a coin. Heads: 2000 more ATK for that battle.',
    win: 'Raise the stakes and trust the coin.', weak: 'Tails.',
    sign: { n: 1200, name: 'All or Nothing', text: 'Toss a coin. Heads: the strongest rival monster is destroyed. Tails: you lose 1200 life.' },
    mix: [14, 4, 2], spells: { sign: 3, field: 2, equip: 1, draw: 1, mirror: 3 } },
  Topology: { way: 'Loops', name: 'Unbroken Line', text: 'Once a turn, if you have an open zone, untie a dragon into its parts.',
    win: 'Fuse smaller dragons to match the loop count. Untie one when you need the parts.', weak: 'One great knot alone. Traps and spells.',
    call: 'fusion', great: ['nodurath'], make: { name: 'Tie', text: 'Dragons from your hand or table tie into one: their loops add up.' },
    sign: { name: 'Loose Ends', text: 'Bring up to two one-loop dragons from your deck in attack. Their summon effects do not trigger.' },
    mix: [12, 3, 0], spells: { make: 3, sign: 3, draw: 3, mirror: 2, pit: 2, hush: 1, revive: 1 } },
  Trooper: { way: 'All Aboard', name: 'All Aboard', text: 'As your turn begins and one of yours stands, another soldier lands beside it. Three of them climb into the tank Bastigon.',
    win: 'Keep a soldier on the field for reinforcements. Stack three for Bastigon.', weak: 'An empty table: nobody lands.',
    call: 'stack', ace: 'bastigon',
    sign: { name: 'Fire from Orbit', text: 'Costs one of your monsters. Your rival’s two strongest face-up monsters are destroyed.' },
    mix: [15], spells: { sign: 3, field: 2, equip: 2, pit: 2, deny: 2, draw: 2, gale: 1, revive: 1, smite: 1, mirror: 1 } },
  Bird: { way: 'Take Off', name: 'Take Off', text: 'Two of your small birds fly up together. When your next turn begins, they come down as the condor Kondorath.',
    win: 'Stack two birds. Kondorath lands on your next turn.', weak: 'The one turn in which they are in the air and do not guard you.',
    call: 'stack', ace: 'kondorath',
    sign: { name: 'Feather Storm', text: 'All face-up rival monsters turn to defence. Your rival cannot attack next turn.' },
    mix: [15], spells: { sign: 3, field: 2, equip: 2, mirror: 2, dusk: 2, draw: 2, pit: 2, gale: 1, smite: 1 } },
  Starship: { way: 'Jump In', name: 'Jump In', text: 'A scout on your table calls two ships of level three out of your hand or from the table: together eight, they become the flagship Dawnkeel.',
    win: 'Use a Level 2 scout on the field and two Level 3 ships from hand or field.', weak: 'Whatever finds the scout first.',
    call: 'sum', ace: 'dawnkeel',
    sign: { name: 'Shields Up', text: 'None of your monsters can be destroyed until your next turn begins.' },
    mix: [15], spells: { sign: 3, field: 2, mirror: 2, pit: 2, draw: 2, mend: 2, smite: 1, gale: 1, equip: 1, dusk: 1 } },
  Puppy: { way: 'Pack', name: 'Come Along', text: 'When you summon a small monster, the weakest small one in your deck comes along, in defence.',
    win: 'Be many, draw more, and call the great ones.', weak: 'Small bodies. Whatever clears the field.',
    sign: { n: 2, name: 'Fetch!', text: 'Draw a card for each of your monsters, two at most.' },
    mix: [17, 4, 1], spells: { sign: 3, field: 1, deny: 1, mend: 1, pit: 1, smite: 1 } },
  Egypt: { way: 'Unseal', most: 3, name: 'Unseal', text: 'When two of your insects have fallen, break the seal: they go under your deck, and Khepharon rises.',
    win: 'Return two insects from your graveyard to your deck to summon Khepharon.', weak: 'The first turns, while nobody has fallen. Walls it cannot break.',
    call: 'ritual', ace: 'khepharon', make: { name: 'Unseal', text: 'Two of your fallen insects go under your deck, and Khepharon rises.' },
    sign: { n: 1000, name: 'The Weighing', text: 'The strongest face-up monster on each side is destroyed. A side without one loses 1000 life.' },
    mix: [15], spells: { make: 3, sign: 3, field: 2, draw: 2, revive: 2, pit: 1, mirror: 1, burn: 1, equip: 1, bolt: 1 } },
  Norse: { way: 'Wake', n: 4000, name: 'Wake', text: 'Two of your beasts wake the dragon ship Drakhavn. With 4000 life or less, one is enough.',
    win: 'Offer two beasts for Drakhavn. At 4000 LP or less, one is enough.', weak: 'One great blow when little life is left.',
    call: 'ritual', ace: 'drakhavn', make: { name: 'Wake', text: 'Two of your beasts wake Drakhavn. With 4000 life or less, one is enough.' },
    sign: { name: 'The Long Winter', text: 'All monsters on the field are destroyed, also your own.' },
    mix: [15], spells: { make: 3, sign: 3, draw: 2, field: 2, burn: 2, mend: 2, bolt: 1, hush: 1, equip: 1 } },
  Puppet: { way: 'Curtain Up', name: 'Curtain Up', text: 'Two of your small puppets lift the curtain for Maestrigon and hang on its strings.',
    win: 'Stack two puppets. Make foes fight each other or a lone foe hit its owner.', weak: 'Face-down monsters. They hang on no string.',
    call: 'stack', ace: 'maestrigon',
    sign: { name: 'The Show Goes On', text: 'A face-up rival monster strikes the strongest other one on its side or, alone there, its own player. If set, you may open it when a rival monster attacks.' },
    mix: [15], spells: { sign: 3, field: 2, equip: 2, mirror: 2, bolt: 2, pit: 2, draw: 2, deny: 1, dusk: 1 } },
  Hero: { way: 'Many faces', name: 'Never the Same Mask', text: 'While your hero stands and you hold no Quick Change, you draw one instead of the top card.',
    win: 'Use Quick Change to switch forms. Murarin switches to defense on arrival.', weak: 'One hero, alone. Spells and traps take him with his form.',
    call: 'fusion', great: ['aurorin'], make: { name: 'Quick Change', verb: 'Change', text: 'Your hero takes another form. When it falls in battle, the hero stands there again.' },
    sign: { n: 200, name: 'Last Stand', text: 'A hero comes from your graveyard, deck or hand, with 200 more ATK for each of your fallen forms. If it was set, you may open it when your hero is destroyed.' },
    mix: [7, 0, 0], spells: { make: 3, sign: 3, field: 2, mend: 1, deny: 2, hush: 1, bolt: 2, mirror: 2, dusk: 1, pit: 2, revive: 1, equip: 2, burn: 1 } },
  Kitchen: { way: 'Recipes', name: 'Everything in Its Place', text: 'Once a turn, split a dish. Fill open zones and return the rest to your hand.',
    win: 'Use Cook to fuse ingredients. Split a dish to get them back.', weak: 'The first turns: every ingredient alone is small.',
    call: 'fusion', great: ['clubossus'], make: { name: 'Cook', text: 'Ingredients from your hand or table become a dish.' },
    sign: { name: 'Order Up!', n: 3, text: 'Three cards you still lack for a dish come from your deck to your hand.' },
    mix: [18, 0, 0], spells: { make: 3, sign: 3, field: 1, draw: 3, deny: 1, mirror: 1 } },
};
for (const s of [...Object.values(STYLES).flatMap((s) => [s, s.sign, s.make]), ...Object.values(SPELLS)]) if (s?.text) s.text = short(s.text); // as it is read, see points.js
STYLES.Pixel = STYLES.Arcade; // the same rules under another name, see LIKE
export const LIKE = { Pixel: 'Arcade' }; // in a duel such a deck simply is the other one
// Who becomes whom: the list of those it takes, for each fused monster that is made of certain ones. The rider comes first.
export const NEEDS = { glacendra: ['rimelda', 'frostvane'], kaishenar: ['kaivorn', 'shenlao'], ashkarion: ['dravenna', 'cindermaw'],
  grilled_cheese: ['bun', 'cheddar'], burger: ['bun', 'patty'], fish_sandwich: ['bun', 'fillet', 'lettuce'], garden_club: ['bun', 'tomato', 'lettuce'], cheeseburger: ['bun', 'patty', 'cheddar'], clubossus: ['bun', 'patty', 'patty', 'cheddar', 'cheddar'] };
// The loops of the knotted dragons. Any of them tie into the one with as many as all of them together; from two loops on he waits beside the deck, and up to three he is in it as well.
export const LOOPS = { torulon: 1, strophane: 1, catenyx: 2, trefyrn: 3, tetranyx: 4, pentavyrn: 5, nodurath: 7 };
export const isAce = (c) => !!c.slug && STYLES[c.deck]?.ace === c.slug;
export const knit = (c, i, l) => { const needs = NEEDS[c.slug]; return isAce(c) ? { ...c, extra: true } : needs?.every((slug) => l.some((x) => x.slug === slug)) ? { ...c, needs } : c; }; // for a whole list: l.map(knit)
const PLAIN = { mix: [9, 3, 4], spells: { field: 2, equip: 2, smite: 1, mend: 1, burn: 1, mirror: 1 } };

// Servants (role 'token') are in no deck and no hand, see Duel.servant().
// 30 cards in the mix of the deck's style and two copies of the spell that carries its power; monsters marked extra (fusions) come after them and never into the main deck.
// It is (tools/balance.mjs checks that it is fair); every monster of a size turns up equally often.
export function buildDeck(monsters, style) {
  if (monsters.some((m) => STYLES[style]?.ace === m.slug)) return lineUp(monsters, style);
  const { mix, spells } = STYLES[style] ?? PLAIN, knots = (m) => (style === 'Topology' && LOOPS[m.slug]) || 0, by = monsters.filter((m) => !m.extra && m.role !== 'token' && knots(m) < 4).sort((a, b) => a.level - b.level || (a.slug < b.slug ? -1 : 1)), out = [];
  const tiers = mix.map((n, t) => { const l = by.filter((m) => RULES.tributes(m.level) === t); return l.length ? l : by; }), want = [...mix], most = by.length < 6 ? Infinity : RULES.copies; // six kinds, three of each; a deck whose fusions or pupils wait beside it has fewer kinds and more of each:
  want.forEach((n, t) => { const over = Math.max(0, n - most * tiers[t].length); if (over) { want[t] -= over; want[t < want.length - 1 ? t + 1 : t - 1] += over; } }); // what is too much goes to the next size
  want.forEach((n, t) => { for (let i = 0; i < n; i++) out.push({ type: 'monster', slug: tiers[t][i % tiers[t].length].slug }); });
  for (const [k, n] of Object.entries(STYLES[style] && !STYLES[style].ace ? { way: 2, ...spells } : spells)) for (let i = 0; i < n; i++) out.push({ type: 'spell', kind: k });
  for (const m of monsters) if (m.extra || knots(m) > 1) out.push({ type: 'monster', slug: m.slug, extra: true });
  return out;
}

// A deck that lives for its ace: 32 cards, and two aces beside them.
function lineUp(monsters, style) {
  const { mix: [n], spells, ace } = STYLES[style], small = monsters.filter((m) => m.slug !== ace && m.role !== 'token').sort((a, b) => a.level - b.level || (a.slug < b.slug ? -1 : 1));
  return [...Array.from({ length: n }, (_, i) => ({ type: 'monster', slug: small[Math.floor(i * small.length / n)].slug })), ...Object.entries(spells).flatMap(([kind, k]) => Array.from({ length: k }, () => ({ type: 'spell', kind }))), ...[0, 1].map(() => ({ type: 'monster', slug: ace, extra: true }))];
}

// A duel that was saved before its deck lived for an ace is not repaired: it would be another deck. o: a side as it was kept.
export const outdated = (o) => !!STYLES[LIKE[o.style] ?? o.style]?.ace && [...o.deck, ...o.hand, ...o.back, ...o.grave].some((c) => c?.kind === 'way');
// A duel that was saved before its deck had a card to call with gets one, and whoever no longer waits beside the deck goes into it.
export function renew(d) {
  for (const s of d.side) {
    if (STYLES[s.style]?.make && ![...s.deck, ...s.hand, ...s.grave].some((c) => c.kind === 'make')) s.hand.push({ type: 'spell', kind: 'make', id: ++d.ids });
    s.deck.push(...s.extra.filter((c) => !d.info(c).extra && !(LOOPS[c.slug] > 1)).map(({ extra, ...c }) => c)); s.extra = s.extra.filter((c) => d.info(c).extra || LOOPS[c.slug] > 1);
  }
}

export function random(seed) { // small repeatable generator, so that a duel can be replayed in tests
  let s = seed >>> 0 || 1;
  return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// The signature cards. ok: may it be played. aim: on which of your own monsters (then z is needed). mark: on which of the rival's (then at). answer: may it be opened, once set, against the attacker in zone z. run: does it, returns the events.
const plainly = ({ z, id }) => (z === undefined ? { id } : { z });
// ---- The ways to call a great monster. A deck has at most one of them (STYLES.X.call), and the spell for it (kind 'make') carries the deck's own name and picture.
// who: whom it could call. from: what that takes now, { of, missing }, see Duel.recipe(). run: does it with exactly those, returns the events.
// free: no card is needed for it, one touch on the great one is enough.
export const CALL = {
  fusion: { who: (d, p) => d.side[p].extra, from: (d, card, p, z, given) => (d.info(card).role === 'form' ? d.mask(card, p, z) : LOOPS[card.slug] ? d.ties(card, p, given) : d.joins(card, p, given)), run: (d, card, of, given) => (d.info(card).role === 'form' ? d.change(card, of[0].z, given?.find((x) => x.id !== undefined)?.id) : d.merge(card, of)) },
  stack: { free: true, who: (d, p) => d.side[p].extra.slice(0, 1), from: (d, card, p, z, given) => d.offer(p, given), run: (d, card, of) => (d.me.style === 'Bird' ? d.takeOff(card, of) : ((d.me.pulled ||= d.me.style === 'Tech'), d.become(card, of, true))) },
  sum: { free: true, who: (d, p) => d.side[p].extra.slice(0, 1), from: (d, card, p, z, given) => d.offer(p, given), run: (d, card, of) => (d.me.style === 'Shadow' ? d.parade(card, of) : d.me.style === 'Clockwork' ? d.strikes(card, of) : d.become(card, of)) },
  ritual: { who: (d, p) => d.side[p].extra.slice(0, 1), from: (d, card, p, z, given) => d.offer(p, given), run: (d, card, of) => (RITE[d.me.style] ?? ((e) => e.become(card, of)))(d, card, of) },
};
// The price of each ace: seats, one for each that pays, with what fits there (c: its card, m: as it stands on the table, or undefined in the hand); hand: so many of them may come from the hand. The first seat is always one of the table, and the ace comes to its place.
const any = () => true, level = (n) => (c) => c.level === n;
const snapBase = (d, m) => open(m) && !m.token && !d.tier(m);
const OFFER = {
  Fish: () => ({ seats: [any, any] }),
  Candy: () => ({ seats: [any, any] }),
  // On one body: the machine that has most parts already, and the last one from the hand, if one may still snap on this turn. What is missing is counted in machines.
  Tech: (d, p, given) => {
    const s = d.side[p], bases = [0, 1, 2, 3, 4].filter((q) => (!given || given.some((x) => x.z === q)) && snapBase(d, s.field[q]));
    const z = top(bases, (q) => 1e4 * (s.field[q].parts?.length ?? 0) + d.atk(p, s.field[q])), left = STYLES.Tech.n - (z === null ? 0 : 1 + (s.field[z].parts?.length ?? 0));
    const l = s.pulled ? [] : s.hand.filter((c) => c.slug && (!given || given.some((x) => x.id === c.id))).sort((a, b) => d.info(a).atk - d.info(b).atk), of = left < STYLES.Tech.n ? [{ z }] : [], kin = Object.values(d.cards).filter((c) => c.deck === 'Tech' && !isAce(c)).map((c) => c.slug);
    return left === 1 && l.length && (!given || given.length === 2) ? { of: [...of, { id: l[0].id }], missing: [] } : { of, missing: kin.slice(0, left) };
  },
  Arcade: () => ({ seats: [any, any, any], hand: 1 }),
  Puppet: () => ({ seats: [any, any] }),
  Trooper: () => ({ seats: [any, any, any] }),
  Undead: () => { const pupil = (c) => c.level === 1; return { seats: [pupil, pupil, pupil] }; },
  Bird: () => ({ seats: [any, any] }),
  // The sums: one leads, the others follow, and their levels add up exactly.
  Racer: () => ({ seats: [level(3), level(4)] }),
  Sports: () => ({ seats: [level(3), level(4), level(4)], hand: 1 }),
  Starship: () => ({ seats: [level(2), level(3), level(3)], hand: 2 }),
  Shadow: () => ({ seats: [(c) => c.slug === 'chochinra', level(3), level(3)] }),
  // Saved up over several turns, see wind(): the last gear, who brings the hand to exactly twelve. What is missing is told by the gears that would do it, the fewest that can.
  Clockwork: (d, p, given) => {
    const s = d.side[p], left = STYLES.Clockwork.n - s.count, gears = [...s.field.flatMap((m, z) => (m && !m.token && !isAce(d.info(m)) ? [{ z, slug: m.slug, cost: (m.attacked ? 0 : 1e5) + d.atk(p, m) }] : [])), ...s.hand.filter((c) => c.slug).map((c) => ({ id: c.id, slug: c.slug, cost: 5e4 + d.info(c).atk }))].sort((a, b) => a.cost - b.cost);
    const l = s.pulled ? [] : gears.filter((x) => d.info(x).level === left && (!given || given.some((y) => y.z === x.z && y.id === x.id))), kin = (n) => Object.values(d.cards).find((c) => c.deck === 'Clockwork' && !isAce(c) && c.level === n)?.slug;
    // At twelve a hand gear needs a free zone. Keep an explicit choice and let recipe explain a blocked one.
    const gear = !given && l[0]?.id !== undefined && d.free(p) === undefined ? l.find((x) => x.z !== undefined) ?? l[0] : l[0];
    return gear && !(given?.length > 1) ? { of: [plainly(gear)], missing: [] } : { of: [], missing: rounds(left).map(kin) };
  },
};
// The offerings of the rituals: a card and one kind of offering for each deck, never from the hand.
// first(x): who is taken first, the lowest before all others (without it: whoever has attacked, then the weakest); stay: nobody leaves the table for it, so the ace needs a place of its own.
const fallen = (f) => Object.assign((c) => f(c), { yard: true }); // a seat for a card out of the graveyard of side `yard`
Object.assign(OFFER, {
  Garden: () => ({ seats: [(c, m) => !m || !!m.leaf] }), // it stood there already when the turn began
  Magician: () => ({ seats: [0, 1].map(() => (c) => c.role === 'token'), tokens: true }), // only ink
  Egypt: (d, p) => ({ seats: [0, 1].map(() => fallen(any)), yard: p, stay: true }), // out of the own graveyard
  Dino: (d, p) => ({ seats: [any, fallen((c) => !c.extra)], yard: 1 - p }), // one who eats, and the prey out of the rival's
  Norse: (d, p) => ({ seats: d.side[p].life <= STYLES.Norse.n ? [any] : [any, any] }),
  Myth: () => ({ seats: [any, any].map(() => (c, m) => !m?.column), first: (d, x) => -d.info(x).defense, stay: true }),
});
// What the offering does where it is not simply given away.
const RITE = {
  // The fallen go under the deck. (Shuffled in, a duel that was saved would go on differently.)
  Egypt: (d, card, of) => { const n = d.player, out = of.map(({ id }) => d.unearth(n, id)); return [...out, ...d.become(card, [])]; },
  // The prey is gone: it lies under its owner's deck. Whoever has eaten it grows.
  Dino: (d, card, of) => [...of.filter((x) => x.id !== undefined).map(({ id }) => d.unearth(1 - d.player, id)), ...d.become(card, of.filter((x) => x.z !== undefined))],
  // They turn open to defence and carry him from now on: m.column. As their owner's turn begins without him they are statues again.
  Myth: (d, card, of) => { const n = d.player, out = of.map(({ z }) => { const m = d.me.field[z]; Object.assign(m, { column: true, pos: 'def', turned: true, hidden: false }); delete m.known; return { e: 'offer', p: n, z, slug: m.slug, stay: true }; }); return [...out, ...d.become(card, [])]; },
};
// The fewest gears of level three to five that bring the hand from here to twelve, or once round if it is too close.
const rounds = (left) => { const n = left < 3 ? left + STYLES.Clockwork.n : left, k = Math.ceil(n / 5), out = []; for (let i = k, rest = n; i > 0; i--) { const g = Math.min(5, rest - 3 * (i - 1)); out.push(g); rest -= g; } return out; };
const small = (s) => s.field.filter((m) => m?.token).length; // how many servants stand there: pupils, ink creatures
const loose = (of) => (of ?? []).flatMap(({ of: in_, ...c }) => [...loose(in_), c]); // what is tied or cooked together, one by one
const grown = (m, atk, def = 0) => { m.plus = (m.plus ?? 0) + atk; m.guard = (m.guard ?? 0) + def; };
const all = (d) => d.me.field.filter(Boolean), open = (m) => !!m && !m.hidden;
const SIGN = {
  Dragon: { ok: (d) => d.free(d.player) !== undefined && !!d.dragon(d.player), run: (d) => { const l = d.me.deck, c = d.dragon(d.player); l.splice(l.indexOf(c), 1); return [d.rise(d.player, c, 'atk', 'deck')]; } },
  Magician: { ok: (d) => d.free(d.player) !== undefined, run: (d) => DO.token(d, d.player, 1) }, // and the one it spills, see cast()
  Fish: { mark: (d, m) => open(m) && d.atk(1 - d.player, m) <= STYLES.Fish.sign.n, run: (d, z, m, n, at) => [d.bounce(1 - d.player, at)] },
  Tech: { aim: (d, m, z) => d.snaps(z) && !!d.spare(), run: (d, z) => { const c = d.spare(), l = d.me.grave.includes(c) ? d.me.grave : d.me.deck; d.me.hand.push(...l.splice(l.indexOf(c), 1)); return d.snap(c.id, z); } },
  Sports: { aim: (d, m, z) => d.bench(z) >= 0, run: (d, z) => { const out = d.swap(z, d.bench(z), 'atk'); delete d.me.field[z].late; return out; } },
  Myth: { ok: (d) => d.free(d.player) !== undefined && d.ruins(d.player).length > 0, run: (d) => d.ruins(d.player).slice(0, 2).flatMap((c) => { if (d.free(d.player) === undefined) return []; d.me.grave.splice(d.me.grave.indexOf(c), 1); return [d.rise(d.player, c, 'def', 'grave')]; }) },
  Undead: { ok: (d) => d.free(d.player) !== undefined && !!d.pupil(d.player, ['grave', 'deck']), run: (d) => [1, 2].flatMap(() => DO.pupil(d, d.player, 0, null, null, null, ['grave', 'deck'])) },
  Garden: { ok: (d) => d.free(d.player) !== undefined && d.wilted(d.player).length > 0, run: (d) => { const n = d.player, [c] = d.wilted(n); d.me.grave.splice(d.me.grave.indexOf(c), 1); const e = d.rise(n, c, 'def', 'grave'); d.me.field[e.z].leaf = 1; return [e]; } },
  Dino: { aim: (d, m, z) => d.canAttack(z) && !m.twice, run: (d, z, m) => { m.twice = true; return []; } },
  Shadow: { ok: (d) => d.free(d.player) !== undefined && d.me.deck.some((c) => c.type === 'monster' && !d.tier(c)), run: (d) => {
    const l = d.me.deck, lamp = (x) => x.slug === 'chochinra', k = d.me.field.some((x) => x && lamp(x)) ? -1 : l.findIndex(lamp), [c] = l.splice(k >= 0 ? k : l.findIndex((x) => x.type === 'monster' && !d.tier(x)), 1), { p, z, slug } = d.rise(d.player, c, 'def', 'deck');
    Object.assign(d.me.field[z], { hidden: true, turned: false });
    return [{ e: 'summon', p, z, hidden: true, slug }];
  } },
  Candy: { ok: (d) => d.foe.field.some(Boolean), run: (d, z, m, n) => { for (const x of d.foe.field) if (x) grown(x, -n, -n); return [{ e: 'boost', p: 1 - d.player, by: -n }]; } },
  Clockwork: { ok: (d) => !d.foe.barred, run: (d) => { d.foe.barred = true; return []; } },
  Arcade: { ok: (d) => d.free(d.player) !== undefined && d.me.deck.length > 1 && !!d.spare('deck'), run: (d) => { const c = d.spare('deck'), e = d.rise(d.player, d.me.deck.splice(d.me.deck.indexOf(c), 1)[0], 'atk', 'deck'); delete d.me.field[e.z].late; return [e]; } },
  Racer: { aim: (d, m, z) => d.canAttack(z) && !d.direct(z), run: (d, z, m) => { m.past = true; return []; } },
  Band: { ok: (d) => all(d).length > 0, run: (d, z, m, n) => { const by = n * all(d).length; for (const x of all(d)) x.dash = (x.dash ?? 0) + by; return [{ e: 'boost', p: d.player, by }]; } },
  Western: { ok: (d) => d.top(1 - d.player) >= 0 && d.me.life > STYLES.Western.sign.n, run: (d, z, m, n) => { const heads = d.rnd() < 0.5, p = d.player; return [{ e: 'coin', p, heads }, ...(heads ? [d.destroy(1 - p, d.top(1 - p), 'spell')] : d.hurt(p, n))]; } },
  Topology: { ok: (d) => d.free(d.player) !== undefined && d.me.deck.some((c) => LOOPS[c.slug] === 1), run: (d) => { const out = [], l = d.me.deck; for (let k = 0; k < 2; k++) { const i = l.findIndex((c) => LOOPS[c.slug] === 1 && c.slug !== out[0]?.slug), i_ = i < 0 ? l.findIndex((c) => LOOPS[c.slug] === 1) : i; if (i_ >= 0 && d.free(d.player) !== undefined) out.push(d.rise(d.player, l.splice(i_, 1)[0], 'atk', 'deck')); } return out; } },
  Trooper: { aim: (d) => d.foe.field.some(open), run: (d, z) => { const q = 1 - d.player, two = d.ranks(q).slice(0, 2); return [d.destroy(d.player, z, 'tribute'), ...d.raze(two.map((t) => [q, t]))]; } },
  Bird: { ok: (d) => !d.foe.hushed && d.foe.field.some(open), run: (d) => {
    const q = 1 - d.player, out = []; d.foe.hushed = true;
    for (const [z, m] of d.foe.field.entries()) if (open(m) && m.pos === 'atk') { m.pos = 'def'; out.push({ e: 'position', p: q, z, pos: 'def', forced: true, slug: m.slug }); }
    return [...out, { e: 'hush', p: q }];
  } },
  Starship: { ok: (d) => !d.me.shield, run: (d) => { d.me.shield = true; return []; } },
  Puppy: { ok: (d) => all(d).length > 0 && d.me.deck.length > 1, run: (d, z, m, n) => DO.draw(d, d.player, Math.min(n, all(d).length)) },
  Egypt: { ok: (d) => d.side.some((s) => s.field.some(open)) && (d.top(d.player) >= 0 || d.me.life > STYLES.Egypt.sign.n), run: (d, z, m, n) => { // nobody dies of the price
    const two = [1 - d.player, d.player].map((p) => [p, d.top(p)]), bare = two.find(([, t]) => t < 0);
    return [...d.raze(two.filter(([, t]) => t >= 0)), ...(bare ? d.hurt(bare[0], n) : [])];
  } },
  Puppet: { mark: (d, m) => open(m), answer: () => true, run: (d, z, m, n, at) => d.feud(1 - d.player, at) },
  Hero: { ok: (d) => d.free(d.player) !== undefined && !!d.rookie(d.player), answer: () => false, run: (d) => d.rally(d.player) }, // set, it answers the fall of the hero, see after()
  Kitchen: { ok: (d) => d.lacks().length > 0, run: (d) => d.lacks().map((what) => { const l = d.me.deck, [card] = l.splice(l.findIndex((c) => (c.slug ?? c.kind) === what), 1); d.me.hand.push(card); return { e: 'draw', p: d.player, card }; }) },
  Norse: { ok: (d) => d.side.some((s) => s.field.some(Boolean)), run: (d) => d.raze([1 - d.player, d.player].flatMap((p) => [0, 1, 2, 3, 4].filter((q) => d.side[p].field[q]).map((q) => [p, q]))) },
};
// Powers that add to the ATK of a deck's own monsters as long as they work. z: the zone of the monster, or the one it would come to.
const LIFT = {
};

export class Duel {
  constructor(cards, deckA, deckB, seed = Date.now(), styles = []) {
    this.cards = Object.fromEntries(cards.map(knit).map((c) => [c.slug, c]));
    const roll = random(seed); this.rolls = 0;
    this.rnd = () => { this.rolls++; return roll(); };
    this.ids = 0;
    this.side = [deckA, deckB].map((d, i) => ({
      style: LIKE[styles[i]] ?? styles[i] ?? null, life: RULES.life, deck: this.shuffle(d.filter((c) => !c.extra).map((c) => ({ ...c, id: ++this.ids }))), hand: [],
      extra: d.filter((c) => c.extra).map((c) => ({ ...c, id: ++this.ids })), // fused monsters: open to their owner, never drawn
      field: Array(RULES.zones).fill(null), back: Array(RULES.zones).fill(null), ground: null, grave: [], summoned: false, count: 0, hushed: false, barred: false, shield: false, pulled: false, lost: false, due: [], tomb: Array(RULES.zones).fill(null), // tomb: who lies wrapped in a zone and blocks it
    }));
    this.turn = 0; this.player = 0; this.phase = 'main'; this.winner = null;
    this.chain = this.ask = null; this.minds = [null, null]; // see moment()
    for (const p of this.side) { // the opening hand always holds the deck's own spell; for both players alike a monster that can be summoned at once; and the card that calls the great ones
      const { first } = STYLES[p.style] ?? {}, star = p.deck.some((c) => c.slug === first) && first, want = [(c) => c.kind === 'way', (c) => c.type === 'monster' && !this.tier(c) && (!star || c.slug === star), (c) => c.kind === 'make'], at = () => want.map((f) => p.deck.findIndex(f));
      for (const k of [0, 1, 2]) { const i = at()[k], j = [4, 0, 1, 2, 3].find((x) => !at().includes(x)); if (i >= RULES.hand) [p.deck[i], p.deck[j]] = [p.deck[j], p.deck[i]]; }
      p.hand = p.deck.splice(0, RULES.hand + (p === this.side[1] ? RULES.second : 0)); // whoever goes second starts with one card more
    }
  }

  shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  get me() { return this.side[this.player]; }
  get foe() { return this.side[1 - this.player]; }
  info(m) { return this.cards[m.slug]; }
  bonus(side) { return Math.max(side.ground ? SPELLS.field.n : 0, side.home ?? 0); } // home: what the land gives a deck that is at home there (royale.js); it never adds up with the spell of the ground
  n(p) { return STYLES[this.side[p].style].n; }
  on(p) { return this.side[p].back.some((b) => b?.up && b.kind === 'way'); } // the deck's own spell lies on the table: only then its power works
  is(p, style) { return this.side[p].style === style && this.on(p); }
  atk(p, m) { return Math.max(0, this.info(m).atk + (m.plus ?? 0) + (m.dash ?? 0) + this.bonus(this.side[p]) + this.lift(p, m) + this.air(p, m) - this.marked(p, m)); }
  lift(p, m, z = this.side[p].field.indexOf(m)) { const f = LIFT[this.side[p].style]; return f && this.on(p) ? f(this, p, z) : 0; }
  beside(p, z) { const f = this.side[p].field; return z < 0 ? 0 : [z - 1, z + 1].filter((q) => f[q]).length; } // how many stand right beside this zone
  def(p, m) { return Math.max(0, this.info(m).defense + (m.guard ?? 0) + this.bonus(this.side[p]) - this.marked(p, m)); }
  // What open monsters do to the ATK of the others, on both sides.
  air(p, m) { let n = 0; for (const q of [0, 1]) for (const x of this.side[q].field) if (x && x !== m && !x.hidden) { const f = this.fx(x); if (f?.deed === (q === p ? 'aura' : 'dread')) n += q === p ? f.n : -f.n; else if (f?.deed === 'lord' && q === p && m.token) n += f.n; } return n; }
  fx(m) { return EFFECTS[m.slug]; } // what it can do
  has(m, deed) { return !!m && !m.hidden && this.fx(m)?.deed === deed; }
  marked(p, m) { const s = this.side[1 - p], by = s.mark === m.id && s.field.find((x) => this.has(x, 'mark')); return by ? this.fx(by).n * s.field.filter(Boolean).length : 0; } // what the guns of the fleet take from the one the flagship has marked
  // A monster's own effect, if this is its moment.
  fire(when, p, m, z, x) {
    const f = this.fx(m); if (f?.when !== when || this.winner !== null || !skillReady(this,p,m,f.condition)) return [];
    const out = this.owe(DO[f.deed](this, p, f.n, m, z, x), { p, slug: m.slug }); return out.length ? [{ e: 'effect', p, z, slug: m.slug }, ...out] : [];
  }
  // Cards behind the monsters are blown away.
  // list: their zones, 5 is the ground.
  blow(p, list) { list = list.filter((i) => (i === 5 ? this.side[p].ground : this.side[p].back[i])); if (!list.length) return []; // the card it was meant for may have been opened meanwhile
    const f = this.side[p], ground = list.includes(5); for (const i of list) { const { up, ...c } = i === 5 ? f.ground : f.back[i]; f.grave.push(c); if (i === 5) f.ground = null; else f.back[i] = null; }
    return [{ e: 'gale', p, n: list.length, at: [...list], ...(ground ? { ground } : {}) }];
  }
  // Where they lie, in the order in which an effect that chooses by itself takes them: set cards, open ones, the ground.
  behind(p) { const { back, ground } = this.side[p], n = (c) => (c.up ? 1 : 0); return [...[0, 1, 2, 3, 4].filter((i) => back[i]).sort((i, j) => n(back[i]) - n(back[j])), ...(ground ? [5] : [])]; }
  strike(p, m) { return this.atk(p, m); } // the ATK it attacks with
  tier(x) { const c = this.info(x); return STYLES[c.deck]?.ace ? 2 * isAce(c) : RULES.tributes(c.level); } // 0 small, 1 middle, 2 boss
  power(p, m) { return m.pos === 'atk' ? this.atk(p, m) : this.def(p, m); }

  // ---- turn
  begin() {
    const p = this.me;
    this.turn++; this.phase = 'main'; p.summoned = p.shield = p.pulled = false; this.studied = false; for (const s of this.side) s.called = s.lost = false;
    for (const m of p.field) if (m) { m.attacked = m.again = m.fought = m.used = m.calm = false; m.turned = false; }
    if (p.style === 'Garden') for (const m of p.field) if (m && !isAce(this.info(m))) m.leaf = 1; // whoever has stood since the last turn is in bloom
    if (!this.stood(this.player)) for (const m of p.field) if (m) delete m.column; // nothing to carry any more
    const back = this.alight(); if (!p.deck.length) return [...back, ...this.end(1 - this.player, 'deck')];
    const team = p.style === 'Sports', mask = this.is(this.player, 'Hero') && p.field.some(Boolean) && !p.hand.some((c) => c.kind === 'make') ? [p.grave, p.deck].find((l) => l.some((c) => c.kind === 'make')) : null; // the hero draws a change instead
    const [card] = team ? [] : mask ? mask.splice(mask.findIndex((c) => c.kind === 'make'), 1) : p.deck.splice(0, 1); if (card) p.hand.push(card);
    const out = [...back, ...(mask ? [{ e: 'style', p: this.player }] : []), ...(card ? [{ e: 'draw', p: this.player, card }] : [])];
    if (this.turn > 2 && p.deck.length >= RULES.spare && p.life <= this.foe.life && !p.field.some(Boolean) && this.foe.field.some(Boolean)) { const more = p.deck.shift(); p.hand.push(more); out.push({ e: 'draw', p: this.player, card: more, help: true }); } // help for whoever has lost the table, but not for the leader and not when the deck runs short
    out.push(...this.upkeep()); return this.winner === null && !this.ask ? [...out, ...this.draft()] : out;
  }
  // Sports: instead of drawing, the manager sees the next three different players of the deck. One is taken, the others go under the deck; so they come round again, and the spells stay on top for whatever draws a card.
  draft() {
    const n = this.player, p = this.me, seen = new Set(); if (p.style !== 'Sports') return []; const l = p.deck.filter((c) => c.type === 'monster' && !seen.has(c.slug) && seen.add(c.slug)).slice(0, STYLES.Sports.offer); if (!l.length) l.push(p.deck[0]);
    if (this.choice && this.minds[n] === 'ask' && l.length > 1) { this.ask = { p: n, when: 'draft', may: [], ids: l.map((c) => c.id) }; return [{ e: 'ask', ...this.ask }]; }
    return this.sign(l.map((c) => c.id), scout(this, l).id);
  }
  sign(ids, id) { const p = this.me, l = ids.map((x) => p.deck.splice(p.deck.findIndex((c) => c.id === x), 1)[0]), card = l.find((c) => c.id === id); p.deck.push(...l.filter((c) => c !== card)); p.hand.push(card); return [{ e: 'draw', p: this.player, card, draft: true }]; }
  // Two birds fly up together and are in the sky as one from now on: at the start of their owner's next turn the ace comes down where the first of them stood. from: the zones they left.
  takeOff(card, of) {
    const n = this.player, p = this.me, out = [{ e: 'style', p: n }], two = of.map(({ z }) => { const m = p.field[z]; this.unmark(n, m); p.field[z] = null; out.push({ e: 'soar', p: n, z, slug: m.slug, id: m.id }); return { slug: m.slug, id: m.id }; });
    p.extra.splice(p.extra.findIndex((c) => c.id === card.id), 1); p.sky = [...(p.sky ?? []), { m: { id: card.id, slug: card.slug, pos: 'atk', hidden: false, plus: 0, guard: 0, dash: 0, parts: two }, z: of[0].z, from: of.map((x) => x.z) }]; return [...out, ...this.after()];
  }
  // Whoever is in the air comes back at the start of its owner's turn: to its own zone, or to another; who finds none stays up.
  alight() {
    const p = this.me, n = this.player, up = p.sky ?? [], out = []; if (!up.length) return out; p.sky = [];
    for (const x of up) { const z = this.vacant(n, x.z) ? x.z : this.free(n); if (z === undefined) { p.sky.push(x); continue; } const m = { ...x.m, attacked: false, fought: false, used: false, calm: false, turned: false, again: false, stuck: 0 }; delete m.late; p.field[z] = m; out.push(x.from ? { e: 'summon', p: n, z, hidden: false, slug: m.slug, fuse: true, air: true } : { e: 'alight', p: n, z, slug: m.slug, id: m.id }); }
    return out;
  }
  // Aim was taken in the last turn: now the shots fall on those who still stand open, also if the ship itself is lost. z: the ship, or null.
  shots() {
    const n = this.player, l = this.me.aims ?? [], out = []; if (l.length) this.me.aims = [];
    for (const { id, by } of l) { const t = this.foe.field.findIndex((x) => x?.id === id && !x.hidden), z = this.me.field.findIndex((x) => x?.id === by && !x.hidden); if (t >= 0) out.push({ e: 'shot', p: n, z: z < 0 ? null : z, t, id, by }, this.destroy(1 - n, t, 'effect')); }
    return out;
  }
  // What the deck's own rule does at the start of the turn.
  upkeep() { const out = [...this.shots(), ...this.land()]; if (this.winner !== null) return out; out.push(...this.power1()); for (const [z, m] of this.me.field.entries()) if (m && !m.hidden) out.push(...this.fire('turn', this.player, m, z)); return [...out, ...this.after()]; } // after(): whoever fell or came just now has the same rights as in a turn
  power1() {
    const n = this.player, p = this.me, own = p.field.filter(Boolean);
    if (p.style === 'Trooper' && own.length && !this.stood(n)) return this.join(n, 'def', true); // they have held out: the next one lands
    return [];
  }
  // away: the cards you put away yourself if you hold more than six; what is still too much goes by worth.
  finish(away = []) {
    if (this.winner !== null) return [];
    const over = this.me.hand.length - RULES.most, l = [...new Set(away)];
    this.need(!l.length || (l.length <= over && l.every((id) => this.me.hand.some((c) => c.id === id))), 'You cannot put these away.');
    const p = this.player, own = this.me.field.filter(Boolean), out = []; for (let i = 0; i < over; i++) out.push(this.pay(p, l[i]));
    for (const m of own) { m.dash = 0; m.twice = m.past = false; if (m.stuck) m.stuck--; }
    this.me.hushed = this.me.barred = false;
    this.player = 1 - p;
    return [...out, { e: 'turn', p: this.player }, ...this.begin()];
  }
  canBattle() { return RULES.firstTurnBattle || this.turn > 1; }
  end(w, why) { this.winner = w; return [{ e: 'win', p: w, why }]; }
  // The free zone somebody comes to by itself: the middle first; those who fight side by side close up.
  vacant(p, z) { return !this.side[p].field[z] && !this.side[p].tomb[z]; }
  free(p) { const l = [2, 1, 3, 0, 4].filter((q) => this.vacant(p, q)); return this.side[p].style === 'Topology' ? l.sort((a, b) => this.beside(p, b) - this.beside(p, a))[0] : l[0]; }
  // The card that p misses least, from the hand.
  worst(p, ok = () => true) {
    const s = this.side[p], big = s.hand.filter((c) => c.type === 'monster' && this.tier(c)).length, room = s.field.filter(Boolean).length;
    const worth = (c, i) => { const again = s.hand.findIndex((x) => (x.slug ?? x.kind) === (c.slug ?? c.kind)) < i ? 15 : 0; return (c.kind === 'make' ? 55 : c.type === 'monster' && s.style === 'Kitchen' ? 48 : c.type === 'monster' ? this.info(c).atk / 60 + (this.tier(c) ? (room ? 12 : 0) - 9 * (big - 1) : 0) : c.kind === 'way' ? (this.on(p) ? 0 : 90) : c.kind === 'field' ? (s.ground ? 2 : 45) : { sign: 50, draw: 60, mend: 25, burn: 35 }[c.kind] ?? 42) - again; };
    return s.hand.reduce((b, c, i) => (ok(c) && (b < 0 || worth(c, i) < worth(s.hand[b], b)) ? i : b), -1);
  }
  // A card from the hand is given for something, or put away: this one, or the one that is missed least.
  pay(p, id) { const s = this.side[p], i = id === undefined ? this.worst(p) : s.hand.findIndex((c) => c.id === id), [card] = s.hand.splice(i, 1); s.grave.push(card); return { e: 'drop', p, card, own: true }; }
  // How many of your monsters it costs to bring this one.
  cost(card, p = this.player) { const c = this.info(card), n = STYLES[c.deck]?.ace ? 0 : RULES.tributes(c.level); return n && this.is(p, 'Dragon') && this.side[p].field.some((m) => m && !m.hidden && this.bonded(m.slug, card.slug)) ? 0 : n; }
  // The strongest dragon in p's deck whose rider stands open.
  dragon(p) { const s = this.side[p]; return s.deck.filter((c) => c.slug && s.field.some((m) => m && !m.hidden && this.bonded(m.slug, c.slug))).sort((a, b) => this.info(b).atk - this.info(a).atk)[0]; }
  bonded(rider, dragon) { return Object.values(NEEDS).some((l) => l[0] === rider && l[1] === dragon); }
  weight(m) { return this.fx(m)?.deed === 'double' && !m.token ? 2 : 1; } // some small ones count as two
  // Do these monsters of yours pay for it? None of them may be given up in vain.
  pays(card, zones) { const n = this.cost(card), w = zones.map((z) => this.weight(this.me.field[z])), sum = w.reduce((a, x) => a + x, 0); return sum >= n && w.every((x) => sum - x < n); }
  // A monster comes from the deck or the graveyard without a summon.
  rise(p, c, pos, from, z = this.free(p)) {
    this.side[p].field[z] = { id: c.id, slug: c.slug, pos, hidden: false, attacked: false, turned: true, plus: 0, guard: 0, ...this.late };
    return { e: 'rise', p, z, slug: c.slug, from };
  }
  // The servants a deck can call (role 'token' in index.json). As long as a deck has none of its own, the weakest of its small monsters stands in for them, at half its strength.
  servants(p) {
    const own = Object.values(this.cards).filter((c) => c.deck === this.side[p].style), l = own.filter((c) => c.role === 'token'), low = (c) => c.atk + c.defense;
    return l.length ? l : own.filter((c) => !c.extra && !RULES.tributes(c.level)).sort((a, b) => low(a) - low(b)).slice(0, 1);
  }
  // One of them rises on a free place, in defence. It is a monster like any other, but belongs to nobody's cards: when it leaves the table it is gone.
  servant(p) {
    const z = this.free(p), l = z === undefined ? [] : this.servants(p); if (!l.length) return [];
    const c = l[Math.floor(this.rnd() * l.length)], half = (n) => (c.role === 'token' ? 0 : -Math.round(n / 200) * 100);
    this.side[p].field[z] = { id: ++this.ids, slug: c.slug, pos: 'def', hidden: false, attacked: false, turned: true, plus: half(c.atk), guard: half(c.defense), token: true, ...this.late };
    return [{ e: 'summon', p, z, hidden: false, slug: c.slug, token: true }];
  }
  // Sports: who in your deck changes places with the one in zone z: the goalkeeper if none stands there, else the strongest other player; or -1. Who is stuck stays.
  bench(z) {
    const { deck, field } = this.me, m = field[z], { first } = STYLES.Sports; if (!m || m.stuck || this.tier(m)) return -1; const k = field.some((x) => x?.slug === first) ? -1 : deck.findIndex((c) => c.slug === first); if (k >= 0) return k;
    return deck.reduce((b, c, i) => (c.slug && c.slug !== m.slug && c.slug !== first && (b < 0 || this.info(c).atk > this.info(deck[b]).atk) ? i : b), -1);
  }
  swap(z, i, pos, n = this.player) { // a monster goes under its owner's deck, card i of the deck takes its place
    const p = this.side[n], m = p.field[z], [c] = p.deck.splice(i, 1);
    this.unmark(n, m); p.field[z] = null; this.stow(n, 'deck', { type: 'monster', slug: m.slug, id: m.id });
    return [{ e: 'destroy', p: n, z, slug: m.slug, why: 'return', ...(m.hidden ? { hidden: true } : {}) }, this.rise(n, c, pos, 'deck', z)];
  }
  // Myth: the fallen statues of p, the best wall first; and the zones of his columns.
  ruins(p) { return this.side[p].grave.filter((c) => c.type === 'monster' && !isAce(this.info(c))).sort((a, b) => this.info(b).defense - this.info(a).defense); }
  wilted(p) { return this.side[p].grave.filter((c) => c.type === 'monster' && !isAce(this.info(c))).sort((a, b) => this.info(b).atk - this.info(a).atk); } // Garden: the fallen plants, the strongest first
  columns(p) { return [0, 1, 2, 3, 4].filter((z) => this.side[p].field[z]?.column); }
  // Clockwork: where the hand would stand if this gear went into the clock now ({ z } or { id }): 1 to 12, or null if it cannot.
  winds({ z, id }) {
    const s = this.me, m = s.style !== 'Clockwork' || s.pulled || s.barred || this.winner !== null || !s.extra.length || this.stood(this.player) ? null : z === undefined ? s.hand.find((c) => c.slug && c.id === id) : s.field[z]; if (!m || m.token) return null;
    const { n: full } = STYLES.Clockwork, n = s.count + this.info(m).level; return n > full ? n - full : n < full || this.recipe(s.extra[0], undefined, this.player, [z === undefined ? { id } : { z }]).ok ? n : null;
  }
  // Once a turn a gear goes into the clock and to the graveyard.
  wind(x) {
    const now = this.winds(x), n = this.player, p = this.me; this.need(now !== null, 'You cannot wind the clock with that now.'); if (now === STYLES.Clockwork.n) return this.call(p.extra[0].id, [x]);
    p.pulled = true; p.count = now; const e = x.z === undefined ? { ...this.pay(n, x.id), part: true } : this.destroy(n, x.z, 'fuse'); return [{ ...e, wind: true }, { e: 'count', p: n, now }, ...this.after()];
  }
  // Twelve o'clock: the last gear goes in, and he stands there. Then the clock begins again.
  strikes(card, of) { const p = this.player; this.me.pulled = true; this.me.count = 0; return [{ e: 'count', p, now: STYLES.Clockwork.n }, ...this.become(card, of), { e: 'count', p, now: 0, out: true }]; }
  // Undead: where the next pupil of p comes from, and which card it is.
  pupil(p, from) { for (const k of from) { const l = this.side[p][k], c = l.find((x) => x.slug && this.info(x).level === 1); if (c && (k !== 'deck' || l.length > 1)) return [k, c]; } return null; }
  // A set monster turns over.
  reveal(p, m) { if (!m.hidden) return []; m.hidden = false; delete m.known; return this.fire('flip', p, m, this.side[p].field.indexOf(m)); }
  // The Night Parade: whoever pays and lies face-down turns over first, from left to right, each with its trick. If that ends the duel, nobody comes.
  parade(card, of) {
    const n = this.player, out = []; for (const z of of.map((x) => x.z).sort((a, b) => a - b)) { const m = this.me.field[z]; if (m.hidden) out.push({ e: 'position', p: n, z, pos: m.pos, slug: m.slug, forced: true }, ...this.reveal(n, m)); if (this.winner !== null) return out; }
    return [...out, ...this.become(card, of)];
  }
  // It turns face-down in defence, and not back again in this turn. known: both have seen what it is.
  veil(p, z) { const m = this.side[p].field[z]; m.hidden = m.known = m.turned = true; m.pos = 'def'; return { e: 'position', p, z, pos: 'def', hidden: true, slug: m.slug }; }
  // Zone of the open monster with the highest ATK, not above max; -1 if there is none. Nobody but its owner knows what a face-down one is.
  top(p, max = Infinity) { const f = this.side[p].field; return f.reduce((b, m, q) => (m && !m.hidden && this.atk(p, m) <= max && (b < 0 || this.atk(p, m) > this.atk(p, f[b])) ? q : b), -1); }
  // The zones of the open monsters, the one with the highest ATK first.
  ranks(p) { const f = this.side[p].field, a = f.map((m) => (open(m) ? this.atk(p, m) : -1)); return [0, 1, 2, 3, 4].filter((z) => open(f[z])).sort((x, y) => a[y] - a[x]); }
  need(ok, why) { if (!ok) throw new Error(why); }

  // ---- the same duel on two screens: plain data in, and a short sum of the whole state to compare
  // One move of the player whose turn it is: { a: 'summon', id, hidden, tributes, to (the zone, if chosen) } | { a: 'play', id, z, at (see marks), as (what a spell brings from beside the deck, see makes), tributes and ids (who pays for it, as in 'call') } | { a: 'attack', z, t }
  // | { a: 'turn', z } | { a: 'set', id } | { a: 'power', z, at, and what is given for it: id a card, tributes a monster } | { a: 'split', z (the kitchen takes this dish apart) } | { a: 'call', as (the ace beside the deck), tributes and ids (who pays, zones and cards of the hand; without them the duel chooses) } | { a: 'wind', z or id (the gear that goes into the clock) } | { a: 'finish', ids (put away, if there are too many) },
  // and { a: 'answer', z, id (the card given for it) } of the player who is asked. With p, the move is refused unless it is that player's turn. A bad move throws and changes nothing.
  do({ a, p, id, z, t, at, as, ids, hidden, tributes, to } = {}) {
    const zone = (q) => Number.isInteger(q) && q >= 0 && q < RULES.zones;
    this.need(this.winner === null, 'The duel is over.');
    if (a === 'answer') { this.need(this.ask && (p === undefined || p === this.ask.p), 'There is nothing to answer.'); return this.answer(z ?? null, id); }
    this.need(!this.ask, 'The rival is asked first.');
    this.need(p === undefined || p === this.player, 'It is not your turn.');
    if (a === 'set') return this.set(id);
    const given = () => { const g = tributes ?? [], h = ids ?? []; this.need(Array.isArray(g) && g.every(zone) && Array.isArray(h), 'There is no such zone.'); return g.length || h.length ? [...g.map((q) => ({ z: q })), ...h.map((q) => ({ id: q }))] : undefined; };
    if (a === 'call') return this.call(as, given());
    if (a === 'summon') { const g = tributes ?? []; this.need(Array.isArray(g) && g.every(zone) && (to === undefined || to === null || zone(to)), 'There is no such zone.'); return this.summon(id, { hidden: hidden === true, tributes: g, zone: to ?? undefined }); }
    if (a === 'play') { this.need(z === undefined || z === null || zone(z), 'There is no such zone.'); return this.play(id, z ?? undefined, at ?? undefined, as ?? undefined, given()); }
    if (a === 'power') { const g = tributes ?? []; this.need(zone(z) && Array.isArray(g) && g.every(zone), 'There is no such zone.'); return this.start(z, { id, give: g[0], at: at ?? undefined }); }
    if (a === 'attack') { this.need(zone(z) && (t === undefined || t === null || zone(t)), 'There is no such zone.'); return this.attack(z, t ?? null); }
    if (a === 'wind') { this.need(z === undefined || z === null || zone(z), 'There is no such zone.'); return this.wind(z === undefined || z === null ? { id } : { z }); }
    if (a === 'split') { this.need(zone(z), 'There is no such zone.'); return this.split(z); }
    if (a === 'dock') { this.need(zone(z), 'There is no such zone.'); return this.dock(id, z); }
    if (a === 'turn') { this.need(zone(z), 'There is no such zone.'); return this.turnTo(z); }
    this.need(a === 'finish' && (ids === undefined || Array.isArray(ids)), 'Unknown move.');
    return this.finish(ids);
  }
  check() {
    const s = JSON.stringify([this.turn, this.player, this.phase, this.winner, !!this.studied, this.rolls, this.ask, this.chain, this.side]);
    let h = 0x811c9dc5, g = 0x9e3779b9;
    for (let i = 0; i < s.length; i++) { h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0; g = Math.imul(g ^ h, 0x85ebca6b) >>> 0; }
    return (h * 0x100000 + (g >>> 12)).toString(36);
  }

  // ---- cards are played before the battle and after it; whoever arrives after the first attack waits until the next turn
  feeds(zones, card) { return this.tier(card) < 2 ? [] : zones.map((z) => this.me.field[z]).filter((m) => this.fx(m)?.when === 'given').map((m) => m.slug); } // who strengthens the giant he is given up for
  feast(slugs, z) { return slugs.flatMap((slug) => { const f = EFFECTS[slug]; return [{ e: 'effect', p: this.player, z, slug }, ...DO[f.deed](this, this.player, f.n, this.me.field[z], z)]; }); }
  get late() { return this.phase === 'battle' ? { late: this.turn } : {}; }
  // A card goes back to the hand or the deck; a fused monster always to its own place, and a servant is gone.
  stow(p, where, c) { const s = this.side[p]; if (c.type === 'monster' && (this.info(c).extra || LOOPS[c.slug] > 3)) s.extra.push({ ...c, extra: true }); else s[where].push(c); }
  bounce(p, z) { const { hidden, token } = this.side[p].field[z], e = this.destroy(p, z, 'return'), g = this.side[p].grave; if (!token) for (const c of [g.pop(), ...(e.under ? [g.pop()] : [])]) this.stow(p, 'hand', c); return hidden ? { ...e, hidden } : e; }
  // ---- calling the great ones with the deck's own card: see CALL. Everything the screen and the computer want to know about it is in recipe().
  brings(k) { return k === 'make'; }
  // What this one is made of just now: of, a list of { z } from p's table and { id } from the hand; missing, the slugs of what is not there; ok, whether it can be called.
  // why: what else is in the way: 'turn' (an ace comes from its owner's second turn on), 'one' (it stands there already), 'barred', 'room'. given: who is to pay, if the player has chosen them himself.
  recipe(card, z, p = this.player, given) {
    const s = this.side[p], way = CALL[STYLES[s.style]?.call], { of, missing, stay } = way.from(this, card, p, z, given), room = (!stay && of.some((x) => x.z !== undefined)) || this.free(p) !== undefined, ace = isAce(this.info(card));
    const why = this.turn < 3 && (ace || STYLES[s.style].great?.includes(card.slug)) ? 'turn' : ace && this.stood(p) ? 'one' : s.barred ? 'barred' : missing.length || room ? undefined : 'room';
    return { card, of, missing, ...(why ? { why } : {}), ok: !missing.length && !why && this.winner === null && s.life > this.fee(card) && (!this.asks(card) || s.hand.length > 1) };
  }
  stood(p) { const s = this.side[p]; return [...s.field, ...(s.sky ?? []).map((x) => x.m)].some((m) => m && isAce(this.info(m))); } // there is never more than one ace on a side
  // The aces that can be called now without a card, and that move itself. given: zones and cards of the hand that pay, or by itself, see offer().
  hails() { return CALL[STYLES[this.me.style]?.call]?.free ? this.calls().filter((x) => x.ok) : []; }
  call(as, given) {
    const way = CALL[STYLES[this.me.style]?.call], card = way?.free && this.me.extra.find((c) => c.id === as); this.need(card, 'Nobody of that kind waits there.');
    const x = this.recipe(card, undefined, this.player, given); this.need(x.ok, 'You cannot call it now.'); return way.run(this, card, x.of);
  }
  // Who pays for the ace of p: whoever has attacked first, then from the hand, then the weakest. given: only these, and all of them.
  offer(p, given) {
    const s = this.side[p], price = OFFER[s.style](this, p, given), { seats, hand = 0, yard, first, stay } = price, of = [], missing = []; let left = hand; if (!seats) return price;
    const l = [...s.field.flatMap((m, z) => (m && (!m.token || price.tokens) && !isAce(this.info(m)) ? [{ z, m, slug: m.slug, cost: (m.attacked ? 0 : 1e5) + this.atk(p, m) }] : [])), ...(hand ? s.hand.filter((c) => c.slug).map((c) => ({ id: c.id, slug: c.slug, cost: 5e4 + this.info(c).atk })) : []), ...(yard === undefined ? [] : this.side[yard].grave.filter((c) => c.slug && !isAce(this.info(c))).map((c) => ({ id: c.id, slug: c.slug, yard, cost: this.info(c).atk })))].map((x) => (first ? { ...x, cost: first(this, x) } : x)).filter((x) => !given || given.some((y) => y.z === x.z && y.id === x.id)).sort((a, b) => a.cost - b.cost);
    for (const [i, fits] of seats.entries()) {
      const k = l.findIndex((x) => (fits.yard ? x.yard !== undefined : x.yard === undefined && (x.z !== undefined || (i > 0 && left > 0))) && fits(this.info(x), x.m)); if (k < 0) { missing.push(fits); continue; } const [x] = l.splice(k, 1); if (x.id !== undefined && x.yard === undefined) left--; of.push(x);
    }
    const folk = (q) => { const { style } = this.side[q]; return Object.values(this.cards).filter((c) => c.deck === (style === 'Arcade' ? 'Pixel' : style) && !isAce(c)); }, had = of.map((x) => x.slug); // what is missing is told by those of the deck that would fill it
    // An empty zone, a repeat or an absent card never entered the candidate list. Count every selection.
    const unused = given && (l.length || given.length !== of.length);
    return { of: unused ? [] : of.map(plainly), missing: (unused ? seats : missing).map((fits) => { const kin = fits.yard ? folk(yard) : folk(p), slug = (kin.find((c) => fits(c) && !had.includes(c.slug)) ?? kin.find((c) => fits(c)) ?? {}).slug; had.push(slug); return slug; }), stay };
  }
  // Another one pays instead: x takes the place of the first of them for whom that is right. Null: he cannot pay.
  trade(card, of, x) {
    // Only offers accept individual swaps. A fixed fusion recipe always picks its own copies.
    if (STYLES[this.me.style]?.call === 'fusion') return null;
    for (let i = of.length - 1; i >= 0; i--) {
      const g = of.map((y, k) => (k === i ? x : y));
      if (this.recipe(card, undefined, this.player, g).ok) return g;
    }
    return null;
  }
  // Somebody is taken out of p's graveyard and goes back into his deck, underneath.
  unearth(p, id) { const g = this.side[p].grave, [c] = g.splice(g.findIndex((x) => x.id === id), 1); this.stow(p, 'deck', c); return { e: 'offer', p, id, slug: c.slug, yard: true }; }
  // They pay, and the ace stands where the first of them stood. keep: they are its fuel from now on (m.parts), otherwise they lie in the graveyard.
  become(card, of, keep) {
    const n = this.player, p = this.me, z = of.find((x) => x.z !== undefined)?.z ?? this.free(n), out = [], in_ = []; p.extra.splice(p.extra.findIndex((c) => c.id === card.id), 1);
    for (const x of of) { const k = p.grave.length; out.push(x.z === undefined ? { ...this.pay(n, x.id), part: true } : this.destroy(n, x.z, 'fuse')); if (keep) { in_.push(...p.grave.splice(k).map(({ id, slug }) => ({ slug, id }))); out.at(-1).kept = true; } }
    p.field[z] = { id: card.id, slug: card.slug, pos: 'atk', hidden: false, attacked: false, turned: true, plus: 0, guard: 0, dash: 0, ...(keep ? { parts: in_ } : {}), ...(STYLES[p.style].quick ? {} : this.late) }; if (keep) for (const c of in_) grown(p.field[z], ...this.adds(n, c));
    return [...out, { e: 'summon', p: n, z, hidden: false, slug: card.slug, fuse: true }, ...this.moment({ when: 'summon', z })];
  }
  calls(p = this.player) { const way = CALL[STYLES[this.side[p].style]?.call]; return way ? way.who(this, p).map((c) => this.recipe(c, undefined, p)) : []; }
  canMake(card, k = 'make', z) { return this.brings(k) && !!CALL[STYLES[this.me.style]?.call] && this.recipe(card, z).ok; }
  makes(k = 'make') { return this.brings(k) ? this.calls().filter((x) => x.ok).map((x) => x.card) : []; }
  make(card, z, given) { const { of, missing, why } = this.recipe(card, z, this.player, given); return missing.length || why ? [] : CALL[STYLES[this.me.style].call].run(this, card, of, given); } // what it needs may have gone while the spell was being answered
  // What can go into something greater, in the order in which it is taken: the table before the hand, but nobody who could still strike in this battle; of equals the plainest.
  // given: only these, chosen by the player.
  stuff(p, given) {
    const s = this.side[p], late = p === this.player && this.phase === 'battle', atk = (c) => this.info(c).atk / 10;
    return [...s.field.flatMap((m, z) => (m && !m.token ? [{ z, slug: m.slug, of: m.of, cost: (late && !m.attacked ? 2000 : 0) + atk(m) }] : [])), ...s.hand.filter((c) => c.slug).map((c) => ({ id: c.id, slug: c.slug, cost: 1000 + atk(c) }))].filter((x) => !given || given.some((y) => y.z === x.z && y.id === x.id)).sort((a, b) => a.cost - b.cost);
  }
  // Certain ones (NEEDS). A smaller dish that is part of the greater goes in whole.
  joins(card, p, given) {
    const all_ = this.info(card).needs, need = [...all_], of = [], take = (l) => { const rest = [...need]; for (const x of l) { const i = rest.indexOf(x); if (i < 0) return false; rest.splice(i, 1); } need.splice(0, need.length, ...rest); return true; }, l = this.stuff(p, given);
    for (const x of l.filter((y) => y.of).sort((a, b) => b.of.length - a.of.length)) if (x.of.length < all_.length && take(x.of.map((c) => c.slug))) of.push(x);
    for (const x of l) if (!x.of && take([x.slug])) of.push(x);
    // During battle a fresh monster usually stays. On a full table its copy in the hand can stay instead.
    if (!need.length && of.every((x) => x.z === undefined) && this.free(p) === undefined) {
      const field = l.find((x) => x.z !== undefined && !x.of && all_.includes(x.slug));
      if (field) of[of.findIndex((x) => x.slug === field.slug)] = field;
    }
    const at = (x) => all_.indexOf(x.of ? x.of[0].slug : x.slug); if (given && of.length !== given.length) return { of: [], missing: [...all_] }; // somebody would be given in vain
    return { of: of.sort((a, b) => at(a) - at(b)).map(plainly), missing: need };
  }
  // Any whose loops add up to his (LOOPS): as few as possible. What is missing is told by the plainest dragons that would fill it.
  ties(card, p, given) {
    const n = LOOPS[card.slug], best = [{ cost: 0, of: [] }], field = this.side[p].field.every((_, z) => !this.vacant(p, z)) ? [] : null;
    // On a full table also keep the cheapest way to reach each sum using at least one field card.
    const add = (list, s, b, x) => { if (!b) return; const cost = b.cost + 1e4 + x.cost; if (!(list[s]?.cost <= cost)) list[s] = { cost, of: [...b.of, x] }; };
    for (const x of this.stuff(p, given)) {
      const v = LOOPS[x.slug];
      if (v < n) for (let s = n; s >= v; s--) {
        add(best, s, best[s - v], x);
        if (field) add(field, s, (x.z === undefined ? field : best)[s - v], x);
      }
    }
    if (field?.[n] && best[n].of.every((x) => x.z === undefined)) best[n] = field[n];
    let has = n; while (!best[has]) has--; const missing = []; for (let gap = n - has; gap > 0;) { const [slug, v] = Object.entries(LOOPS).filter(([k, y]) => this.cards[k] && y <= gap && y < n && y < 4).at(-1); missing.push(slug); gap -= v; }
    if (given && !missing.length && best[has].of.length !== given.length) return { of: [], missing: [Object.keys(LOOPS)[0]] };
    return { of: best[has].of.sort((a, b) => LOOPS[b.slug] - LOOPS[a.slug]).map(plainly), missing };
  }
  // The hero who takes this form: the one in zone z, or by itself one who can still strike.
  mask(card, p, z) {
    const { deck } = this.info(card), { field } = this.side[p], q = [0, 1, 2, 3, 4].filter((x) => field[x] && this.info(field[x]).deck === deck && (z === undefined || x === z)).sort((a, b) => !!field[a].attacked - !!field[b].attacked || a - b)[0];
    return q === undefined ? { of: [], missing: [Object.values(this.cards).find((c) => c.deck === deck && !c.extra).slug] } : { of: [{ z: q }], missing: [] };
  }
  dish(x) { const { deck, slug } = this.info(x); return LOOPS[slug] > 1 || (deck === 'Kitchen' && !!this.info(x).needs); } // it holds what it is made of (m.of) until it falls or is taken apart
  // They become one, from the table and from the hand. It stands where one of them stood.
  merge(card, of) {
    const n = this.player, p = this.me, was = [...p.field], keep = this.dish(card), own = of.flatMap((x) => x.z ?? []), fed = this.feeds(own, card), out = [], in_ = []; p.extra.splice(p.extra.findIndex((c) => c.id === card.id), 1);
    for (const x of of) {
      if (x.z === undefined) { out.push({ ...this.pay(n, x.id), part: true, ...(keep ? { kept: true } : {}) }); if (keep) in_.push(p.grave.pop()); continue; }
      const k = p.grave.length, m = was[x.z]; out.push({ ...this.destroy(n, x.z, 'fuse'), ...(keep ? { kept: true } : {}) }); if (!keep) continue;
      const self = p.grave.splice(k).at(-1); if (!m.of) in_.push(self); else if (LOOPS[card.slug]) in_.push({ ...self, extra: true, of: m.of }); else { p.extra.push({ ...self, extra: true }); in_.push(...m.of); }
    }
    const z = own.sort((a, b) => (LOOPS[card.slug] ? this.beside(n, b) - this.beside(n, a) : 0) || a - b)[0] ?? this.free(n);
    p.field[z] = { id: card.id, slug: card.slug, pos: 'atk', hidden: false, attacked: false, turned: true, plus: 0, guard: 0, dash: 0, ...(keep ? { of: in_ } : {}), ...this.late };
    return [...out, { e: 'summon', p: n, z, hidden: false, slug: card.slug, fuse: true }, ...this.feast(fed, z), ...this.moment({ when: 'summon', z })];
  }
  // ---- taking apart
  canSplit(z) { const m = this.me.field[z]; return (this.is(this.player, 'Kitchen') || (this.is(this.player, 'Topology') && this.free(this.player) !== undefined)) && !this.me.pulled && this.winner === null && open(m) && !!m.of; }
  split(z) { // on its own place and the free ones; who finds none goes to the hand, a smaller knot among them to its own place and its dragons to the hand
    this.need(this.canSplit(z), 'You cannot take that apart now.'); const n = this.player, p = this.me, { pos, of } = p.field[z], k = p.grave.length, out = [{ ...this.destroy(n, z, 'split'), kept: true }]; p.pulled = true;
    const home = ({ of: in_, ...c }) => { if (in_) { p.extra.push({ ...c, extra: true }); in_.forEach(home); } else { this.stow(n, 'hand', c); if (p.hand.includes(c)) out.push({ e: 'draw', p: n, card: c }); } };
    p.extra.push({ ...p.grave.splice(k).at(-1), extra: true }); for (const c of of) { const to = p.field[z] ? [z - 1, z + 1].find((q) => q >= 0 && q < RULES.zones && this.vacant(n, q)) ?? this.free(n) : z; if (to === undefined) home(c); else { out.push(this.rise(n, c, pos, 'split', to)); if (c.of) p.field[to].of = c.of; } } return out;
  }
  // What brings the cook closest to the next dish, out of the deck: the card that cooks, if he holds none; then what the best dish within reach still lacks, then whatever he has none of.
  lacks() {
    const n = STYLES.Kitchen.sign.n, p = this.me, left = p.deck.filter((c) => c.slug).map((c) => c.slug), had = [...p.hand, ...p.field.flatMap((m) => m?.of ?? m ?? [])].map((c) => c.slug), out = !p.hand.some((c) => c.kind === 'make') && p.deck.some((c) => c.kind === 'make') ? ['make'] : [], want = (slug) => { const i = left.indexOf(slug); if (i >= 0 && out.length < n) { left.splice(i, 1); out.push(slug); } };
    const short_ = (needs) => { const h = [...had]; return needs.filter((slug) => { const i = h.indexOf(slug); if (i < 0) return true; h.splice(i, 1); return false; }); };
    const near = p.extra.filter((c) => this.dish(c)).map((c) => ({ up: this.info(c).atk, l: short_(this.info(c).needs) })).filter((x) => x.l.length && x.l.length <= n - out.length && x.l.every((slug) => left.includes(slug))).sort((a, b) => b.up - a.up)[0];
    near?.l.forEach(want); const most = Object.values(NEEDS).filter((l) => l[0] === 'bun').sort((a, b) => b.length - a.length).find((l) => p.extra.some((c) => NEEDS[c.slug] === l)); had.push(...out); if (most) short_(most).forEach(want); for (const slug of [...new Set(left)]) if (!had.includes(slug) && !out.includes(slug)) want(slug); [...left].forEach(want); return out;
  }
  // ---- another shape of the hero (role 'form')
  asks(card) { const f = EFFECTS[card.slug]; return f?.cost === 'card' && f.when !== 'main'; } // a card of the hand, the one that is missed least
  fee(card) { const f = EFFECTS[card.slug]; return f?.cost === 'life' && f.when !== 'main' ? f.pay : 0; } // the life it costs to bring it
  change(card, q, id) { // id: the card of the hand that goes with it, if the player has chosen one
    const n = this.player, p = this.me, fee = this.fee(card), out = fee ? this.owe(this.hurt(n, fee), { p: n, slug: card.slug }) : []; if (this.asks(card) && p.hand.length) out.push(this.pay(n, p.hand.some((c) => c.id === id) ? id : undefined)); p.extra.splice(p.extra.indexOf(card), 1);
    // the same hero: his strength from cards, his position and what he has done stay with him
    const m = p.field[q], left = this.fx(m)?.when === 'leave' ? { ...m } : null, was = { type: 'monster', slug: m.slug, id: m.id }; if (this.info(m).extra) p.extra.push({ ...was, extra: true }); else m.under = was;
    this.unmark(n, m); Object.assign(m, { id: card.id, slug: card.slug, hidden: false }); delete m.known; out.push({ e: 'summon', p: n, z: q, hidden: false, slug: card.slug, form: was.slug }); if (left) out.push(...this.fire('leave', n, left, q)); return [...out, ...this.moment({ when: 'summon', z: q })];
  }
  novice(c) { return c.type === 'monster' && !this.info(c).extra; } // the plain hero
  // Last Stand: he comes to p's side, ready to strike in his own turn, on guard in the rival's.
  rally(p) {
    const s = this.side[p], l = this.rookie(p), [c] = l.splice(l.findIndex((x) => this.novice(x)), 1), by = STYLES.Hero.sign.n * s.grave.filter((x) => x.type === 'monster' && this.info(x).role === 'form').length, e = this.rise(p, c, p === this.player ? 'atk' : 'def', l === s.grave ? 'grave' : l === s.deck ? 'deck' : 'hand'), h = s.field[e.z];
    delete h.late; grown(h, by); return [e, ...(by ? [{ e: 'boost', p, by, z: e.z }] : [])];
  }
  // Whatever brought a dragon rider down: the rider lands on his feet where it stood, or on a free place. The sharks in the belly of a fallen one swim free; whoever finds no place is lost.
  land() { return this.side.flatMap((s, p) => { const l = s.thrown ?? []; delete s.thrown; return l.flatMap(({ slug, z, c }) => { if (c) { if (this.free(p) !== undefined) { return [this.rise(p, c, 'def', 'belly')]; } s.grave.push(c); return []; } const at = this.vacant(p, z) ? z : this.free(p), out = at === undefined ? [] : DO.land(this, p, 0, { slug }, at); return out.length ? [{ e: 'effect', p, z: at, slug }, ...out] : out; }); }); }
  // A hero was destroyed and everything else is done: a set Last Stand may bring him back.
  after() {
    if (this.winner !== null || this.ask || this.chain) return [];
    const down = this.land(); if (down.length) return [...down, ...this.after()];
    for (const p of [1 - this.player, this.player]) while (this.side[p].due.length) { // somebody may come, and his owner chooses who
      const l = this.comers(p, ...this.side[p].due.shift()); if (!l.length) continue; if (l.length === 1) return [this.fetch(p, l[0]), ...this.after()];
      this.ask = { p, when: 'pick', may: [], ids: l.map((c) => c.id) }; return [{ e: 'ask', ...this.ask }];
    }
    for (const p of [1 - this.player, this.player]) { const s = this.side[p]; if (!s.lost) continue; s.lost = false; if (this.free(p) !== undefined && this.rookie(p) && s.back.some((b) => b && !b.up && b.kind === 'sign')) { this.chain = { when: 'fall', p, links: [] }; return this.next(p); } }
    return [];
  }
  // Small monsters that may come to p from the deck (n: up to this ATK) or the graveyard (not: who has just fallen), one of each kind, the best first.
  comers(p, from, n = Infinity, not) {
    const seen = new Set(), v = (c) => (from === 'deck' ? this.info(c).atk : this.info(c).defense), l = this.free(p) === undefined ? [] : this.side[p][from].filter((c) => c.type === 'monster' && c.id !== not && !this.tier(c) && !this.info(c).extra && (from !== 'deck' || this.info(c).atk <= n));
    return l.sort((a, b) => v(b) - v(a)).filter((c) => !seen.has(c.slug) && seen.add(c.slug));
  }
  fetch(p, c) { const from = this.side[p].deck.includes(c) ? 'deck' : 'grave', l = this.side[p][from]; l.splice(l.indexOf(c), 1); return this.rise(p, c, 'def', from); }
  // choice: a screen that can show { when: 'pick', ids } sets it; without it, and for the computer, the best comes by itself.
  bid(p, from, n, not) { const l = this.comers(p, from, n, not); if (!l.length) return []; if (this.choice && this.minds[p] === 'ask' && l.length > 1) { this.side[p].due.push([from, from === 'deck' ? n : null, not]); return [{ e: 'choose', p, from }]; } return [this.fetch(p, l[0])]; }
  rookie(p) { const { grave, deck, hand } = this.side[p]; return [grave, ...(deck.length > 1 ? [deck] : []), hand].find((l) => l.some((c) => this.novice(c))); } // where the next one waits
  canSummon(card) {
    if (card.type !== 'monster' || this.winner !== null) return false;
    if (this.me.summoned) return false;
    const cost = this.cost(card), have = this.me.field.filter(Boolean);
    return cost ? have.reduce((n, m) => n + this.weight(m), 0) >= cost : this.free(this.player) !== undefined;
  }
  openly(card) { return !this.me.barred && !this.me.summoned; } // may it be summoned face-up, or only set?
  // hidden: set face-down in defence; a player who is barred can do nothing else. tributes: zones of your own monsters to give up.
  summon(id, { hidden = false, tributes = [], zone } = {}) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), card = p.hand[i];
    this.need(card && this.canSummon(card), 'You cannot summon that now.'); this.need(hidden || this.openly(card), 'You can only set it this turn.');
    const cost = this.cost(card), pick = [...new Set(tributes)];
    this.need(pick.every((z) => p.field[z]) && this.pays(card, pick), `This costs ${cost} of your monsters: choose them.`);
    this.need(zone === undefined || this.vacant(this.player, zone) || pick.includes(zone), 'That zone is taken.');
    const fed = this.feeds(pick, card), out = pick.map((z) => this.destroy(this.player, z, 'tribute'));
    const z = zone ?? this.free(this.player);
    this.need(z !== undefined && !p.field[z], 'That zone is taken.');
    p.hand.splice(i, 1); p.summoned = true;
    p.field[z] = { id: card.id, slug: card.slug, pos: hidden ? 'def' : 'atk', hidden, attacked: false, turned: true, plus: 0, guard: 0, dash: 0, ...this.late };
    out.push({ e: 'summon', p: this.player, z, hidden, slug: card.slug }, ...this.feast(fed, z));
    return hidden ? [...out, ...this.after()] : [...out, ...this.moment({ when: 'summon', z })];
  }
  // ---- answers. Something happens that the other side may answer with a card it has set; that card may be answered in its turn, and so on. Then the last one works first.
  // chain: { when, links: the cards opened so far, as { p, kind } }, and with it when: 'summon' z, who arrived | 'attack' z, who attacks the zone t (null: the player) | 'spell' card, z, at as in play() | 'set' z, where the card lies now
  moment(what) { this.chain = { ...what, links: [] }; return this.next(1 - this.player); }
  // Which of p's set cards fit now.
  replies(p) {
    const { when, z, t, card, links } = this.chain, s = this.side[p], m = this.me.field[z], x = when === 'attack' && t !== null ? s.field[t] : null, deny = s.hand.length > 0;
    const fit = links.length ? { deny } : when === 'fall' ? { sign: true } : when === 'spell' ? { deny, bolt: card.kind === 'field' || !!spellOf(card.kind, this.me.style).stay } : when === 'set' ? { bolt: true }
      : when === 'summon' ? { dusk: true, pit: this.atk(this.player, m) >= SPELLS.pit.n } : { dusk: true, mirror: true, hush: true, equip: !!x && !x.hidden && x.pos === 'atk', sign: !!SIGN[s.style]?.answer?.(this) };
    return s.back.map((b, i) => i).filter((i) => s.back[i] && !s.back[i].up && fit[s.back[i].kind]);
  }
  // Now p may answer. minds[p]: how. A function decides at once (the computer), 'ask' stops the duel until { a: 'answer' } comes (a person);
  // without one, the first trap that fits goes off by itself.
  next(p) {
    const may = this.replies(p), mind = this.minds[p], { when, z, t, card, links } = this.chain, last = links.at(-1)?.kind, q = { p, when: last ? 'open' : when, z, t, may, ...(last || when === 'spell' ? { kind: last ?? card.kind } : {}) };
    if (may.length && mind === 'ask') { this.ask = q; return [{ e: 'ask', ...q }]; }
    const i = !may.length ? null : mind ? mind(this, q) : may.find((y) => SPELLS[this.side[p].back[y].kind].trap) ?? null;
    return this.open(p, may.includes(i) ? i : null);
  }
  answer(i, id) {
    const q = this.ask; if (q.when === 'draft') { this.need(q.ids.includes(id), 'Choose one of the three.'); this.ask = null; return this.sign(q.ids, id); } if (q.when === 'pick') { const c = q.ids.includes(id) && [...this.side[q.p].deck, ...this.side[q.p].grave].find((x) => x.id === id); this.need(c, 'Choose who comes.'); this.ask = null; return [this.fetch(q.p, c), ...this.after()]; }
    this.need(i === null || q.may.includes(i), 'That card cannot answer this.'); this.need(id === undefined || this.side[q.p].hand.some((c) => c.id === id), 'You do not hold that card.');
    this.ask = null; return this.open(q.p, i, id);
  }
  // p opens the set card in zone i, or lets it be (null).
  open(p, i, id) {
    if (i === null) return this.settle();
    const s = this.side[p], { when, z, links } = this.chain, { kind } = s.back[i]; s.grave.push(s.back[i]); s.back[i] = null;
    const out = [{ e: 'snare', p, z: i, kind, ...(when === 'attack' && !links.length ? { attacker: { p: this.player, z, slug: this.me.field[z].slug } } : {}) }];
    if (kind === 'deny') out.push(this.pay(p, id)); links.push({ p, kind });
    return [...out, ...this.next(1 - p)];
  }
  // Nobody answers any more. Every second card from the end is stopped; if the first one is not, it does its work, and what was going on goes on if that lets it.
  settle() { return [...this.settled(), ...this.after()]; }
  settled() {
    const { when, z, t, card, at, as, given, links } = this.chain, a = this.player, p = when === 'fall' ? this.chain.p : 1 - a, s = this.side[p], out = []; this.chain = null;
    for (let i = links.length - 2; i >= 0; i -= 2) out.push({ e: 'stopped', p: links[i].p, kind: links[i].kind });
    const kind = links.length % 2 ? links[0].kind : null;
    if (kind) { if (s.style === 'Magician' && !SPELLS[kind].trap) out.push(...DO.token(this, p, 1)); }
    if (when === 'spell') { if (!kind) return [...out, ...this.cast(card, z, at, as, given)]; this.me.grave.push(card); return [...out, { e: 'stopped', p: a, kind: card.kind, card: true }]; }
    if (when === 'fall') return kind ? [...out, ...this.rally(p)] : out;
    if (when === 'set') return kind ? [...out, ...this.blow(a, [z])] : out;
    if (kind === 'mirror' || kind === 'pit') { out.push(this.destroy(a, z, 'trap')); if (!this.me.field[z]) return out; }
    if (kind === 'dusk') return [...out, this.veil(a, z)]; if (kind === 'sign') return [...out, ...this.owe(this.feud(a, z), { p, kind })];
    if (kind === 'hush') { this.me.hushed = true; return [...out, { e: 'hush', p: a }]; }
    if (kind === 'equip') { s.field[t].plus = (s.field[t].plus ?? 0) + SPELLS.equip.n; out.push({ e: 'boost', p, by: SPELLS.equip.n, z: t }); }
    return [...out, ...(when === 'summon' ? this.come(z) : this.clash(z, t))];
  }
  // Nobody has stopped the one who was summoned: its effect works, and in the pack a friend runs along.
  come(z) {
    const p = this.player, s = this.me, out = this.fire('come', p, s.field[z], z), small = s.field[z] && !this.tier(s.field[z]);
    return this.is(p, 'Puppy') && small && this.winner === null ? [...out, ...this.join(p, 'def')] : out;
  }
  // A small one comes from the deck by itself, once a turn: the weakest, or the strongest.
  join(p, pos, strong) {
    const s = this.side[p], l = s.called || this.free(p) === undefined ? [] : s.deck.filter((c) => c.type === 'monster' && !this.tier(c)); if (!l.length) return [];
    const c = l.reduce((a, b) => ((strong ? this.info(b).atk > this.info(a).atk : this.info(b).atk < this.info(a).atk) ? b : a)); s.called = true; s.deck.splice(s.deck.indexOf(c), 1);
    return [{ e: 'style', p }, this.rise(p, c, pos, 'deck')];
  }
  // What a card or a monster's own power may be aimed at, if you have to choose: 0 to 4 are the rival's monsters, or for a card that hits what lies behind them its zones there,
  // with 5 for the ground; 5 to 9 are your own monsters. Null: there is nothing to choose.
  marks(x) {
    const q = 1 - this.player, f = this.foe.field, k = x.kind ?? EFFECTS[x.slug]?.deed, n = EFFECTS[x.slug]?.n, foes = (ok) => [0, 1, 2, 3, 4].filter((z) => f[z] && ok(f[z])), open = (m) => !m.hidden;
    if (this.rear(x)) return this.behind(q);
    if (k === 'smite' || k === 'return' || (k === 'sign' && SIGN[this.me.style]?.mark)) return foes((m) => k !== 'sign' || SIGN[this.me.style].mark(this, m));
    if (k === 'kill') return foes((m) => open(m) && this.atk(q, m) <= n);
    if (k === 'tire' || k === 'feud') return foes(open); if (k === 'lock') return foes((m) => open(m) && !this.me.aims?.some((x) => x.id === m.id)); if (k === 'mark') return foes((m) => open(m) && m.id !== this.me.mark);
    return k === 'dusk' || k === 'veil' ? [...foes(open), ...[0, 1, 2, 3, 4].filter((z) => { const m = this.me.field[z]; return m && m !== x && open(m); }).map((z) => z + 5)] : null;
  }
  rear(x) { return ['bolt', 'row'].includes(x.kind ?? EFFECTS[x.slug]?.deed); } // it hits what lies behind the monsters
  aimed(x, at) { const l = this.marks(x); if (!l) return undefined; at ??= !this.rear(x) && l.includes(this.top(1 - this.player)) ? this.top(1 - this.player) : l[0]; this.need(l.includes(at), 'Choose what it is meant for.'); return at; }
  // ---- what the owner of a monster starts himself (when: 'main' in effects.js): once a turn, for a price
  gives(z) { const l = this.me.field, only = this.fx(l[z])?.pay; return [0, 1, 2, 3, 4].filter((q) => q !== z && l[q] && (!only || l[q].token)); } // whom it may give up for its power
  canStart(z) {
    const p = this.me, m = p.field[z], f = m && !m.hidden ? this.fx(m) : null; if (f?.when !== 'main' || m.used || this.winner !== null) return false;
    if (!{ card: p.hand.length > 0, life: p.life > f.pay, give: this.gives(z).length > 0, part: (m.parts?.length ?? 0) >= f.pay, free: true, rest: this.able(m) && !m.fought }[f.cost]) return false;
    if (f.deed === 'twice') return this.canAttack(z) && !m.twice;
    if (f.deed === 'raise') return this.free(this.player) !== undefined && p.grave.some((c) => c.type === 'monster' && !this.tier(c));
    if (f.deed === 'token') return this.free(this.player) !== undefined;
    if (f.deed === 'spit') return m.parts?.length > 0 && this.free(this.player) !== undefined;
    return f.deed === 'drop' ? this.foe.hand.length > 0 : (this.marks(m)?.length ?? 1) > 0;
  }
  start(z, { id, give, at } = {}) {
    this.need(this.canStart(z), 'That power cannot be used now.');
    const n = this.player, p = this.me, m = p.field[z], f = EFFECTS[m.slug], out = [{ e: 'effect', p: n, z, slug: m.slug, main: true }]; at = this.aimed(m, at);
    this.need(f.cost !== 'give' || this.gives(z).includes(give), 'This costs one of your other monsters: choose it.'); this.need(f.cost !== 'card' || id === undefined || p.hand.some((c) => c.id === id), 'You do not hold that card.');
    m.used = true;
    if (f.cost === 'card') out.push(this.pay(n, id)); if (f.cost === 'life') out.push(...this.hurt(n, f.pay)); if (f.cost === 'give') out.push(this.destroy(n, give, 'tribute'));
    if (f.cost === 'part') out.push(this.shed(n, m, z));
    if (f.cost === 'rest') m.calm = true;
    out.push(...DO[f.deed](this, n, f.n, m, z, undefined, at)); this.owe(out, { p: n, slug: m.slug }); return [...out, ...this.after()];
  }
  // Switch between attack and defence once a turn, not on the turn it arrived and not after attacking.
  canTurn(z) { const m = this.me.field[z]; return !!m && !m.column && !m.turned && !m.attacked && !m.fought && this.winner === null; }
  turnTo(z) {
    this.need(this.canTurn(z), 'That monster cannot change position now.');
    const m = this.me.field[z];
    m.pos = m.pos === 'atk' ? 'def' : 'atk'; m.turned = true;
    const struck = this.reveal(this.player, m);
    return [{ e: 'position', p: this.player, z, pos: m.pos }, ...struck, ...this.after()];
  }
  // The zones of your own monsters that a card can be played on, or null for a card that needs no monster chosen.
  aims(card) {
    const ok = card.kind === 'equip' ? (d, m) => !m.hidden : card.kind === 'sign' ? SIGN[this.me.style].aim : null;
    return ok ? this.me.field.map((m, z) => z).filter((z) => this.me.field[z] && ok(this, this.me.field[z], z)) : null;
  }
  // One of p's open monsters strikes the strongest other one on its own side. It is the work of a card: no effect answers it, and whatever life it costs is p's.
  feud(p, z) {
    const f = this.side[p].field, m = f[z], target = this.ranks(p).find((q) => q !== z) ?? null, t = f[target], A = this.atk(p, m); if (!t) return [{ e: 'feud', p, z, target, slug: m.slug, atk: A, against: 0 }, ...this.hurt(p, A)]; // nobody else stands open there: its own player
    const B = this.power(p, t), up = t.pos === 'atk';
    const fall = [...(A > B || (up && A === B) ? [[p, target]] : []), ...(up && A <= B ? [[p, z]] : [])], loss = up ? Math.abs(A - B) : Math.max(0, B - A);
    return [{ e: 'feud', p, z, target, slug: m.slug, foe: t.slug, pos: t.pos, atk: A, against: B }, ...this.raze(fall), ...(loss ? this.hurt(p, loss) : [])];
  }
  // Only what can answer something may lie face-down: ANSWERS, and a signature that says so.
  answers(card) { return ANSWERS.includes(card.kind) || (card.kind === 'sign' && !!SIGN[this.me.style]?.answer); }
  canSet(card) { return card?.type === 'spell' && this.answers(card) && this.winner === null && this.me.hand.includes(card) && this.me.back.some((b) => !b); }
  set(id) {
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), z = p.back.indexOf(null);
    this.need(this.canSet(p.hand[i]), 'You cannot set that now.');
    [p.back[z]] = p.hand.splice(i, 1); return [{ e: 'set', p: this.player, z }, ...this.moment({ when: 'set', z })];
  }
  canPlay(card) {
    if (card.type !== 'spell' || this.winner !== null || (card.kind === 'sign' && !SIGN[this.me.style])) return false;
    const aims = this.aims(card);
    if (aims) return aims.length > 0;
    if (this.brings(card.kind)) return this.makes(card.kind).length > 0;
    if (card.kind === 'smite' && this.me.life <= SPELLS.smite.n) return false;
    const marks = this.marks(card); if (marks) return marks.length > 0;
    const lies = this.me.back.includes(card), room = lies || this.me.back.some((b) => !b); // a set card needs no further place
    if (card.kind === 'way') return !this.on(this.player) && room;
    if (card.kind === 'sign') return SIGN[this.me.style].ok(this, lies);
    if (SPELLS[card.kind].trap) return !lies && room;
    if (card.kind === 'draw') return this.me.deck.length >= 2;
    if (card.kind === 'gale') return this.behind(1 - this.player).length > 0;
    if (card.kind === 'revive') return this.free(this.player) !== undefined && this.lost(this.player).length > 0;
    return true;
  }
  play(id, target, at, as, given) { // given: who is to pay for whoever it calls, see offer()
    const p = this.me, i = p.hand.findIndex((c) => c.id === id), from = i < 0 ? p.back.findIndex((c) => c?.id === id && !c.up) : -1, card = p.hand[i] ?? p.back[from];
    this.need(card && this.canPlay(card), 'You cannot play that now.');
    if (SPELLS[card.kind].trap) return this.set(id);
    this.need(this.aims(card)?.includes(target) ?? true, 'Choose one of your monsters for it.'); at = this.aimed(card, at);
    const new_ = this.brings(card.kind) ? this.calls().find((x) => x.card.id === as)?.card : null; if (new_ !== null) this.need(new_ && this.recipe(new_, target, this.player, given).ok, 'Choose what it brings.');
    if (i < 0) p.back[from] = null; else p.hand.splice(i, 1);
    return [{ e: 'spell', p: this.player, kind: card.kind, z: target, ...(at === undefined ? {} : { at }), ...(new_ ? { make: new_.slug } : {}), ...(i < 0 ? { from } : {}) }, ...this.moment({ when: 'spell', card, z: target, at, ...(new_ ? { as, ...(given ? { given } : {}) } : {}) })];
  }
  // Nobody has stopped the spell: it does what it says.
  cast(card, target, at, as, given) {
    const n = this.player, ink = this.me.style === 'Magician' && card.kind !== 'make', out = this.owe(this.work(card, target, at, as, given), { p: n, kind: card.kind });
    return [...out, ...(ink && this.winner === null ? DO.token(this, n, 1) : [])]; // the ink comes last: a spell that brings somebody back needs the place first
  }
  work(card, target, at, as, given) {
    const n = this.player, p = this.me, k = card.kind, stay = !!spellOf(k, p.style).stay, out = k === 'field' || stay ? [{ e: 'land', p: n, kind: k }] : [];
    if (k === 'field') { if (p.ground) p.grave.push(p.ground); p.ground = card; return out; }
    if (k === 'revive') {
      const [c] = this.lost(n); p.grave.splice(p.grave.indexOf(c), 1);
      out.push(this.rise(n, c, 'def', 'grave'));
    }
    if (stay) p.back[p.back.indexOf(null)] = { ...card, up: true }; else p.grave.push(card);
    if (as !== undefined) { const c = this.calls().find((x) => x.card.id === as)?.card; return c ? [...out, ...this.make(c, target, given)] : out; }
    if (k === 'sign') out.push(...SIGN[p.style].run(this, target, p.field[target], STYLES[p.style].sign.n, at));
    if (k === 'draw') for (const c of p.deck.splice(0, 2)) { p.hand.push(c); out.push({ e: 'draw', p: n, card: c }); }
    if (k === 'hush') { this.foe.hushed = true; out.push({ e: 'hush', p: 1 - n }); }
    if (k === 'gale') out.push(...this.blow(1 - n, this.behind(1 - n)));
    if (k === 'bolt') out.push(...this.blow(1 - n, [at]));
    if (k === 'dusk') out.push(...DO.veil(this, n, 0, null, null, null, at));
    if (k === 'equip') p.field[target].plus = (p.field[target].plus ?? 0) + SPELLS.equip.n;
    if (k === 'mend') { out.push(...this.gain(n, SPELLS.mend.n)); if (this.winner === null) out.push(...DO.draw(this, n, 1)); }
    if (k === 'burn') out.push(...this.hurt(1 - n, SPELLS.burn.n));
    if (k === 'smite') out.push(...this.hurt(n, SPELLS.smite.n), this.destroy(1 - n, at, 'spell'));
    return out;
  }

  // ---- battle
  able(m) { return this.canBattle() && !this.me.hushed && !m.attacked && !m.calm && !m.column && !m.stuck && m.late !== this.turn && this.winner === null; } // calm: it has done something else instead
  canAttack(z) { const m = this.me.field[z]; return !!m && m.pos === 'atk' && this.able(m) && !this.faced(this.player, z); }
  // The knots of Topology: whoever stands right across from one of them cannot attack. Zones count from each player's left.
  faced(p, z) { const x = this.side[1 - p].field[RULES.zones - 1 - z]; return this.has(x, 'face'); }
  pierces(p, m) { return this.has(m, 'pierce'); }
  // May this monster strike the rival directly? Always when no monster is in the way.
  direct(z) { return !this.foe.field.some(Boolean) || !!this.me.field[z]?.past; }
  attack(z, target = null) {
    this.need(this.canAttack(z), 'That monster cannot attack now.');
    const m = this.me.field[z];
    this.need(target === null ? this.direct(z) : this.foe.field[target], target === null ? 'A monster is in the way.' : 'There is no monster there.');
    this.phase = 'battle'; m.attacked = m.fought = true;
    return this.moment({ when: 'attack', z, t: target });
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
        const x = this.side[p].field[q]; if (this.side[p].shield) { out.push(this.destroy(p, q, 'battle')); return; }
        if (this.has(x, 'hard') && x.held !== this.turn) { x.held = this.turn; out.push({ e: 'effect', p, z: q, slug: x.slug }); return; }
        if (this.has(x, 'columns') && this.columns(p).length) { out.push({ e: 'effect', p, z: q, slug: x.slug }); return; } // they carry him
        if (this.has(x, 'tiers') && x.parts?.length) { out.push({ e: 'style', p }, this.shed(p, x, q)); return; } // the top tier takes the blow
        out.push(this.destroy(p, q, 'battle'));
      };
      if (pos === 'atk') {
        if (A >= B) fell(d, target);
        if (A <= B) fell(a, z);
        if (A !== B) out.push(...blow(A > B ? d : a, Math.abs(A - B)));
      } else if (A > B) {
        fell(d, target);
        if (this.pierces(a, m)) out.push(...blow(d, A - B));
      } else if (A < B) out.push(...blow(a, B - A));
      const left = [this.side[a].field[z] === m ? m : null, this.side[d].field[target] === t ? t : null], loss = out.slice(from).some((q) => q.e === 'life' && q.p === d); // who still stands
      if (!left[1]) out.push(...this.fire('fall', d, t, target, left[0] ? z : undefined)); if (!left[0]) out.push(...this.fire('fall', a, m, z, left[1] ? target : undefined));
      if (left[0] && this.side[a].field[z] === m) { if (!left[1]) out.push(...this.fire('win', a, m, z)); if (loss) out.push(...this.fire('hurt', a, m, z)); }
      if (left[1] && this.side[d].field[target] === t) out.push(...this.fire('hold', d, t, target));
      if (left[1] && !left[0] && this.side[d].field[target] === t) out.push(...this.fire('win', d, t, target));
      if (this.is(a, 'Band') && left[0] && !left[1] && !m.again && this.winner === null) { m.again = true; if (pos === 'atk') m.attacked = false; m.plus = (m.plus ?? 0) + this.n(a); out.push({ e: 'style', p: a }); }
      for (const x of out.slice(from).filter((q) => q.e === 'destroy' && q.why === 'battle')) if (this.winner === null) out.push(...this.mourn(x, left[x.p === d ? 0 : 1]), ...(x.token ? this.toll(x.p) : []));
    }
    if (m.twice && this.me.field[z] === m && this.winner === null) m.twice = m.attacked = false;
    return out;
  }
  // What this blow would bring if nobody answers it, tried out on a copy: { mine, theirs, me, foe }. mine, theirs: the zones of those who fall; me, foe: how the life of
  // the attacker's and of the other side changes. 'unknown' when the target has not been seen or a throw of the dice decides, null when there is no such blow.
  forecast(z, target = null, seen = false) { // seen: whoever asks knows the target although it lies face-down, because it is his own
    if (!this.me.field[z] || !(target === null ? this.direct(z) : this.foe.field[target])) return null; const t = this.foe.field[target]; if (t?.hidden && !t.known && !seen) return 'unknown';
    const a = this.player, had = this.side.map((s) => ({ life: s.life, l: s.field.map((m) => m?.id) })), run = (n) => {
      const c = twin(this), m = c.me.field[z]; c.rnd = () => n; c.phase = 'battle'; m.attacked = m.fought = true; const gone = c.clash(z, target).filter((e) => e.e === 'destroy' && e.why !== 'tribute');
      const [me, foe] = [a, 1 - a].map((p) => ({ by: c.side[p].life - had[p].life, l: gone.filter((e) => e.p === p && had[p].l[e.z] !== undefined).map((e) => e.z).sort() })); return { mine: me.l, theirs: foe.l, me: me.by, foe: foe.by };
    }, low = run(0), high = run(0.999); return JSON.stringify(low) === JSON.stringify(high) ? low : 'unknown';
  }
  // One of p's monsters has fallen in battle: another takes its place, or it rises among those who beat it.
  mourn({ p, z, under, slug, token }, by) { // by: who has beaten it and still stands
    if (under) { const g = this.side[p].grave; return [this.rise(p, g.splice(g.findIndex((c) => c.id === under), 1)[0], 'def', 'form', z)]; } return token || !this.has(by, 'wrap') ? [] : this.wrap(p, slug, z); // the form is broken, the hero is not
  }
  // Tech: once a turn a machine of the hand snaps onto one that stands there; the third one makes the dragon of them. Cake: once a turn a small one becomes the top tier of the ace, five at most. m.parts: who hangs on it; they fall with it.
  docks() {
    const { style, field, pulled } = this.me; if (this.winner !== null || pulled || !['Tech', 'Candy'].includes(style)) return [];
    return [0, 1, 2, 3, 4].filter((z) => (style === 'Tech' ? this.snaps(z) : this.has(field[z], 'tiers') && (field[z].parts?.length ?? 0) < STYLES.Candy.most));
  }
  canDock(card) { return card?.type === 'monster' && !this.info(card).extra && this.me.hand.includes(card) && this.docks().length > 0; }
  adds(p) { return this.side[p].style === 'Candy' ? [this.n(p), this.n(p)] : [0, 0]; } // what a part or a tier brings
  // May another machine snap onto the one in zone z? The last one only if the ace may come.
  snaps(z) { const m = this.me.field[z]; return snapBase(this, m) && ((m.parts?.length ?? 0) + 2 < STYLES.Tech.n || (this.me.extra.length > 0 && !this.recipe(this.me.extra[0]).why)); }
  // The small monster that is taken from the graveyard, or else from the deck: there the strongest, where nothing else is said the weakest.
  spare(from) { const { grave, deck } = this.me, l = (x) => x.filter((c) => c.type === 'monster' && !this.tier(c)).sort((a, b) => this.info(a).atk - this.info(b).atk); return from ? l(this.me[from]).at(-1) : l(grave)[0] ?? (deck.length > 1 ? l(deck)[0] : undefined); }
  snap(id, z) {
    const m = this.me.field[z]; if (this.me.style === 'Tech' && (m.parts?.length ?? 0) + 2 >= STYLES.Tech.n) return this.become(this.me.extra[0], [{ z }, { id }], true);
    const [c] = this.me.hand.splice(this.me.hand.findIndex((x) => x.id === id), 1); m.parts = [...(m.parts ?? []), { slug: c.slug, id: c.id }]; grown(m, ...this.adds(this.player)); return [{ e: 'dock', p: this.player, z, slug: c.slug, id: c.id, by: this.adds(this.player)[0] }];
  }
  dock(id, z) {
    const p = this.me, card = p.hand.find((c) => c.id === id); this.need(this.canDock(card), 'You cannot dock that now.'); this.need(this.docks().includes(z), 'Choose the one it goes onto.'); p.pulled = true; return [...this.snap(id, z), ...this.after()];
  }
  // The part docked last is thrown off again, as the price of a power; the top tier, as the price of a lost battle.
  shed(n, m, z) { const c = m.parts.at(-1), [a, b] = this.adds(n, c); m.parts = m.parts.slice(0, -1); grown(m, -a, -b); this.side[n].grave.push({ type: 'monster', slug: c.slug, id: c.id }); return { e: 'shed', p: n, z, slug: c.slug, id: c.id, by: -a }; }
  // Egypt: whoever the pharaoh has beaten lies wrapped in its own place and blocks it. The card itself is in its owner's graveyard.
  wrap(p, slug, z) {
    const q = 1 - p, { tomb } = this.side[p]; if (!this.vacant(p, z) || tomb.filter(Boolean).length >= STYLES.Egypt.most) return []; tomb[z] = slug;
    const at = this.side[q].field.findIndex((m) => this.has(m, 'wrap')); if (at < 0) return []; return [{ e: 'effect', p: q, z: at, slug: this.side[q].field[at].slug }, { e: 'wrap', p, z, slug }];
  }
  // A servant of p's has fallen in battle: whoever mourns it takes life for it.
  toll(p) { return this.side[p].field.flatMap((m, z) => (this.winner === null && this.has(m, 'toll') ? [{ e: 'effect', p, z, slug: m.slug }, ...this.owe(this.hurt(1 - p, EFFECTS[m.slug].n), { p, slug: m.slug })] : [])); }
  destroy(p, z, why) {
    const s = this.side[p], m = s.field[z]; if (s.shield && !['tribute', 'fuse', 'split', 'return'].includes(why)) return { e: 'style', p, kind: 'sign' }; // the shields hold
    if (s.style === 'Hero' && !['tribute', 'fuse', 'split', 'return'].includes(why) && !(m.under && why === 'battle')) s.lost = true; // see after()
    if (EFFECTS[m.slug]?.deed === 'land' && !['tribute', 'fuse', 'split', 'return'].includes(why)) s.thrown = [...(s.thrown ?? []), { slug: m.slug, z }]; // see land()
    const gone = !['tribute', 'fuse', 'split'].includes(why); const free = s.style === 'Fish' && gone && m.parts; if (free) s.thrown = [...(s.thrown ?? []), ...free.map((c) => ({ c: { type: 'monster', ...c } }))];
    this.unmark(p, m); s.field[z] = null; if (!m.token) s.grave.push(...(m.under ? [m.under] : []), ...loose(m.of), ...(free ? [] : m.parts ?? []).map((c) => ({ type: 'monster', slug: c.slug, id: c.id })), { type: 'monster', slug: m.slug, id: m.id });
    return { e: 'destroy', p, z, slug: m.slug, why, ...(m.token ? { token: true } : {}), ...(m.under ? { under: m.under.id } : {}), ...(m.parts?.length || m.of ? { parts: m.parts?.length ?? loose(m.of).length } : {}) }; // token: a servant goes to no graveyard; under: the hero in this form
  }
  // The fallen monsters of p that may stand again, the strongest first: no second ace beside the one that stands.
  lost(p) { const one = this.stood(p); return this.side[p].grave.filter((c) => c.type === 'monster' && !(one && isAce(this.info(c)))).sort((a, b) => this.info(b).atk - this.info(a).atk); }
  // Whoever leaves the table or becomes another one is rid of the mark of the ships, also if the same card comes back.
  unmark(p, { id, slug }) { const s = this.side[1 - p]; if (s.mark === id) delete s.mark; if (EFFECTS[slug]?.deed === 'mark') delete this.side[p].mark; } // whoever leaves is rid of the mark, and with the flagship it goes out
  // Several are destroyed by one card. list: [side, zone] of each. That the shields of a side hold is said once.
  raze(list, why = 'spell') { let held = false; return list.map(([p, z]) => this.destroy(p, z, why)).filter((e) => e.e === 'destroy' || (!held && (held = true))); }
  // Which card is behind a change of life that is not the blow itself: src { p, slug } a monster's effect, { p, kind } a spell or a deck's power ('way').
  owe(out, src) { for (const e of out) if (e.e === 'life' && !e.blow && !e.src) e.src = src; return out; }
  gain(p, n) {
    const s = this.side[p];
    s.life += n;
    return [{ e: 'life', p, by: n, now: s.life }];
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
// When to play the signature card: s is what the rival sees of the table (see think). Returns the zone it is meant for (for Fish: the rival's), or true.
const WHEN = {
  Dragon: () => true, Kitchen: () => true,
  Magician: (d, s) => s.own.length < 5 && (d.stood(s.p) ? small(d.me) < 1 : small(d.me) < 2 || d.me.hand.length > 5),
  Fish: (d, s) => { const z = d.top(s.q, STYLES.Fish.sign.n); return z >= 0 && spree(d, (c) => SIGN.Fish.run(c, null, null, 0, z)) - spree(d) > 0.9 ? z : null; }, // where it opens the way
  Tech: (d) => top(d.aims({ kind: 'sign' }), (z) => 1e4 * (d.me.field[z].parts?.length ?? 0) + d.atk(d.player, d.me.field[z])),
  Sports: (d) => { const now = outlook(d), z = top(d.aims({ kind: 'sign' }), (q) => outlook(d, (t) => SIGN.Sports.run(t, q))); return outlook(d, (t) => SIGN.Sports.run(t, z)) > now + 0.3 ? z : null; }, // the keeper who is missing, or another blow
  Myth: (d, s) => d.ruins(s.p).length > 1 || s.own.length < 2,
  Undead: (d) => !d.stood(d.player) && d.recipe(d.me.extra[0] ?? { slug: STYLES.Undead.ace }).missing.length > 0,
  Garden: (d, s) => !s.own.some((x) => x.m.leaf) || s.own.length < 3,
  Dino: (d, s) => { const o = s.own.at(-1); return o && d.canAttack(o.z) && (!s.seen.length || s.seen.some((m) => m.hidden || d.power(s.q, m) < d.strike(s.p, o.m))) ? o.z : null; },
  Shadow: () => true,
  Candy: (d, s) => s.seen.length > 1 || s.wall >= s.best,
  Clockwork: (d, s) => s.own.length > 0,
  Arcade: () => true,
  Racer: (d, s) => s.own.filter((x) => d.canAttack(x.z)).at(-1)?.z ?? null,
  Band: (d, s) => { // when it wins a battle that would be lost, or many or free attackers profit
    const go = d.canBattle() && !d.me.hushed ? s.own.filter((x) => d.canAttack(x.z) || (x.m.pos === 'def' && d.canTurn(x.z))) : [], by = STYLES.Band.sign.n * s.own.length;
    return go.length > 0 && s.best + by > s.wall && (!s.seen.length || s.best <= s.wall || s.own.length > 1);
  },
  Western: (d, s) => s.wall >= 2000 && d.me.life > 2500,
  Topology: (d, s) => s.own.length < 4,
  Trooper: (d, s) => { const give = s.own[0], two = d.ranks(s.q).slice(0, 2).reduce((n, z) => n + dear(d, s.q, d.foe.field[z]), 0); return !d.foe.shield && give && two > dear(d, s.p, give.m) + 1.6 ? give.z : null; },
  Bird: (d, s) => s.own.length > 0 && !d.foe.hushed && spree(d, SIGN.Bird.run) - spree(d) + 0.7 * s.seen.filter((m) => !m.hidden && !m.stuck).length > 0.6,
  Starship: (d, s) => s.own.length > 0 && s.seen.length > 0,
  Puppy: (d, s) => s.own.length >= STYLES.Puppy.sign.n,
  Egypt: (d, s) => { const [a, b] = [s.p, s.q].map((x) => { const z = d.top(x); return z < 0 ? null : dear(d, x, d.side[x].field[z]); }); return b !== null && !d.foe.shield && (a === null ? b > 2 && d.me.life > 2500 : b - a > (d.stood(s.p) || !d.offer(s.p).missing.length ? 0.8 : 0)); }, // an insect that falls is not lost
  Puppet: (d, s) => { const z = top(d.marks({ kind: 'sign' }) ?? [], (x) => quarrel(d, s.q, x)); return z !== null && quarrel(d, s.q, z) >= 1.5 ? z : null; },
  Norse: (d, s) => { const [a, b] = [s.p, s.q].map((x) => d.side[x].field.reduce((n, m) => n + (m ? dear(d, x, m) : 0), 0)); return !d.foe.shield && b - a > 2.2; },
};
WHEN.Hero = (d, s) => !s.own.length;
const CLEARS = ['Trooper', 'Egypt', 'Norse', 'Puppet']; // these are played before somebody new comes
// ---- looking for the win. A copy of the duel to try things out on: nobody answers in it, and the rival's set cards are blank, because the thinker does not know them.
function twin(d) {
  const c = Object.create(Duel.prototype), { cards, turn, player, phase, studied, rolls, ids } = d;
  return Object.assign(c, { cards, turn, player, phase, studied, rolls, ids, winner: null, ask: null, chain: null, minds: [() => null, () => null], rnd: () => 0.9,
    side: d.side.map((s, p) => ({ ...s, deck: [...s.deck], hand: [...s.hand], extra: [...s.extra], grave: [...s.grave], field: s.field.map((m) => m && { ...m }), tomb: [...s.tomb], back: p === d.player ? [...s.back] : s.back.map((b) => (b && !b.up ? { type: 'spell', kind: 'blank', id: b.id } : b)) })) });
}
const half = (a) => Math.round(a / 200) * 100; // full hundreds only: that is what the screen counts in
const plain = (m) => !m.hidden || m.known; // both know what it is
const top = (list, f) => list.reduce((a, b) => (a === null || f(b) > f(a) ? b : a), null);
const trails = (d) => d.me.life + 2000 <= d.foe.life; // clearly behind: then it dares more and saves nothing
// The next attack of the computer: [zone, target], or null. sure: only against what is known, for trying out.
function blow(d, sure) {
  const { me, foe, player: p } = d, q = 1 - p; if (!d.canBattle() || me.hushed) return null;
  const ready = [0, 1, 2, 3, 4].filter((z) => d.canAttack(z)).sort((a, b) => d.atk(p, me.field[a]) - d.atk(p, me.field[b])); if (!sure && foe.back.some((b) => b && !b.up) && (d.turn * 7 + d.rolls + ((me.life + foe.life) / 100 | 0)) % 3 === 0) ready.reverse(); // nobody should be able to count on the weakest going first into a trap
  const bold = !sure && (me.life + 2500 < foe.life || me.life < 2000); // the clock runs, or it is behind: then it dares more
  const probe = bold ? 1000 : 1700; // how strong a monster has to be to try a face-down one
  const first = top(ready, (z) => d.strike(p, me.field[z])); // the strongest: only he tries what lies face-down
  for (const z of ready) {
    const A = d.strike(p, me.field[z]), pierce = d.pierces(p, me.field[z]);
    if (d.direct(z)) return [z, null];
    // Beat the strongest thing it can; probe face-down cards only with something solid.
    const t = top(foe.field.map((m, i) => ({ m, i })).filter((x) => x.m && (!foe.shield || pierce || x.m.pos === 'atk') && (!plain(x.m) ? !sure && z === first && A >= probe + (foe.style === 'Myth' ? 600 : 0) : d.power(q, x.m) < A)), (x) => (d.has(me.field[z], 'wrap') && foe.tomb.filter(Boolean).length < STYLES.Egypt.most && plain(x.m) && !x.m.token ? 0.5 * d.info(x.m).atk : 0) + (plain(x.m) ? d.power(q, x.m) : 1));
    if (t) return [z, t.i];
  }
  return null;
}
// What the attacks of this turn would bring: whoever falls on either side, on the scale of dear(), and the life. first: what is played before them.
function spree(d, first) {
  const c = twin(d), p = c.player, had = c.side.map((s, x) => ({ life: s.life, l: s.field.filter(Boolean).map((m) => [m.id, dear(c, x, m)]) }));
  first?.(c); for (let i = 0; i < 10 && c.winner === null; i++) { const b = blow(c, true); if (!b) break; c.attack(...b); }
  const lost = (x) => had[x].l.reduce((n, [id, v]) => n + (c.side[x].field.some((m) => m?.id === id) ? 0 : v), (had[x].life - c.side[x].life) / 1000);
  return c.winner === p ? 99 : lost(1 - p) - lost(p);
}
// What side q would lose if its monster in zone z struck a comrade, on the same scale.
function quarrel(d, q, z) { const c = twin(d), was = c.side[q].life, l = c.side[q].field.map((m) => (m ? dear(c, q, m) : 0)); c.feud(q, z); return l.reduce((n, v, i) => n + (c.side[q].field[i] ? 0 : v), (was - c.side[q].life) / 1000); }
// What lies beside the deck and helps most, brought by a card of this kind: { c: the spell, x: what it brings, z: the hero for it }, or null. Compared is how both sides stand once the attacks of this turn are done.
function outlook(d, first) {
  const c = twin(d), p = c.player, q = 1 - p; first?.(c); for (let i = 0; i < 10 && c.winner === null; i++) { const b = blow(c, true); if (!b) break; c.attack(...b); } if (c.winner !== null) return c.winner === p ? 99 : -99;
  const T = Math.max(0, ...c.side[q].field.filter((m) => m && !m.hidden).map((m) => c.atk(q, m))), sum = (x) => c.side[x].field.reduce((n, m) => n + (m ? dear(c, x, m) : 0), c.side[x].life / 1000);
  const care = trails(d) ? 0.2 : 0.4, risk = c.side[p].field.reduce((n, m) => n + (m && c.power(p, m) < T ? care * dear(c, p, m) + (m.pos === 'atk' ? (T - c.atk(p, m)) / 1500 : 0) : 0), 0); return sum(p) - sum(q) - risk + 0.6 * c.side[p].hand.length + nears(c, p);
}
// How near p is to its ace: the pieces that have come together are worth more than each by itself, so they are saved and not thrown into a lost fight.
function nears(d, p) { if (!STYLES[d.side[p].style]?.ace || !d.side[p].extra.length || d.stood(p)) return 0; if (d.side[p].style === 'Clockwork') return hours(d, p); const { of, missing } = d.recipe(d.side[p].extra[0], undefined, p), card = !STYLES[d.side[p].style].make ? [0, 0] : [+d.side[p].hand.some((c) => c.kind === 'make'), 1]; return WISH * (of.length + card[0]) / (of.length + missing.length + card[1]); } // the card that calls is a piece of it
const WISH = 1.6;
// How near the clock is to twelve, in gears, and whether the next ones are there.
function hours(d, p) { const s = d.side[p], need = rounds(STYLES.Clockwork.n - s.count), have = [...s.hand, ...s.field].filter((c) => c?.slug && !isAce(d.info(c))).map((c) => d.info(c).level); return 2.2 * (3 - need.length) + (need.length < 3 && need.every((n) => { const i = have.indexOf(n); have.splice(i, i < 0 ? 0 : 1); return i >= 0; }) ? 0.5 : 0); }
// The ace is called as soon as its price is there: now, or, if that leaves its owner better off, after those who pay for it have struck. Null: not now.
function hail(d) {
  const c = STYLES[d.me.style]?.ace && d.me.hand.find((y) => d.brings(y.kind)), can = (t) => (c ? t.calls().filter((y) => y.ok) : t.hails()), [x] = can(d); if (!x) return null;
  if (d.me.style === 'Bird') { // first whoever can strikes and a new guard is set; then the two go up, if their owner lives through the turn without them
    const left = d.me.field.filter(Boolean).length - 2; return blow(d, true) || d.me.hand.some((y) => d.canSummon(y)) || danger(d, left) >= d.me.life - 1000 ? null : () => d.call(x.card.id);
  }
   const go = (t) => { const [y] = can(t); if (y) c ? t.play(c.id, undefined, undefined, y.card.id) : t.call(y.card.id); }, up = outlook(d, go); if (up < outlook(d) - 1.5) return null;
  if (d.phase === 'main' && d.canBattle() && outlook(d, (t) => { for (let i = 0; i < 10 && t.winner === null; i++) { const b = blow(t, true); if (!b) break; t.attack(...b); } if (t.winner === null) go(t); }) > up) return null;
  return () => (c ? d.play(c.id, undefined, undefined, x.card.id) : d.call(x.card.id));
}
function bring(d, c, least = 0.2) {
  const now = outlook(d), l = d.makes(c.kind).flatMap((x) => (d.info(x).role === 'form' ? [0, 1, 2, 3, 4].filter((z) => d.canMake(x, c.kind, z)) : [undefined]).map((z) => ({ c, x, z })));
  for (const o of l) o.up = outlook(d, (t) => t.play(c.id, o.z, undefined, o.x.id)) - now + (STYLES[d.me.style].great.includes(o.x.slug) ? 5 : 0) + (d.dish(o.x) ? 0.6 * d.recipe(o.x).of.filter((y) => y.id).length : 0); // what went in from the hand is not lost: it is still in there
  const o = top(l, (y) => y.up); if (!o) return null;
  // The only one of these cards waits for a much greater one of which a single piece is missing, as long as nothing presses and it would only stand there.
  const own = d.info(o.x).atk, one = d.me.hand.filter((y) => y.kind === c.kind).length === 1, near = d.calls().some((y) => !y.ok && y.missing.length === 1 && d.info(y.card).atk >= own + 700), calm = d.me.life > 4000 && !d.foe.field.some((m) => m && !m.hidden && d.atk(1 - d.player, m) >= own);
  const { great } = STYLES[d.me.style], early = great?.length === 1 && (d.info(o.x).role !== 'form' || (d.turn < 3 && o.x.slug !== 'murarin')) && !great.includes(o.x.slug) && d.me.extra.some((y) => great.includes(y.slug) && d.recipe(y).missing.length < 2); // a deck with one great one saves up for it once a single piece is missing, as long as nothing presses
  return !(early && d.me.life > 3000) && o.up > least + (one && near && calm ? 3 : 0) ? o : null;
}
// By how much the flagship could weaken another one with its mark now.
function pinch(d) { const z = d.me.field.findIndex((m) => d.has(m, 'mark')); return z >= 0 && d.canStart(z) ? d.fx(d.me.field[z]).n * d.me.field.filter(Boolean).length : 0; }
// The attacks that win from here, one after the other, or null. high: who can fly past does so at once.
function storm(d) {
  const c = twin(d), p = c.player, q = 1 - p, list = [], hit = (z) => c.strike(p, c.me.field[z]);
  while (c.winner === null) {
    const ready = [0, 1, 2, 3, 4].filter((z) => c.canAttack(z)).sort((a, b) => hit(a) - hit(b)), foes = [0, 1, 2, 3, 4].filter((t) => c.foe.field[t] && plain(c.foe.field[t])).sort((a, b) => c.power(q, c.foe.field[b]) - c.power(q, c.foe.field[a]));
    const free = ready.filter((z) => c.direct(z)); let move = free.length ? [free.at(-1), null] : null;
    if (!move) for (const t of foes) for (const z of ready) { const m = c.foe.field[t], over = hit(z) - c.power(q, m); if (over > 0 && (!move || ((m.pos === 'atk' || c.pierces(p, c.me.field[z])) && over >= c.foe.life))) move = [z, t]; }
    if (!move) return null;
    c.attack(...move); list.push({ a: 'attack', z: move[0], t: move[1] });
  }
  return c.winner === p ? list : null;
}
// What could still hurt the rival in this turn, before the first attack. know: what this thinker has learnt.
function tries(d, know) {
  const me = d.me, p = d.player, out = [], had = new Set(), own = [0, 1, 2, 3, 4].filter((z) => me.field[z]), at = (x) => d.marks(x)?.map((y) => ({ at: y })) ?? [{}];
  for (const c of [...me.hand, ...me.back.filter((b) => b && !b.up)]) {
    const key = c.slug ?? c.kind; if (had.has(key)) continue; had.add(key);
    if (c.type === 'monster') { if (d.canSummon(c) && d.openly(c)) { const g = gifts(d, c); if (g) out.push({ a: 'summon', id: c.id, hidden: false, tributes: g }); } }
    else if (['burn', 'sign', 'smite', 'equip', 'field', 'way', 'dusk', 'make'].includes(c.kind) && know(c.kind) && d.canPlay(c)) if (d.brings(c.kind)) out.push(...d.makes(c.kind).map((x) => ({ a: 'play', id: c.id, as: x.id }))); else for (const x of d.aims(c)?.map((z) => ({ z })) ?? at(c)) if (!(x.at > 4)) out.push({ a: 'play', id: c.id, ...x });
  }
  if (know('power')) for (const z of own) if (d.canStart(z)) { const f = EFFECTS[me.field[z].slug], give = f.cost === 'give' ? d.gives(z).sort((a, b) => d.atk(p, me.field[a]) - d.atk(p, me.field[b])).slice(0, 1) : undefined; if (['burn', 'heal', 'kill', 'return', 'grow', 'twice', 'veil', 'weaken', 'feud', 'mark'].includes(f.deed)) for (const x of at(me.field[z])) if (!(x.at > 4)) out.push({ a: 'power', z, ...x, ...(give ? { tributes: give } : {}) }); }
  for (const z of own) if (me.field[z].pos === 'def' && d.canTurn(z)) out.push({ a: 'turn', z });
  for (const x of d.hails()) out.push({ a: 'call', as: x.card.id });
  if (know('power')) for (const z of own) if (d.canSplit(z) && !me.field[z].attacked) out.push({ a: 'split', z });
  if (know('power')) for (const c of me.hand) if (!had.has(`${c.slug} docked`) && d.canDock(c)) { had.add(`${c.slug} docked`); out.push(...d.docks().filter((z) => d.adds(p)[0] && d.canAttack(z)).map((z) => ({ a: 'dock', id: c.id, z }))); }
  return out;
}
// The most that this turn can bring, roughly and rather too much: without it nothing is tried out.
function hope(d, know) {
  const me = d.me, p = d.player, own = me.field.filter(Boolean), kinds = [...me.hand, ...me.back].filter((c) => c?.kind && know(c.kind)).map((c) => c.kind), many = (k) => kinds.filter((x) => x === k).length, S = STYLES[me.style], sign = many('sign');
  const effect = (c) => { const f = EFFECTS[c.slug]; return f?.deed === 'burn' && !['fall', 'turn'].includes(f.when) ? f.n : 0; };
  const new_ = me.hand.filter((c) => c.type === 'monster' && d.canSummon(c) && d.openly(c)), foes = d.foe.field.filter(Boolean).length;
  let sum = many('burn') * SPELLS.burn.n + own.reduce((a, m) => a + effect(m), 0) + Math.max(0, ...new_.map(effect));
  if (sign && me.style === 'Egypt') sum += sign * S.sign.n;
  if (!d.canBattle() || me.hushed) return sum;
  const hits = own.filter((m, i) => !m.attacked && !m.stuck && !m.calm).map((m) => d.strike(p, m)); hits.push(...new_.map((c) => d.info(c).atk + d.bonus(me) + d.lift(p, null, 2)   ).sort((a, b) => b - a).slice(0, 1));
  const forms = [...new Set(kinds.filter((k) => d.brings(k)))].flatMap((k) => d.makes(k)).concat(d.hails().map((x) => x.card)), can = (deed) => forms.some((c) => EFFECTS[c.slug]?.deed === deed); if (forms.length) hits.push(Math.max(...forms.map((c) => d.info(c).atk)) + d.bonus(me) + Math.max(0, ...own.map((m) => m.plus ?? 0)));
  hits.sort((a, b) => b - a); const more = (can('twice') ? hits[0] : 0) + many('equip') * SPELLS.equip.n + (me.ground || me.home ? 0 : many('field') * SPELLS.field.n * hits.length) + (sign && me.style === 'Dino' ? hits[0] ?? 0 : 0) + (own.some((m) => EFFECTS[m.slug]?.deed === 'twice') ? hits[0] : 0);
  const clear = (can('past') ? 5 : forms.length ? 1 : 0) + many('smite') + many('dusk') + sign * ({ Fish: 1, Trooper: 2, Egypt: 1, Norse: 5, Puppet: 1 }[me.style] ?? 0) + own.filter((m) => EFFECTS[m.slug]?.when === 'main').length, low = Math.min(...d.foe.field.filter((m) => m && plain(m)).map((m) => (m.id !== me.mark && m.pos === 'atk' && pinch(d) ? d.power(1 - p, m) - pinch(d) : m.pos === 'atk' || own.some((x) => d.has(x, 'pierce')) ? d.power(1 - p, m) : 1e5)), 1e5);
  if (hits.length && d.docks().length) sum += Math.max(0, ...me.hand.filter((c) => d.canDock(c)).map((c) => d.adds(p)[0]));
  const through = Math.max(0, foes - clear); return sum + (hits.length ? more : 0) + hits.slice(0, Math.max(0, hits.length - through)).reduce((a, x) => a + x, 0) + (through && hits.length ? Math.max(0, hits[0] - low) : 0);
}
// A win that lies on the table: spells, powers, a summon and the attacks after them, counted together. Returns its first move. Set cards may still spoil it.
function deadly(d, know) {
  if (hope(d, know) < d.foe.life) return null;
  const p = d.player, now = storm(d); let left = 90; if (now) return now[0];
  const look = (c, deep) => { for (const m of tries(c, know)) { if (left-- <= 0) return null; const n = twin(c), held = n.me.hand.length, ev = n.do(m); if (n.winner === p) return m; if (n.winner !== null || ev.some((e) => e.e === 'draw')) continue; if (hope(n, know) >= n.foe.life && (storm(n) || (deep && look(n, deep - 1)))) return m; } return null; };
  return look(d, 3);
}
// The cheapest of your own monsters that pay for a big one, or null.
const price = (d, p, m) => d.info(m).atk + (d.info(m).extra ? 500 : 0) + (m.plus ?? 0);
export function gifts(d, c) {
  const n = d.cost(c), f = d.me.field, l = [0, 1, 2, 3, 4].filter((z) => f[z]), sum = (g) => g.reduce((a, z) => a + price(d, d.player, f[z]) - (d.tier(c) === 2 && d.fx(f[z])?.when === 'given' ? 900 : 0) - (d.foe.aims?.some((x) => x.id === f[z].id) ? 900 : 0), 0); if (!n) return [];
  return [...l.map((z) => [z]), ...(n > 1 ? l.flatMap((a) => l.filter((b) => b > a).map((b) => [a, b])) : [])].filter((g) => d.pays(c, g)).sort((a, b) => sum(a) - sum(b))[0] ?? null;
}

// ---- how the computer answers: q as in Duel.next(). It opens a card when that saves something worth it.
const dear = (d, p, m) => (m.hidden && !m.known ? 1.5 : d.atk(p, m) / 1000 + 0.6 * d.tier(m) + (d.info(m).extra ? 0.6 : 0) + 0.4 * (isAce(d.info(m)) ? m.parts?.length ?? 0 : 0)); // what a monster on the table is worth, roughly: 1.8 a good small one, 4 a boss
// How much a spell that `a` plays would hurt the other side, on the same scale.
function harm(d, a, kind) {
  const p = 1 - a, s = d.side[p], f = d.side[a], mine = Math.max(0, ...s.field.filter(Boolean).map((m) => dear(d, p, m))), dead = Math.max(0, ...d.side.flatMap((x) => x.grave).filter((c) => c.type === 'monster').map((c) => d.info(c).atk / 1000)), last = (n) => (n >= s.life ? 9 : n / 1000);
  if (kind === 'sign') return { Dragon: 1.5, Magician: 1.2, Fish: mine - 0.3, Tech: 2, Sports: 1.4, Myth: 1.2 * Math.min(2, d.ruins(a).length), Undead: 1.8, Garden: 1.8, Dino: 2, Shadow: 1.2, Candy: 0.5 * s.field.filter(Boolean).length, Clockwork: 2, Arcade: 1.5,
    Topology: 1.6, Trooper: d.ranks(p).slice(0, 2).reduce((n, z) => n + dear(d, p, s.field[z]), -1), Bird: 0.8 * s.field.filter(Boolean).length, Starship: 1.4, Puppy: 1.6, Egypt: mine - 0.3, Puppet: d.ranks(p).length > 1 ? 2 : 0, Norse: s.field.reduce((n, m) => n + (m ? dear(d, p, m) : 0), -0.5) }[f.style] ?? 1.5;
  return { way: 3, make: 2.4, field: 0.6 + 0.5 * f.field.filter(Boolean).length, smite: mine, gale: 1 + s.back.filter(Boolean).length, draw: 2.2, revive: dead, burn: last(SPELLS.burn.n), equip: 1.6, mend: 1.2, hush: 1.2, dusk: 1.6, bolt: s.back.filter(Boolean).length > 1 ? 2 : 1.2 }[kind] ?? 1;
}
export function reply(d, { p, when, z, t, may, kind }) {
  const s = d.side[p], a = 1 - p, at = (k) => may.find((i) => s.back[i].kind === k) ?? null, mine = p === d.player, m = d.me.field[z], paid = s.hand.length > 3 ? 1.5 : s.hand.length > 1 ? 2 : 2.4;
  if (when === 'fall') return at('sign'); if (when === 'set') return at('bolt'); if (when === 'spell' && at('bolt') !== null) return at('bolt');
  if (when === 'spell') return harm(d, a, kind) >= paid ? at('deny') : null;
  if (when === 'open') { // a card of the other side that has just been opened, against a monster of yours or against your own answer
    if (d.chain.when === 'fall') return 1.8 >= paid ? at('deny') : null; // for or against a hero who gets up
    const c = d.chain, x = c.when === 'attack' ? d.strike(d.player, m) - (c.t === null ? 0 : d.power(1 - d.player, d.foe.field[c.t])) : 0, wins = mine && c.when === 'attack' && x >= d.foe.life && (c.t === null || d.foe.field[c.t].pos === 'atk');
    const loss = c.when === 'spell' ? (mine ? harm(d, p, c.card.kind) : 0) : c.when === 'set' ? 1 : mine ? (kind === 'hush' ? 1.2 : dear(d, p, m)) : dear(d, a, m) - 0.3;
    return wins || loss >= paid ? at('deny') : null;
  }
  const A = d.strike(a, m), safe = d.side[a].shield, strong = d.atk(a, m) / 1000 + 0.6 * d.tier(m), f = EFFECTS[m.slug];
  if (when === 'summon') {
    const beats = !s.field.some((x) => x && !x.hidden && d.power(p, x) >= A);
    if (at('pit') !== null && !safe && (A >= 1800 || d.tier(m) || beats)) return at('pit');
    return beats && A >= 2300 && f?.when === 'come' && ['kill', 'return', 'burn', 'weaken'].includes(f.deed) && s.field.some(Boolean) ? at('dusk') : null;
  }
  const x = t === null ? null : s.field[t], B = x ? d.power(p, x) : 0, open = !!x && !x.hidden, falls = !!x && !s.shield && (open ? A >= B : true), loss = x && !(open && x.pos === 'atk') ? 0 : Math.max(0, A - B);
  if (open && x.pos === 'atk' && A >= B && B + SPELLS.equip.n >= A && at('equip') !== null) return at('equip');
  if (at('sign') !== null) { const v = quarrel(d, a, z); if (v >= 1.5 || loss >= s.life || loss >= 1500) return at('sign'); }
  const much = falls && (d.atk(p, x) >= 1800 || d.tier(x) > 0 || (!!x.leaf && !d.stood(p)) || (x.parts?.length ?? 0) > 1); // more than a small one is at stake
  if (at('mirror') !== null && !safe && (A >= 1700 || loss >= 1000 || loss >= s.life || much)) return at('mirror');
  if (!much && loss < 1500 && loss < s.life) return null;
  return strong >= 2.2 || at('hush') === null ? at('dusk') ?? at('hush') : at('hush');
}
// The powers of its own monsters: is one of them worth its price just now? s: what think() sees. All on the scale of dear().
function powers(d, s) {
  const p = d.player, me = d.me, foe = d.foe; let got = null, most = 0.25;
  for (const { m, z } of s.own) {
    if (!d.canStart(z)) continue;
    const f = EFFECTS[m.slug], l = d.marks(m), A = d.strike(p, m), others = f.cost === 'give' ? s.own.filter((x) => d.gives(z).includes(x.z)) : [], give = others[0]; let at;
    // What the monster would do instead: strike freely, or beat something.
    const blow = !d.canAttack(z) ? 0 : d.direct(z) ? A / 900 : Math.max(0, ...foe.field.filter((x) => x && plain(x) && d.power(1 - p, x) < A).map((x) => 0.4 + dear(d, 1 - p, x)));
    const cost = { card: me.hand.length > 3 ? 0.7 : me.hand.length > 1 ? 1.1 : 1.5, life: me.life - f.pay < 1500 ? 9 : f.pay / (me.life > 5000 ? 1500 : 1000), give: give ? dear(d, p, give.m) : 9, rest: blow, part: 0.8, free: 0 }[f.cost];
    const gain = {
      kill: () => { if (foe.shield) return 0; at = s.target(l); const x = foe.field[at], v = dear(d, 1 - p, x); return d.power(1 - p, x) < s.strike ? 0.6 * v : v + 0.3; }, return: () => { at = s.target(l); const x = foe.field[at], v = dear(d, 1 - p, x); return plain(x) && d.power(1 - p, x) < s.strike ? 0.5 * v : 0.9 * v; },
      tire: () => { at = s.target(l); const x = foe.field[at]; return d.atk(1 - p, x) >= s.best ? 0.5 * dear(d, 1 - p, x) : 0.4; }, row: () => { at = s.rear(l); return s.behind(at); }, veil: () => { at = s.blind(l); return at === null ? 0 : 0.4 + dear(d, 1 - p, foe.field[at]); },
      burn: () => (f.n / 1000) * (foe.life <= 3000 ? 1.6 : 1), heal: () => f.n / (me.life < 3000 ? 900 : 1600), draw: () => f.n, drop: () => 1.1, raise: () => 1.4, call: () => 1.4, weaken: () => (f.n / 1000) * s.open.length + (A <= s.wall && A + f.n > s.wall ? 1 : 0), token: () => 0.7 * Math.min(f.n, RULES.zones - s.own.length), hide: () => { const T = Math.max(0, ...s.open.map((x) => d.atk(1 - p, x))); return T < A ? 0 : T < d.def(p, m) ? 1.5 : 0.4; },
      mark: () => { const now = outlook(d), up = (t) => outlook(d, (c) => c.start(z, { at: t, give: give?.z })); at = top(l, up); return up(at) - now + 0.3; }, // it costs nothing
      lock: () => { at = s.target(l); return 0.7 * dear(d, 1 - p, foe.field[at]) - (foe.life < 1500 ? 0.4 : 0); },
      lift: () => { const T = Math.max(0, ...s.open.map((x) => d.atk(1 - p, x))), hit = danger(d, s.own.length - 1); return d.canAttack(z) || hit >= me.life - 1000 ? 0 : (T >= A ? 0.6 * dear(d, p, m) : 0.4) - hit / 2500; },
      spit: () => 1.2, feud: () => { at = top(l, (z) => quarrel(d, 1 - p, z)); return at === null ? 0 : quarrel(d, 1 - p, at); },
      grow: () => (A < s.wall && A + f.n > s.wall ? 1.9 : 0.9) * (f.n / 800), twice: () => (!foe.field.some(Boolean) ? A / 900 : foe.field.filter((x) => x && plain(x) && d.power(1 - p, x) < A).length > (d.has(m, 'hard') ? 0 : 1) ? 1.8 : foe.field.filter(Boolean).length === 1 && s.open.some((x) => d.power(1 - p, x) < A) ? A / 1000 : 0),
    }[f.deed]?.() ?? 0.8, g = at ?? undefined; // 0.8: a deed that nobody has valued yet
    if (at !== null && gain - cost > most) { most = gain - cost; got = () => d.start(z, { at: g, give: f.cost === 'give' ? give.z : undefined }); }
  }
  return got;
}
// What the effect of a monster in the hand is worth just now, in ATK: a small one that draws goes before a plain one that strikes a little harder.
const LURE = { light: 0.5, come: 1, flip: 0.6, fall: 0.5, hurt: 0.4, main: 0.6, turn: 0.8, stand: 0.4, win: 0.3, stack: 0.2, given: 0.2, leave: 0, hold: 0.6 };
function lure(d, c, wall) {
  if (d.is(d.player, 'Dragon') && d.me.hand.some((x) => x.slug && d.bonded(c.slug, x.slug))) return 1500; // the rider first: his dragon waits in the hand
  const f = EFFECTS[c.slug]; if (!f || (f.deed === 'surge' && !d.me.summoned)) return 0; const p = d.player, q = 1 - p, open = d.foe.field.filter((m) => m && !m.hidden), now = f.when === 'come' || f.when === 'flip', beaten = d.info(c).atk + d.bonus(d.me) < wall;
  const v = { draw: () => 700 * Math.min(2, f.n), burn: () => f.n, heal: () => f.n * 0.5, kill: () => (!now || d.top(q, f.n) >= 0 ? 1500 : 0), return: () => (open.length ? 1000 : 0), tire: () => (open.length ? 600 : 0), weaken: () => (open.length ? f.n : 0), row: () => (d.behind(q).length ? 800 : 0),
    drop: () => (d.foe.hand.length ? 700 : 0), token: () => 500 * f.n, raise: () => (!now || d.me.grave.some((x) => x.type === 'monster' && !d.tier(x)) ? 1200 : 0), call: () => 1200, pupil: () => 1200, grow: () => f.n, hard: () => (beaten ? 1500 : 500), surge: () => 2 * f.n, face: () => (open.length ? 1000 : 300), unused: () => 1000, recall: () => (d.me.count > 1 ? 1000 : 0), aura: () => f.n * 2 * d.me.field.filter(Boolean).length, lord: () => f.n * 4 }[f.deed]?.() ?? 500;
  return v * LURE[f.when];
}
// Would this one fill a place that is still empty in the sum? Then it goes before one that strikes a little harder.
function wanted(d, c) {
  const { ace, call } = STYLES[d.me.style] ?? {}; if (!ace || call !== 'sum' || d.me.style === 'Clockwork' || !d.me.extra.length || d.stood(d.player)) return 0; const need = d.recipe(d.me.extra[0]).missing.map((slug) => d.cards[slug]).filter(Boolean);
  return need.some((x) => x.slug === c.slug || (x.level === d.info(c).level && !(d.me.style === 'Shadow' && x.slug === 'chochinra'))) ? 900 : 0;
}
// Where one that bars its opposite should stand: across from the strongest that can be barred, best beside its own.
function across(d, c) {
  const p = d.player, g = gifts(d, c) ?? [], l = [0, 1, 2, 3, 4].filter((z) => g.includes(z) || d.vacant(p, z)), v = (z) => { const x = d.foe.field[4 - z]; return (x && !x.hidden ? dear(d, 1 - p, x) : 0) + 0.1 * d.beside(p, z); };
  return l.length ? top(l, v) : undefined;
}
// Which card of the hand goes onto which: the weakest that is not needed for the next summon, onto the one that has most parts already, or else onto the strongest.
// Which gear goes into the clock: whoever helps most, once a guard stands on the table.
function winding(d) {
  const l = [...d.me.hand.filter((c) => c.slug).map((c) => ({ id: c.id })), ...[0, 1, 2, 3, 4].map((z) => ({ z }))].filter((x) => ![null, STYLES.Clockwork.n].includes(d.winds(x))); if (!l.length) return null;
  const up = (x) => outlook(d, (t) => t.wind(x)), x = top(l, up); return up(x) > outlook(d) - 1 ? () => d.do({ a: 'wind', ...x }) : null;
}
function docking(d) {
  const f = d.me.field, l = d.me.hand.filter((c) => d.canDock(c)); if (!l.length || (!d.me.summoned && l.length < 2 && !d.stood(d.player))) return null;
  const z = top(d.docks(), (q) => d.atk(d.player, f[q]) + 1e4 * (f[q].parts?.length ?? 0) - (f[q].stuck ? 900 : 0)); return () => d.dock(top(l, (c) => -d.info(c).atk).id, z);
}
// What a rival may know besides monsters and its deck's power, in the order in which a tour teaches it: every new one knows one more.
// Whom the computer drafts: who is still missing for the captain, else the strongest.
function scout(d, l) { return top(l, (c) => (c.kind ? 0 : wanted(d, c) + d.info(c).atk + 0.4 * d.info(c).defense - (d.me.hand.some((x) => x.slug === c.slug) ? 200 : 0))); }
// Is it good to take a dish or a knot apart now? By how both sides stand after the attacks of this turn.
function undo(d) {
  const l = [0, 1, 2, 3, 4].filter((z) => d.canSplit(z)); if (!l.length) return null;
  const now = outlook(d), o = top(l.map((z) => ({ z, up: outlook(d, (t) => t.split(z)) - now - 0.4 })), (x) => x.up); return o.up > 0.1 ? () => d.split(o.z) : null;
}
export const TRICKS = ['field', 'burn', 'equip', 'sign', 'power', 'mend', 'smite', 'draw', 'mirror', 'dusk', 'gale', 'pit', 'bolt', 'revive', 'hush', 'set', 'deny'];
export function think(d, tricks = TRICKS.length) { // tricks: how many of them it knows
  const p = d.player, me = d.me, foe = d.foe, q = 1 - p, way = me.style;
  if (d.winner !== null) return null;
  const knows = (k) => { const i = TRICKS.indexOf(k); return i < tricks; };
  const kill = deadly(d, knows); if (kill) return () => d.do(kill); // the win lies on the table
  const seen = foe.field.filter(Boolean), face = seen.filter(plain).map((m) => d.power(q, m)); // what an attack has to beat
  const wall = Math.max(0, Math.min(Math.max(0, ...face), ...foe.field.map((m, t) => (m && open(m) && m.id !== me.mark && pinch(d) ? Math.max(...seen.filter(plain).map((x, i) => (x === m ? face[i] - pinch(d) : face[i]))) : 1e5)))); // with the mark on one of them, where that helps
  const plan = (after) => { // after: the battle is over, what is left goes to the table
    const worth = (c) => d.info(c).atk; // what a monster is good for in this deck
    const own = me.field.map((m, z) => ({ m, z })).filter((x) => x.m).sort((a, b) => d.atk(p, a.m) - d.atk(p, b.m));
    const threat = Math.max(0, ...seen.filter((m) => !m.hidden).map((m) => d.atk(q, m))); // what may attack a new monster
    const best = Math.max(0, ...own.filter((x) => x.m.pos === 'atk' || d.canTurn(x.z)).map((x) => d.atk(p, x.m)));
    const lies = me.back.filter((b) => b && !b.up), slots = me.back.filter((b) => !b).length, has = (k) => (knows(k) ? [...me.hand, ...lies].find((c) => c.kind === k && d.canPlay(c)) : undefined), spells = me.hand.some((c) => c.type === 'spell' && c.kind !== 'sign' && !SPELLS[c.kind].trap && d.canPlay(c));
    if (has('way')) return () => d.play(has('way').id);
    // Give up the weakest monsters, only for something clearly stronger, and never the last walls or the last drain.
    const worthy = (c) => {
      const n = d.cost(c), give = gifts(d, c);
      if (!give || (!n && d.free(p) === undefined)) return false;
      if (n && foe.field.some((m) => m && !m.hidden && d.canBattle() && EFFECTS[m.slug]?.when === 'main' && EFFECTS[m.slug].deed === 'return' && d.atk(q, m) >= d.info(c).atk + d.bonus(me))) return false; // it would only be sent back again
      return !n || worth(c) > Math.max(...give.map((z) => price(d, p, me.field[z])));
    };
    // What to hit: the monster that is worth most, or the card behind that does most harm.
    const target = (l) => top(l.filter((z) => z < 5), (z) => dear(d, q, foe.field[z])), behind = (z) => (z === 5 ? 1.2 : !foe.back[z].up ? 1.6 : 2.6), rear = (l) => top(l, behind);
    const open = seen.filter((m) => !m.hidden), ready = own.filter((x) => d.canAttack(x.z)), strike = Math.max(0, ...ready.map((x) => d.strike(p, x.m)));
    // Turned face-down it can be beaten: the one that stands in the way.
    const blind = (l) => (d.canBattle() && !me.hushed ? top(l.filter((z) => z < 5 && d.power(q, foe.field[z]) >= strike && d.def(q, { ...foe.field[z], pos: 'def' }) < strike), (z) => dear(d, q, foe.field[z])) : null);
    const s = { p, q, own, best, wall, seen, spells, worthy };
    if (!me.ground && has('field') && (own.length && !me.home || way === 'Magician')) return () => d.play(has('field').id);
    for (const k of ['mirror', 'pit', 'deny', 'draw', 'gale']) if (has(k) && (k !== 'deny' || (me.hand.length > 2 && !lies.some((x) => x.kind === k)))) return () => d.play(has(k).id);
    if (has('revive') && me.grave.some((c) => c.type === 'monster' && d.info(c).atk >= 1700)) return () => d.play(has('revive').id);
    if (has('smite') && !foe.shield && (wall >= 2000 || seen.length > 2)) return () => d.play(has('smite').id, undefined, target(d.marks(has('smite'))));
    if (has('burn')) return () => d.play(has('burn').id);
    const hold = (k) => { const c = me.hand.find((x) => x.kind === k); return c && knows(k) && knows('set') && slots > 1 && !lies.some((x) => x.kind === k) ? () => d.set(c.id) : null; }; // kept for the rival's turn
    if (has('bolt')) { const at = rear(d.marks(has('bolt'))); if (behind(at) > 2 || (behind(at) > 1.5 && ready.length) || (at === 5 && open.length > 1)) return () => d.play(has('bolt').id, undefined, at); }
    if (has('dusk')) { const at = blind(d.marks(has('dusk'))); if (at !== null) return () => d.play(has('dusk').id, undefined, at); }
    for (const k of ['bolt', 'dusk']) if (hold(k)) return hold(k);
    if (way === 'Hero' && own.length && hold('sign')) return hold('sign');
    if (hold('hush')) return hold('hush');
    if (has('hush') && !lies.includes(has('hush')) && !foe.hushed && seen.some((m) => !m.hidden) && (me.life < 5000 || wall > best)) return () => d.play(has('hush').id);
    if (has('mend') && me.life < 7000) return () => d.play(has('mend').id);
    if (way === 'Magician' && own.length < 5 && me.ground && has('field')) return () => d.play(has('field').id); // one more ink creature
    const sign = () => {
      const c = has('sign'), z = c && WHEN[way](d, s), aims = c && d.aims(c);
      return !c ? null : aims ? (aims.includes(z) ? () => d.play(c.id, z) : null) : z === true ? () => d.play(c.id) : d.marks(c)?.includes(z) ? () => d.play(c.id, undefined, z) : null;
    }, clear = CLEARS.includes(way) && sign(); if (clear) return clear;
    { const c = !STYLES[way]?.ace && has('make'), o = c && bring(d, c); if (o) return () => d.play(c.id, o.z, undefined, o.x.id); } // the deck's own card calls a great one
    { const go = hail(d); if (go) return go; }
    if (!after && knows('power')) { const go = undo(d); if (go) return go; }
    // A set monster turns over when it has an effect for it.
    const trick = (slug) => { const f = EFFECTS[slug]; return f?.when === 'flip' && (f.deed === 'kill' ? d.top(q, f.n) >= 0 : f.deed === 'return' ? seen.length > 0 : true); };
    const pick = () => {
      const can = me.hand.filter((c) => d.canSummon(c) && worthy(c)), free = can.filter((c) => !d.cost(c));
      // Holding a two-tribute monster with one body on the field: bring a second body first, then the giant.
      const giant = me.hand.some((c) => c.type === 'monster' && d.cost(c) === 2), two = free.find((c) => d.weight(c) === 2), have = own.reduce((n, x) => n + d.weight(x.m), 0);
      if (giant && two && have < 2 && !can.some(d.tier, d)) return two; // one that counts as two waits for it
      return top(giant && have === 1 && free.length && best >= wall ? free : can, (c) => worth(c) + lure(d, c, wall) + wanted(d, c) - 120 * me.hand.indexOf(c)); // who has waited longest comes a little sooner
    };
    const dare = trails(d) ? 0.3 : 0, c = pick(); // behind, it prefers the open field
    if (c) {
      const i = d.info(c), n = d.cost(c), arrives = i.atk + d.bonus(me) + d.lift(p, null, d.free(p) ?? 0), weak = arrives < wall;
      const f = EFFECTS[c.slug], shows = f?.when === 'come' && (n || f.deed !== 'draw' || me.life > 3000) // its effect does something: then it stays open
        && { kill: () => d.top(q, f.n) >= 0, row: () => d.behind(q).length > 0, return: () => open.length > 0, tire: () => open.length > 0, weaken: () => open.length > 0, raise: () => me.grave.some((x) => x.type === 'monster' && !d.tier(x)), drop: () => foe.hand.length > 0, token: () => own.length < 4, pupil: () => own.length < 5, past: () => d.canBattle() && !me.hushed && seen.length > 0 }[f.deed]?.() !== false;
      const airy = !n && d.on(p) && f?.when !== 'flip' && (way === 'Puppy' || (way === 'Hero' && knows('make') && [...me.hand, ...lies].some((x) => x.kind === 'make'))); // open it calls a friend, or changes
      const hide = !d.openly(c) ? true : airy ? false : shows ? false : EFFECTS[c.slug]?.when === 'flip' ? true : weak && (i.defense >= 1200 || arrives < threat);
      // set only where that leaves it better off than standing open and striking what it can
      if (hide && d.openly(c) && f?.when !== 'flip' && way !== 'Kitchen') { const g = gifts(d, c), as = (hidden) => outlook(d, (t) => t.summon(c.id, { hidden, tributes: g })); if (as(false) > as(true) - dare) return () => d.summon(c.id, { hidden: false, tributes: g, zone: f?.deed === 'face' ? across(d, c) : undefined }); }
      const to = !hide && f?.deed === 'face' ? across(d, c) : undefined; return () => d.summon(c.id, { hidden: hide, tributes: gifts(d, c), zone: to });
    }
    const snap = knows('power') && (docking(d) ?? winding(d)); if (snap) return snap;
    const early = sign(); if (early) return early;
    if (way === 'Puppet' && hold('sign')) return hold('sign');
    const power = knows('power') && powers(d, { own, open, target, rear, behind, blind, wall, best, strike }); if (power) return power;
    for (const { m, z } of own) {
      if (!d.canTurn(z)) continue;
      const strong = d.atk(p, m) >= wall;
      if (!after && m.pos === 'def' && ((strong && !me.hushed) || (m.hidden && !(m.known && d.has({ ...m, hidden: false }, 'hard')) && trick(m.slug)))) return () => d.turnTo(z);
      if (dare && !after && m.pos === 'def' && !strong && way !== 'Kitchen' && !me.hushed && d.canBattle() && outlook(d, (t) => t.turnTo(z)) > outlook(d) - dare) return () => d.turnTo(z);
      if (m.pos === 'atk' && ((!strong && d.def(p, m) > d.atk(p, m)))) return () => d.turnTo(z);
    }
    if (has('equip')) {
      const t = top(own.filter((x) => !x.m.hidden && x.m.pos === 'atk'), (x) => d.atk(p, x.m));
      const turns = t && d.atk(p, t.m) <= wall && d.atk(p, t.m) + SPELLS.equip.n > wall; // it wins a battle now
      if (t && !turns && hold('equip')) return hold('equip');
      if (t && (turns || !lies.includes(has('equip')))) return () => d.play(has('equip').id, t.z);
    }
    const late = sign();
    if (late) return late;
    // With nothing set, an answer that is of no use just now is laid down: the rival cannot know.
    const bluff = knows('set') && !lies.length && slots > 2 && me.hand.find((c) => c.type === 'spell' && c.kind !== 'sign' && d.canSet(c) && !d.canPlay(c));
    if (bluff) return () => d.set(bluff.id);
  };
  const first = d.phase === 'main' && plan(); if (first) return first;
  const next = blow(d); if (next) return () => d.attack(...next);
  return (d.phase === 'battle' && plan(true)) || rest(d);
}
// What the rival could take with his next attacks if only so many of yours stood guard, in life points.
function danger(d, guards) { return d.foe.hushed || d.me.shield ? 0 : d.foe.field.filter(open).map((m) => d.atk(1 - d.player, m)).sort((a, b) => b - a).slice(guards).reduce((a, x) => a + x, 0); }
// Before the turn ends: whoever would throw cards away, has done nothing with a full hand, or trails plays what there is, also cards it does not know well.
function rest(d) {
  const { me, foe, player: p } = d, q = 1 - p; if (!(me.hand.length > RULES.most || (me.hand.length > 3 && !me.summoned) || (trails(d) && me.hand.length > 2))) return null;
  const own = [0, 1, 2, 3, 4].filter((z) => me.field[z]), wall = Math.max(0, ...foe.field.filter((m) => m && plain(m)).map((m) => d.atk(q, m)));
  const new_ = top(me.hand.filter((c) => c.type === 'monster' && d.canSummon(c)).map((c) => ({ c, g: gifts(d, c) })).filter(({ c, g }) => g && (!g.length || d.info(c).atk > Math.max(...g.map((z) => d.info(me.field[z]).atk)))), (x) => d.info(x.c).atk);
  if (new_) { const { c, g } = new_; return () => d.summon(c.id, { hidden: !d.openly(c) || d.info(c).atk + d.bonus(me) < wall && d.info(c).defense >= d.info(c).atk - 600, tributes: g }); }
  for (const k of ['draw', 'way', 'field', 'revive', 'mend', 'burn', 'gale', 'hush', 'smite', 'bolt', 'equip']) {
    const c = me.hand.find((x) => x.kind === k && d.canPlay(x)); if (!c || (k === 'field' && (me.ground || me.home || !own.length)) || (k === 'smite' && (me.life < 3000 || foe.shield)) || (k === 'hush' && (foe.hushed || !foe.field.some(open)))) continue;
    if (k === 'equip') { const z = top(own.filter((x) => d.aims(c).includes(x) && me.field[x].pos === 'atk'), (x) => d.atk(p, me.field[x])); if (z !== null) return () => d.play(c.id, z); continue; }
    const l = d.marks(c); return () => d.play(c.id, undefined, l ? top(l, (z) => (k === 'bolt' ? (z === 5 ? 1 : 2) : dear(d, q, foe.field[z]))) : undefined);
  }
  const mark = trails(d) && ['Puppy'].includes(me.style) && own.length && me.hand.find((c) => c.kind === 'sign' && d.canPlay(c)); if (mark) return () => d.play(mark.id);
  const set = me.hand.find((c) => d.canSet(c)); return set ? () => d.set(set.id) : null;
}
