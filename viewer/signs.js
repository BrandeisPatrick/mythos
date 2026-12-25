// What a card or a deck does, said as short as it can be said. Only three signs, each with a number: sword (atk), shield (def), heart (life).
// Everything else is a keyword in quotes. # is the card's own number; "!" at the end: it happens to the rival (red).
// Before the bar stands the short form for small cards. The full sentence stays beside the enlarged card.
import { pt } from '../game/points.js';
import { effectSign, effectText } from '../game/effects.js';
const SAY = {
  field: 'atk+# | atk+# def+#', equip: 'atk+# | atk+# "to one monster"', smite: '"Destroy"! | "Destroy one"! "You" heart-#', mend: '"Draw 1" heart+# | heart+# "Draw 1"', burn: '"Rival"! heart-#!',
  draw: '"Draw #"', revive: '"Revive" | "Revive your strongest"', hush: '"No attack"! | "Rival cannot attack"!', gale: '"Clear row"! | "Clear the back row"!', mirror: '"Destroy"! | "On attack: destroy"', pit: '"Destroy"! | "On summon: destroy" atk#+!',
  deny: '"Stop"! | "Stops a card"! "−1 card"', dusk: '"Face-down" | "One turns face-down"', bolt: '"Clear one"! | "Destroy one back card"!',
};
const SIGN = {
  Dragon: '"Own dragon" | "Calls his dragon"', Magician: '"Rival"! heart-#! | "Rival"! heart-#! "per rune"!', Fish: '"Return"! | "Return one"!', Tech: '"Absorb" | "Absorb a fallen one"', Sports: '"Upgrade" | "Upgrade one monster"', Myth: '"# seals win"',
  Undead: '"Servants" | "Servants everywhere" "Draw 1"', Garden: '"All sprout" | "All seeds grow back"', Dino: '"2 attacks" | "One attacks twice"', Shadow: '"Set 1" | "Set one from deck"', Candy: '"Theirs"! atk-#! | "Theirs"! atk-#! def-#!', Clockwork: '"Set only"! | "Rival can only set"!',
  Arcade: '"Extra life" | "Extra life" atk+#', Racer: '"Slip past" | "Attack directly"', Band: 'atk+# | atk+# "per monster"', Western: '"Coin toss"',
  Topology: '"Swap"! | "Swap"! atk! def! "Draw 1"', Trooper: '"Destroy 2"! | "Destroy two"! "−1 monster"', Bird: '"To defence"! | "All to defence"! "No attack"!', Starship: '"Shielded" | "None can be destroyed"', Puppy: '"Draw" | "Draw 1 per monster"',
  Egypt: '"Destroy" | "Both strongest fall"', Norse: '"Destroy all" | "Destroy all monsters"', Puppet: '"They fight"! | "One strikes another"!',
};
const WAY = {
  Dragon: '"No tribute" | "His dragon: no tribute"', Magician: 'atk+# | atk+# "per spell"', Fish: '"+1 summon" | "+1 summon, then back"', Tech: '"Dock" | "Dock a small machine"', Sports: '"Swap" | "Swap after attacks"', Myth: 'def+# | def+# "in defence"',
  Undead: '"Servants" | "Servants until you have #"', Garden: '"Seeds" | "Fallen: back in # turns"', Dino: 'atk+# | atk+# "and pierce"', Shadow: '"Ambush" | "Flip: destroy one"', Candy: '"Theirs"! atk-#! | "Theirs"! atk-#! "in battle"!', Clockwork: '"Wind up" atk+# | "Wait to wind up" atk+#',
  Arcade: '"2 lives" | "Monsters: 2 lives"', Racer: 'atk+# | atk+# "per gear"', Band: 'atk+# | atk+# "per victory"', Western: '"Coin toss" | "Heads:" atk+#',
  Topology: 'atk+# | atk+# "per neighbour" "+1 set"', Trooper: '"Next one" | "The next one drops in"', Bird: '"Fly past" | "Small ones fly past"', Starship: '"Rival"! heart-#! | "Rival"! heart-#! "per resting monster"!', Puppy: '"+1 friend" | "A friend comes along"',
  Egypt: '"Mummies" | "The beaten serve you"', Norse: 'atk+# | atk+# "per 10 life lost"', Puppet: '"Turn one"! | "Turn a rival monster"!',
};
const MAKE = { Hero: '"Change" | "Change form"', Kitchen: '"Stack" | "Stack a sandwich"' };
SIGN.Hero = '"Get up" | "A hero gets up" atk+# "per fallen form"'; WAY.Hero = '"+1 change" | "A change each turn"';
SIGN.Kitchen = '"Stack" | "Stack, one part missing"'; WAY.Kitchen = '"Swap 1" | "Swap a card each turn"';
SIGN.Pixel = SIGN.Arcade; WAY.Pixel = WAY.Arcade;
const node = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };

// The same as plain pieces, for painting them on the cards of the 3D table: [{ word | sign, text, them }].
const cutUp = (line, n) => [...line.matchAll(TOKEN)].map(([, words, sign, tail, mark]) => ({ sign, text: (words ?? tail).replace('#', pt(n)).replace(/-(?=\d)/, '−'), them: !!mark }));
export const pieces = (s, deck) => cutUp(lineOf(s, deck).split('|')[0], s.n), monsterPieces = (slug) => { const f = effectSign(slug); return f ? cutUp(f.line.split('|')[0], f.n) : []; };
const TOKEN = /(?:"([^"]+)"|([a-z]+)([^\s!]*))(!?)/g, lineOf = (s, deck) => s.kind === 'way' ? WAY[deck] : s.kind === 'sign' ? SIGN[deck] : s.kind === 'make' ? MAKE[deck] : SAY[s.kind];

// A row of them. say: the sentence it stands for.
export function signs(line, n = '', say = '') {
  const row = node('span', 'fx');
  for (const [, words, name, tail, mark] of line.matchAll(TOKEN)) {
    const e = node('span', words ? 'w' : `s ${name}`, (words ?? tail).replace('#', pt(n)).replace(/-(?=\d)/, '−'));
    if (name) e.style.setProperty('--m', `var(--i-${name})`);
    if (mark) e.classList.add('them');
    row.append(e);
  }
  if (say) { row.setAttribute('role', 'img'); row.setAttribute('aria-label', say); } else row.setAttribute('aria-hidden', 'true');
  return row;
}
// s: a spell as in rules.js (or the deck's own signature card); brief: for a small card.
export function spellSigns(s, deck, brief) {
  const [a, b] = lineOf(s, deck).split('|');
  return signs(brief ? a : b ?? a, s.n, brief ? '' : s.text);
}
// What a single monster can do: { full } with its moment or its price in front, { brief } without. null: it simply fights.
export function monsterSigns(slug, brief) {
  const f = effectSign(slug); if (!f) return null;
  const [a, b] = f.line.split('|'), row = signs(brief ? a : b ?? a, f.n, brief ? '' : effectText(slug)), when = node('span', 'when', f.moment); if (f.cost) when.append(...signs(f.cost, f.pay).children);
  if (!brief && (f.moment || f.cost)) row.prepend(when); return row;
}
export const waySigns = (deck, style) => signs(WAY[deck].split('|').at(-1), style.n, style.text);
