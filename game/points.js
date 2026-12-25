// What the player reads: attack, defence and life in hundreds, as the rules count them (an attack of 2900, a life of 8000).
export const pt = (n) => Math.round(n);
export const plain = (text) => text.replace(/\bATK\b/g, 'attack').replace(/\bDEF\b/g, 'defence'); // nothing is shortened
