// The icon of the game: the gold star of our card back, on a field of 1000. For the Home Screen (tools/home-art.mjs) and the Mac app (tools/apps/mac.mjs).
// part: how much of it the star takes; a round Android mask cuts off all but the middle 80 %.
const at = (r, a) => [(500 + r * Math.sin(a)).toFixed(1), (500 - r * Math.cos(a)).toFixed(1)].join(' ');
function star(n, far, near, turn, light, dark) { let s = ''; for (let i = 0; i < n; i++) { const a = turn + (i * 2 * Math.PI) / n, h = Math.PI / n; s += `<path d="M500 500L${at(near, a - h)}L${at(far, a)}Z" fill="${light}"/><path d="M500 500L${at(far, a)}L${at(near, a + h)}Z" fill="${dark}"/>`; } return s; } // every point has a lit and a dark side, as on the card
const rays = Array.from({ length: 24 }, (_, i) => { const a = (i * Math.PI) / 12; return `<path d="M500 500L${at(900, a - 0.045)}L${at(900, a + 0.045)}Z" fill="#fff" opacity=".07"/>`; }).join('');
// room: empty edge around the tile, round: its corners, both out of 1024, as a Mac wants them.
export const icon = (part, { room = 0, round = 0 } = {}) => { const s = drawn(part); return room ? `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1024 1024" width="1024" height="1024"><defs><clipPath id="tile"><rect x="${room}" y="${room}" width="${1024 - 2 * room}" height="${1024 - 2 * room}" rx="${round}"/></clipPath></defs><g clip-path="url(#tile)">${s.replace('<svg ', `<svg x="${room}" y="${room}" width="${1024 - 2 * room}" height="${1024 - 2 * room}" `)}</g></svg>` : s; };
const drawn = (part) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><defs><radialGradient id="g"><stop offset="0" stop-color="#3550c4"/><stop offset="1" stop-color="#17226b"/></radialGradient></defs>
<rect width="1000" height="1000" fill="url(#g)"/>${rays}<g transform="translate(500 500) scale(${part}) translate(-500 -500)">
<circle cx="500" cy="500" r="452" fill="none" stroke="#d9a93c" stroke-width="16"/>
<g transform="translate(0 14)" opacity=".35">${star(8, 400, 170, Math.PI / 8, '#060b2c', '#060b2c')}${star(4, 420, 190, 0, '#060b2c', '#060b2c')}</g>
${star(8, 330, 190, Math.PI / 8, '#e0ad3f', '#9c6a1c')}${star(4, 420, 170, Math.PI / 4, '#ecbd50', '#a8741f')}${star(4, 430, 190, 0, '#ffe08a', '#c08a2b')}
<circle cx="500" cy="500" r="168" fill="#c08a2b"/><circle cx="500" cy="500" r="146" fill="#fbf6e6"/>${star(4, 122, 34, Math.PI / 4, '#e0ad3f', '#9c6a1c')}${star(4, 136, 40, 0, '#ecbd50', '#a8741f')}<circle cx="500" cy="500" r="26" fill="#ffe08a"/></g></svg>`;
