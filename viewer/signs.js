// What a card or a deck does, said in signs. One word is one sign: a name, then a number or a mark (# is the card's own number).
// "!" at the end: it happens to the rival (red). "~": struck out. Before the bar stands the short form for small cards.
// The full sentence stays as the label for screen readers and behind the small "i".
const SAY = {
  field: 'atk+# | beast atk+# def+#', equip: 'atk+# | beast atk+#', smite: 'skull! | heart-# to skull!', mend: 'heart+#', burn: 'heart-#!',
  draw: 'hand+#', revive: 'grave to beast | grave to beast def', hush: 'atk!~', gale: 'trap!~', mirror: 'atk! skull! | trap atk! to skull!', pit: 'beast! skull! | trap beast#+! to skull!',
};
const SIGN = {
  Dragon: 'beast+1', Magician: 'rune heart-! | rune to heart-#!', Fish: 'beast! hand! | beast! to hand!', Tech: 'grave atk+ | grave to atk+½', Sports: 'swap up | beast swap up', Myth: 'def seal×#',
  Undead: 'grave atk | grave to beast atk', Garden: 'heart+# | beast to heart+#', Dino: 'atk×2', Shadow: 'deck trap | deck to trap', Candy: 'atk-#! | atk-#! def-#!', Clockwork: 'beast!~',
  Arcade: 'heart+1 | heart+1 atk+#', Racer: 'atk to | atk to heart!', Band: 'atk+# | beast to atk+#', Western: 'coin | coin to skull!',
};
const WAY = {
  Dragon: 'star7+ to flame1', Magician: 'spark to rune atk+#', Fish: 'skull to beast def', Tech: 'turn atk+# def+#', Sports: 'atk to swap atk+100', Myth: 'def def+#', Undead: 'turn grave to beast',
  Garden: 'beast to heart+# heart-#!', Dino: 'atk+# to heart!', Shadow: 'trap to skull!', Candy: 'atk-#! wait!', Clockwork: 'wait to atk+#', Arcade: 'heart×2 atk+#', Racer: 'beast to atk+#', Band: 'skull! to atk+#', Western: 'coin to atk+#',
};
// The same on a small card: only what it gives.
const GIVES = { Dragon: 'flame1', Magician: 'rune atk+#', Fish: 'beast def', Tech: 'atk+#', Sports: 'swap', Myth: 'def+#', Undead: 'grave beast', Garden: 'heart+#', Dino: 'atk+#', Shadow: 'trap skull!', Candy: 'atk-#!', Clockwork: 'wait atk+#', Arcade: 'heart×2', Racer: 'atk+#', Band: 'atk×2', Western: 'atk+#' };
const node = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };

// A row of signs. say: the sentence it stands for.
export function signs(line, n = '', say = '') {
  const row = node('span', 'fx');
  for (const w of line.trim().split(/\s+/)) {
    const [, name, tail, mark] = w.match(/^([a-z]+)([^!~]*)([!~]*)$/), e = node('span', `s ${name}`, tail.replace('#', n).replace('-', '−'));
    e.style.setProperty('--m', `var(--i-${name})`);
    if (mark.includes('!')) e.classList.add('them'); if (mark.includes('~')) e.classList.add('no');
    row.append(e);
  }
  if (say) { row.setAttribute('role', 'img'); row.setAttribute('aria-label', say); } else row.setAttribute('aria-hidden', 'true');
  return row;
}
// s: a spell as in rules.js (or the deck's own signature card); brief: for a small card.
export function spellSigns(s, deck, brief) {
  const [a, b] = (s.kind === 'way' ? `${GIVES[deck]} | ${WAY[deck]}` : s.kind === 'sign' ? SIGN[deck] : SAY[s.kind]).split('|');
  return signs(brief ? a : b ?? a, s.n, brief ? '' : s.text);
}
export const waySigns = (deck, style) => signs(WAY[deck], style.n, style.text);
