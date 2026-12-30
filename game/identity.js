// Keep the four rule keys and deck palette stable across the browser and Unity.
import { STYLES } from './rules.js';
import { crests } from './crests.js';
import { DECK } from '../viewer/look.js';
import { CALLING } from '../viewer/print.js';

const shapes = {
  fusion: ['circle', 'M0 -124a124 124 0 1 1 0 248a124 124 0 1 1 0 -248', .94],
  sum: ['diamond', 'M0 -127L127 0 0 127 -127 0Z', .75],
  stack: ['hexagon', 'M0 -127L112 -64 112 64 0 127 -112 64 -112 -64Z', .9],
  ritual: ['shield', 'M0 -123L112 -86V-4Q110 76 0 127Q-110 76 -112 -4V-86Z', .85],
};

export function identity(deck) {
  const method = STYLES[deck].call;
  const [shape, path, scale] = shapes[method];
  const [color] = DECK[deck];
  const linear = [1,3,5].map(i => parseInt(color.slice(i, i+2), 16)/255)
    .map(x => x <= .04045 ? x/12.92 : ((x+.055)/1.055)**2.4);
  const light = linear[0]*.2126 + linear[1]*.7152 + linear[2]*.0722;
  const ink = light > .18 ? '#080b14' : '#ffffff';
  return { method, shape, path, scale, color, ink, summon: CALLING[method].word };
}

export function emblem(deck, signs, bare = false) {
  const { path, scale, color, ink } = identity(deck);
  const sign = crests[deck] ?? signs[deck.toLowerCase()];
  if (!sign) throw new Error('Missing emblem for ' + deck);
  const outline = bare ? '' : `<path d="${path}" fill="${color}" stroke="${ink}" stroke-opacity=".45" stroke-width="6" stroke-linejoin="round"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="260" height="260" viewBox="-130 -130 260 260">${outline}<path transform="scale(${bare ? 1 : scale})" fill="${bare ? '#fff' : ink}" fill-rule="evenodd" d="${sign}"/></svg>`;
}

export const story = {
  Dragon: 'The rider asked for a lift and the dragon took it personally.',
  Kitchen: 'The kitchen ran out of plates three patties ago.',
  Clockwork: 'After a century of overtime, the clock tower finally walked off the job.',
  Dino: 'Nobody told the winner what the winner was having for dinner.',
  Sports: 'The team has been playing overtime since last Tuesday.',
  Myth: 'Two columns hold up the sun while the rest of the temple sleeps in.',
  Trooper: 'The first two landings were officially classified as practice.',
  Racer: 'Slipstreaming is perfectly legal until the two cars become one.',
  Garden: 'Someone fed the garden after midnight and now it wants breakfast.',
  Undead: 'The new headmistress takes attendance on both sides of the grave.',
  Pixel: 'Three matching blocks unlocked a boss with no pause button.',
  Fish: 'There was a bigger fish until lunch.',
  Bird: 'Two scouts radioed for backup and accidentally ordered a mountain.',
  Norse: 'The crew woke the longship and now it wants to steer.',
  Egypt: 'The sign said not to break the seal, so naturally they brought a hammer.',
  Starship: 'One scout pinged home and the entire fleet replied all.',
  Tech: 'The last spare part just assembled its own mechanic.',
  Shadow: 'Follow the lantern long enough and the fox starts following you.',
  Magician: 'The spellbook asked for a refill and drank the entire inkwell.',
  Topology: 'The dragon tried to untie itself and discovered a new branch of mathematics.',
  Candy: 'Every guest brought a layer and now the cake needs planning permission.',
  Hero: 'One hero brought five disguises and still forgot a change of socks.',
  Puppet: 'The puppets cut their strings and gave the director a speaking part.',
};
