// What the robots share that play a duel by tapping: the monsters of the page, and one sensible click after another.
export { all as index } from '../game/cast.js';
// One sensible click, as in tools/play.mjs, and the row before all else.
export const step = () => {
  const q = (x) => [...document.querySelectorAll(x)], btn = (t) => q('#acts button').find((x) => x.dataset.act === t), own = q('#f0 button'); if (game.d.winner !== null) return 'done'; if (btn('Pass')) { btn('Pass').click(); return 'pass'; } if (game.busy || game.d.player !== game.me) return 'wait';
  const k = game.d.check(); window.same = window.was === k ? window.same + 1 : 0; window.was = k; if (window.same > 12) { document.querySelector('#end').click(); return 'end'; }
  const go = (e, n) => { e.click(); return n; }, lit = q('#shelf .lit'), on = q('#shelf [aria-pressed=true]')[0]; if (game.d.phase === 'main' && lit.length && !on && window.same < 3) return go(lit.at(-1), 'touch'); if (on?.classList.contains('lit')) return go(on, 'make'); if (on && q('#hand .give').length) return go(q('#hand .give')[0], 'swap');
  const give = q('#hand .give:not([aria-pressed=true])')[0] ?? (!btn('Attack') && btn('Back') ? q('#f1 .aim,#b1 .aim,.beside.aim')[0] : null) ?? own.find((x) => x.classList.contains('aim') && x.getAttribute('aria-pressed') !== 'true'), hand = q('#hand button:not(.no)');
  return go(give ?? btn('Summon') ?? btn('Play') ?? btn('Power') ?? btn('Set') ?? (game.d.phase === 'main' ? hand.at(-1) : null) ?? q('#f1 .aim')[0] ?? btn('Attack') ?? own.find((x) => x.classList.contains('can')) ?? document.querySelector('#end'), 'other');
};
