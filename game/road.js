// The road of rivals: every other deck is a stop on it, it climbs from below, and whoever is beaten once stays gold. Which ones are beaten is kept on this device (mythos-won).
import { el, titleOf } from '../viewer/look.js';
import { ROAD } from './decks.js';
import { calm, mug, rem, tall } from './stage.js';

const $ = (id) => document.getElementById(id), KEY = 'mythos-won', PER = () => (tall() ? 6 : 7);
export function createRoad(pick) { // pick(deck): somebody touched that stop
  const record = {}, read = () => { let o = {}; try { o = JSON.parse(localStorage[KEY] ?? '{}') || {}; } catch {} for (const n of Object.keys(o)) record[n] = Math.max(record[n] ?? 0, +o[n] || 0); }; read(); // another tab may have won some meanwhile
  const won = (d) => record[d] > 0, stops = (own) => ROAD.filter((d) => d !== own); // nobody meets the own deck there
  const next = (own) => stops(own).find((d) => !won(d)) ?? stops(own)[Math.floor(Math.random() * (ROAD.length - 1))];
  function win(d) { read(); const first = !won(d); record[d] = (record[d] ?? 0) + 1; try { localStorage[KEY] = JSON.stringify(record); } catch {} return first; } // whether it was the first time
  // Where the stops are, in the letter size of the page: rows that wind upwards, the last one alone above them.
  function lay(n, w, h) {
    const per = PER(), rows = Math.ceil((n - 1) / per), top = tall() ? 3.4 : 4.6, dy = (h - top - (tall() ? 3 : 3.6)) / rows, dx = (w - 7) / (per - 1), l = [];
    for (let i = 0; i < n - 1; i++) { const r = Math.floor(i / per), k = i % per, x = r % 2 ? per - 1 - k : k; l.push([3.5 + x * dx, h - 3.2 - r * dy - (k / per) * 0.7]); } l.push([w / 2, top]); return l;
  }
  const line = (l) => l.map(([x, y], i) => { if (!i) return `M${x} ${y}`; const [a, b] = l[i - 1]; if (Math.abs(a - x) < 0.1) { const way = x > l[0][0] + 1 ? 1 : -1; return `C${a + way * 3} ${b - 0.4} ${x + way * 3} ${y + 0.4} ${x} ${y}`; } return Math.abs(b - y) > 3 ? `C${a + 3} ${b - 1.5} ${x + 9} ${y + 1.5} ${x} ${y}` : `L${x} ${y}`; }).join('');
  function draw(own, at) {
    const box = $('road'), l = stops(own), u = rem(), w = box.clientWidth / u, h = box.clientHeight / u, P = lay(l.length, w, h), far = l.findIndex((d) => !won(d)), s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', `0 0 ${w} ${h}`); s.setAttribute('aria-hidden', 'true');
    s.innerHTML = `<path d="${line(P)}"/><path class="done" d="${line(P.slice(0, (far < 0 ? l.length - 1 : far) + 1))}"/>`;
    box.replaceChildren(s, ...l.map((d, i) => { const b = el('button', `stop${won(d) ? ' gold' : ''}${i === l.length - 1 ? ' last' : i % 5 === 4 ? ' big' : ''}`); b.dataset.deck = d; b.style.left = `${P[i][0]}rem`; b.style.top = `${P[i][1]}rem`; b.append(mug(d)); b.setAttribute('aria-label', titleOf(d) + (won(d) ? ', beaten' : '')); b.onclick = () => pick(d); return b; })); mark(at);
  }
  const mark = (d) => { for (const b of $('road').querySelectorAll('.stop')) b.setAttribute('aria-pressed', b.dataset.deck === d); };
  // A piece of it, for the end of a won duel: the last ones, the one just beaten, and the way that turns gold on to the next.
  function piece(own, beaten, fresh, to) {
    const l = stops(own), i = l.indexOf(beaten), j = l.indexOf(to), show = j === i + 1 ? l.slice(Math.max(0, i - 1), i + 3) : [...(i > 0 ? [l[i - 1]] : []), beaten, to], e = el('div', `steps${fresh ? ' fresh' : ''}`); e.setAttribute('role', 'img'); e.setAttribute('aria-label', `${l.filter(won).length} of ${l.length} rivals beaten`);
    show.forEach((d, k) => { const m = mug(d, d === beaten ? 'gold now' : won(d) ? 'gold' : d === to ? 'to' : ''); if (k) e.append(el('i', show[k - 1] === beaten ? 'way now' : won(show[k - 1]) ? 'way gold' : 'way')); e.append(m); }); if (calm()) e.classList.remove('fresh'); return e;
  }
  return { won, next, win, draw, mark, piece, stops, whole: (own) => stops(own).every(won), order: (a, b, own) => stops(own).indexOf(a) - stops(own).indexOf(b) };
}
