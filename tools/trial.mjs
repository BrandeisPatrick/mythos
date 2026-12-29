// What the robots share that play a duel by tapping: the monsters of the page, and one sensible click after another.
export { all as index } from '../game/cast.js';
// One sensible click, as in tools/play.mjs, and whoever can be called before all else.
export const step = () => {
  const q = (x) => [...document.querySelectorAll(x)], btn = (t) => q('#acts button').find((x) => x.dataset.act === t), own = q('#f0 button'); if (game.d.winner !== null) return 'done'; if (btn('Pass')) { btn('Pass').click(); return 'pass'; } if (game.busy || game.d.player !== game.me) return 'wait';
  const k = game.d.check(); window.same = window.was === k ? window.same + 1 : 0; window.was = k; if (window.same > 12 && !q('#hand .give').length) { document.querySelector('#end').click(); return 'end'; }
  const ace = game.d.hails().length && !document.querySelector('#calls .called') && document.querySelector('.beside[data-k=extra][data-p="0"]'); if (ace) { ace.click(); return 'touch'; } // it glows beside the deck: a tap shows it large, the next one calls it
  const go = (e, n) => { e.click(); return n; }, verb = ['Cook', 'Tie', 'Bond', 'Change', 'Sunrise', 'Bloom', 'Wake', 'Write', 'Unseal', 'Feed'].map(btn).find(Boolean), called = q('#calls .ok'); if (called.length) return go(verb ?? called.at(-1), 'make'); if (verb) return go(verb, 'call'); if (q('#calls .called').length) return go(btn('Back'), 'back');
  const make = game.d.me.hand.find((c) => c.kind === 'make'), card = make && game.d.makes('make').length && q(`#hand [data-id="${make.id}"]`)[0]; if (game.d.phase === 'main' && card && window.same < 3 && card.getAttribute('aria-pressed') !== 'true' && !btn('Summon') && !btn('Play')) return go(card, 'touch');
  const give = q('#hand .give:not([aria-pressed=true])')[0] ?? (!btn('Attack') && btn('Back') ? q('#f1 .aim,#b1 .aim,.beside.aim')[0] : null) ?? own.find((x) => x.classList.contains('aim') && x.getAttribute('aria-pressed') !== 'true'), hand = q('#hand button:not(.no)').filter((x) => +x.dataset.id !== make?.id || game.d.makes('make').length);
  return go(give ?? btn('Summon') ?? btn('Play') ?? btn('Power') ?? btn('Wind') ?? btn('Set') ?? (game.d.phase === 'main' ? hand.at(-1) : null) ?? q('#f1 .aim')[0] ?? btn('Attack') ?? own.find((x) => x.classList.contains('can')) ?? document.querySelector('#end'), 'other');
};
