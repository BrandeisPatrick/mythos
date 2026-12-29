// Stand-ins for the few things of a browser or of Node that the test files touch. game/rules.js needs none of them.
globalThis.URL = class { constructor(p, base) { const l = String(base).replace(/^file:\/\//, '').split('/').slice(0, -1); for (const x of p.split('/')) if (x === '..') l.pop(); else if (x !== '.') l.push(x); this.pathname = l.join('/').replace(/\/$/, '') + (/(^|\/)$|\.\.$/.test(p) ? '/' : ''); this.href = 'file://' + this.pathname; } toString() { return this.href; } };
globalThis.URLSearchParams = class { get() { return null; } };
globalThis.TextEncoder = class { encode(t) { const s = unescape(encodeURIComponent(t)); return Uint8Array.from(s, (c) => c.charCodeAt(0)); } };
globalThis.structuredClone ??= (x) => JSON.parse(JSON.stringify(x));
globalThis.performance = { now: __now }; globalThis.console = { log: (...x) => __say(x.join(' ')), error: (...x) => __say(x.join(' ')), warn: (...x) => __say(x.join(' ')) };
globalThis.process = { env: {}, argv: [] };
globalThis.__tests = [];
globalThis.__run = async () => { for (const [name, f] of __tests) { let wrong = null; try { await f({ name, diagnostic() {}, mock: {} }); } catch (e) { wrong = String(e?.stack ? `${e.message}\n${e.stack}` : e).slice(0, 900); } __done(name, wrong); } };
