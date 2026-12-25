// What the player reads. The rules count in hundreds (an attack of 2900, a life of 8000); on the screen the two zeros are gone: 29 and 80.
export const pt = (n) => (Math.abs(n) >= 100 ? Math.round(n / 100) : n);
export const plain = (text) => text.replace(/\b(\d+)00\b/g, '$1').replace(/\bATK\b/g, 'attack').replace(/\bDEF\b/g, 'defence'); // and nothing is shortened
