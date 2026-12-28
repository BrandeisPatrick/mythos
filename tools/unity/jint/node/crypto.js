export const createHash = (k) => { let s = ''; return { update(t) { s += t; return this; }, digest: () => __hash(k, s) }; };
