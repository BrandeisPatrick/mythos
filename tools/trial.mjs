// For looking at decks whose monsters are not all built yet: a list of monsters for the page in which those still missing borrow the picture and the figure of another one.
import path from 'node:path'; import fs from 'node:fs'; import { all, guests } from '../game/cast.js';
const root = path.resolve(import.meta.dirname, '..');
const there = (f) => fs.existsSync(path.join(root, 'assets/monsters', f)), lent = { galerin: 'parryx', lancerin: 'hoplyon', alarin: 'alcyrix', cinderin: 'embrath', tomatoad: 'jellop', emmentail: 'kitsune', porkullis: 'nougarde', mantamelt: 'rouladon', submoray: 'slicerath', sandwyrm: 'confectra' };
export const index = [...all, ...guests.map((g) => {
  const own = there(`${g.slug}/${g.slug}_web.glb`), b = own ? JSON.parse(fs.readFileSync(path.join(root, `assets/monsters/${g.slug}/${g.slug}.json`))) : JSON.parse(fs.readFileSync(path.join(root, `assets/monsters/${lent[g.slug] ?? 'jellop'}/${lent[g.slug] ?? 'jellop'}.json`)));
  const at = own ? '' : `../${b.slug}/`, card = own ? [`${g.slug}_card.webp`, `${g.slug}_art.png`].find((f) => there(`${g.slug}/${f}`)) : `../${b.slug}/${b.slug}_card.webp`;
  return { ...b, ...g, lore: b.lore, name: own ? b.name : `${g.slug[0].toUpperCase()}${g.slug.slice(1)}`, attribute: b.attribute, card, web: `${at}${b.slug}_web.glb`, battle: false };
})];
// One sensible click, as in tools/play.mjs, and the row before all else.
export const step = () => {
  const q = (x) => [...document.querySelectorAll(x)], btn = (t) => q('#acts button').find((x) => x.dataset.act === t), own = q('#f0 button'); if (game.d.winner !== null) return 'done'; if (btn('Pass')) { btn('Pass').click(); return 'pass'; } if (game.busy || game.d.player !== game.me) return 'wait';
  const k = game.d.check(); window.same = window.was === k ? window.same + 1 : 0; window.was = k; if (window.same > 12) { document.querySelector('#end').click(); return 'end'; }
  const go = (e, n) => { e.click(); return n; }, lit = q('#shelf .lit'), on = q('#shelf [aria-pressed=true]')[0]; if (game.d.phase === 'main' && lit.length && !on && window.same < 3) return go(lit.at(-1), 'touch'); if (on?.classList.contains('lit')) return go(on, 'make'); if (on && q('#hand .give').length) return go(q('#hand .give')[0], 'swap');
  if (!on && window.same < 2 && game.d.is(game.me, 'Kitchen') && q('#shelf button').length) return go(q('#shelf button')[0], 'look');
  const give = q('#hand .give:not([aria-pressed=true])')[0] ?? (!btn('Attack') && btn('Back') ? q('#f1 .aim,#b1 .aim,.beside.aim')[0] : null) ?? own.find((x) => x.classList.contains('aim') && x.getAttribute('aria-pressed') !== 'true'), hand = q('#hand button:not(.no)');
  return go(give ?? btn('Summon') ?? btn('Play') ?? btn('Power') ?? btn('Set') ?? (game.d.phase === 'main' ? hand.at(-1) : null) ?? q('#f1 .aim')[0] ?? btn('Attack') ?? own.find((x) => x.classList.contains('can')) ?? document.querySelector('#end'), 'other');
};
