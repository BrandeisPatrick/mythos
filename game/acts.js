// How a monster fights and arrives, where its own clip does not say it. Measured with tools/aim.mjs.
// Every shooter's clip sends out its own shot and lands it about six metres of the model ahead, 1.4 high. The world stretches it to where the enemy really stands.
const FROM = { frostvane: 3, cindermaw: 3.2, blottle: 1.8, rhincora: 3, stylodrax: 2.7, girasolde: 2.1, campanorex: 1.3, tesserax: 1.4, draxelor: 2.8, skirrow: 3.1, salvard: 2.1, bastigon: 3.4, velocyne: 2.1, corvantis: 1.7, vigilette: 1.3, dawnkeel: 1.5, hangarde: 2, khepharon: 2.1, verdorm: 3.4, umbrelace: 2, clepsamir: 1.4, polarion: 1.3 }; // the muzzle or the mouth: up to there nothing is stretched
const END = { skirrow: 7, salvard: 6.8, vexillor: 7.4, arcwright: 7, bastigon: 7, corvantis: 7, hangarde: 6.9, dawnkeel: 6.9, polarion: 7, stylodrax: 6.8, khepharon: 5.8 }; // where it lands, if not at 6.1
const HIGH = { vigilette: 2.3, velocyne: 2.1, corvantis: 1.9, dawnkeel: 1.8, hangarde: 2.1, khepharon: 2.7 }; // rays that end higher than the rest
export const shot = (slug) => ({ from: FROM[slug] ?? 0.9, end: END[slug] ?? 6.1, high: (name) => (HIGH[slug] && /^fx_b/.test(name) ? HIGH[slug] : 1.4) });
const LATE = { kondorath: 0.26, pavorion: 0.18, bombarque: 0.12 }; // their gusts, feathers and bombs need this much longer than the clip says
export const blow = (card) => { const c = card.clips.attack, l = LATE[card.slug]; return l ? { ...c, hit: c.hit + l } : c; };
export const hovers = (card) => /Racer|Starship|Fish/.test(card.deck); // they rush in level, they do not hop
// How long it takes to become visible. Whoever comes from somewhere, or in pieces, has to be seen at once; the others take shape on their place.
export const unveil = (card) => (/Dragon|Undead|Norse|Myth|Shadow/.test(card.deck) ? 0.6 : 0.28);
// What two of them send out can hardly be seen in the clip: a wave as well, from this high (in heights of the body).
export const wave = (card) => ({ campanorex: { high: 0.72 }, kondorath: { high: 0.5, wind: true } })[card.slug];
// The clockwork animals are wound up before they wake: one turn of the key is enough to see.
export const begins = (card) => ({ pendulux: 0.55, tickit: 0.55, clepsamir: 0.55, cuculore: 0.55 })[card.slug] ?? 0;
