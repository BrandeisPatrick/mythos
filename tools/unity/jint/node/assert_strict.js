const show = (x) => { try { return JSON.stringify(x)?.slice(0, 300); } catch { return String(x); } }, fail = (m, d) => { throw m instanceof Error ? m : new Error(m ? `${m} (${d})` : d); };
const kind = (x) => Object.prototype.toString.call(x), same = (a, b) => {
  if (Object.is(a, b)) return true; if (typeof a !== 'object' || typeof b !== 'object' || !a || !b || kind(a) !== kind(b) || Object.getPrototypeOf(a) !== Object.getPrototypeOf(b)) return false;
  if (a instanceof Set) return a.size === b.size && [...a].every((x) => b.has(x) || [...b].some((y) => same(x, y))); if (a instanceof Map) return a.size === b.size && [...a].every(([k, v]) => b.has(k) && same(v, b.get(k)));
  const k = Object.keys(a), l = Object.keys(b); return k.length === l.length && (!Array.isArray(a) || a.length === b.length) && k.every((x) => Object.hasOwn(b, x) && same(a[x], b[x]));
};
const right = (e, want) => !want || (want instanceof RegExp ? want.test(String(e)) : typeof want === 'function' ? e instanceof want || want(e) === true : Object.keys(want).every((k) => (want[k] instanceof RegExp ? want[k].test(e[k]) : same(e[k], want[k]))));
const assert = (x, m) => { if (!x) fail(m, `${show(x)} is not true`); };
Object.assign(assert, { ok: assert, equal: (a, b, m) => { if (!Object.is(a, b)) fail(m, `${show(a)} is not ${show(b)}`); }, notEqual: (a, b, m) => { if (Object.is(a, b)) fail(m, `both ${show(a)}`); },
  deepEqual: (a, b, m) => { if (!same(a, b)) fail(m, `${show(a)} differs from ${show(b)}`); }, notDeepEqual: (a, b, m) => { if (same(a, b)) fail(m, `both ${show(a)}`); },
  match: (s, r, m) => { if (!r.test(s)) fail(m, `${show(s)} does not match ${r}`); }, doesNotMatch: (s, r, m) => { if (r.test(s)) fail(m, `${show(s)} matches ${r}`); }, fail: (m) => fail(m, 'failed'),
  throws: (f, want, m) => { let e, did = false; try { f(); } catch (x) { did = true; e = x; } if (!did) fail(typeof want === 'string' ? want : m, 'did not throw'); if (typeof want !== 'string' && !right(e, want)) fail(m, `threw ${e}`); },
  doesNotThrow: (f, m) => { try { f(); } catch (e) { fail(m, `threw ${e}`); } }, rejects: async (p, want, m) => { let did = false; try { await (typeof p === 'function' ? p() : p); } catch (e) { did = true; if (!right(e, want)) fail(m, `threw ${e}`); } if (!did) fail(m, 'did not reject'); } });
assert.strictEqual = assert.equal; assert.deepStrictEqual = assert.deepEqual; export default assert;
