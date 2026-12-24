// What a card or a deck does, said as short as it can be said. Only three signs, each with a number: sword (atk), shield (def), heart (life).
// Everything else is a keyword in quotes. # is the card's own number; "!" at the end: it happens to the rival (red).
// Before the bar stands the short form for small cards. The full sentence stays beside the enlarged card.
const SAY = {
  field: 'atk+# | atk+# def+#', equip: 'atk+# | atk+# "to one monster"', smite: '"Destroy"! | "Destroy the strongest"!', mend: 'heart+#', burn: 'heart-#!',
  draw: '"Draw #"', revive: '"Revive" | "Revive your strongest"', hush: '"No attack"! | "Rival cannot attack"!', gale: '"Clear row"! | "Clear the back row"!', mirror: '"On attack" | "On attack: destroy"', pit: '"On summon" | "On summon: destroy"',
};
const SIGN = {
  Dragon: '"+1 summon"', Magician: 'heart-#! | heart-#! "per rune"!', Fish: '"Return"! | "Return the strongest"!', Tech: '"Absorb" | "Absorb a fallen one"', Sports: '"Promote" | "Promote one monster"', Myth: '"# seals win"',
  Undead: '"Revive" | "Revive from any grave"', Garden: 'heart+# | heart+# "per monster"', Dino: '"2 attacks" | "One attacks twice"', Shadow: '"Set 1" | "Set one from deck"', Candy: 'atk-#! | atk-#! def-#!', Clockwork: '"No summon"! | "Rival cannot summon"!',
  Arcade: '"Extra life" | "Extra life" atk+#', Racer: '"Slip past" | "Attack directly"', Band: 'atk+# | atk+# "per monster"', Western: '"Coin toss"',
};
const WAY = {
  Dragon: '"1 tribute" | "Bosses cost 1 tribute"', Magician: 'atk+# | atk+# "per spell"', Fish: '"Replace" | "Fallen are replaced"', Tech: 'atk+# | atk+# def+# "each turn"', Sports: '"Swap" | "Swap after attacks"', Myth: 'def+# | def+# "in defence"',
  Undead: '"Revive" | "Small ones revive"', Garden: 'heart+# | heart+# "per monster"', Dino: 'atk+# | atk+# "and pierce"', Shadow: '"Ambush" | "Flip: destroy one"', Candy: 'atk-#! | atk-#! "in battle"!', Clockwork: 'atk+# | atk+# "when resting"',
  Arcade: '"2 lives" | "Monsters: 2 lives"', Racer: 'atk+# | atk+# "when summoned"', Band: 'atk+# | atk+# "per victory"', Western: '"Coin toss" | "Heads:" atk+#',
};
const node = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };

// A row of them. say: the sentence it stands for.
export function signs(line, n = '', say = '') {
  const row = node('span', 'fx');
  for (const [, words, name, tail, mark] of line.matchAll(/(?:"([^"]+)"|([a-z]+)([^\s!]*))(!?)/g)) {
    const e = node('span', words ? 'w' : `s ${name}`, (words ?? tail).replace('#', n).replace('-', '−'));
    if (name) e.style.setProperty('--m', `var(--i-${name})`);
    if (mark) e.classList.add('them');
    row.append(e);
  }
  if (say) { row.setAttribute('role', 'img'); row.setAttribute('aria-label', say); } else row.setAttribute('aria-hidden', 'true');
  return row;
}
// s: a spell as in rules.js (or the deck's own signature card); brief: for a small card.
export function spellSigns(s, deck, brief) {
  const [a, b] = (s.kind === 'way' ? WAY[deck] : s.kind === 'sign' ? SIGN[deck] : SAY[s.kind]).split('|');
  return signs(brief ? a : b ?? a, s.n, brief ? '' : s.text);
}
export const waySigns = (deck, style) => signs(WAY[deck].split('|').at(-1), style.n, style.text);
