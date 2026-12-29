// The middle of a duel of two decks that stack: my ace has been called and carries whom it took in.
export const stacked = (p, mine, foe) => p.evaluate(async ([mine, foe]) => {
  game.pace = 0.01; game.fast = true; game.begin(mine, foe, 3, 0); document.getElementById('upright').click(); const d = game.d, small = d.me.deck.concat(d.me.hand).filter((c) => c.slug && !c.extra), [ace] = d.side[0].extra;
  d.turn = 5; d.player = 0; d.side[0].field = [0, 1, 2, 3, 4].map((z) => (z < 3 ? { id: 900 + z, slug: small[z].slug, pos: 'atk', hidden: false, attacked: false, turned: false, plus: 0, guard: 0 } : null)); game.draw();
  for (let i = 0; i < 200 && game.busy; i++) await new Promise((ok) => setTimeout(ok, 50)); await game.act({ a: 'call', as: ace.id }); for (let i = 0; i < 200 && game.busy; i++) await new Promise((ok) => setTimeout(ok, 50)); game.fast = false; game.pace = 1;
  const m = d.side[0].field.find((x) => x?.slug === ace.slug); return m ? Object.entries(m).filter(([, v]) => Array.isArray(v) && v.length).map(([k, v]) => `${k} ${v.length}`).join() : null;
}, [mine, foe]);
