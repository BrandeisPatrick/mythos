// Island controls. Each cell has a clear ten-pixel gutter for atlas sampling.
import sharp from 'sharp';

const ivory = '#fff9e8', gold = '#ffc45c', ink = '#101c34';
const shape = (d, fill = ivory, width = 7) =>
  `<path d="${d}" fill="${fill}" stroke-width="${width}"/>`;
const detail = (d, fill = ink) => shape(d, fill, 0);
const split = (d, facet) => detail(d,ivory) + detail(facet,gold) + shape(d,'none');
const disc = (cx, cy, r, fill, width = 0) =>
  `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" stroke-width="${width}"/>`;
const turn = (a, body) => `<g transform="rotate(${a} 64 64)">${body}</g>`;
const flip = body => `<g transform="translate(128 0) scale(-1 1)">${body}</g>`;

function lens(sign) {
  return shape('M66 80L80 66 114 96 111 111 96 114Z', gold)
    + disc(53,53,39,ivory,7) + disc(53,53,24,ink)
    + detail(sign,gold);
}

const barrel = shape('M15 74L28 34 36 25H50L55 34V79Z')
  + disc(36,81,22,gold,7) + disc(36,81,12,ink)
  + detail('M27 82Q27 71 38 72L34 78Z',ivory);

const blade = split('M15 15L42 19 99 72 83 88 22 39Z','M25 24L94 78 83 85Z');
const hilt = shape('M81 91L94 78 113 96 111 109 101 111Z')
  + shape('M65 98L78 77 104 60 106 74 79 101Z',gold);

const ray = shape('M64 13L77 37H51Z',gold,5);
const chevron = split('M32 21H60L100 64 60 107H32L66 64Z','M66 64H100L60 107H32Z');

// Row order matches the player. Gold picks out the part that changes the action.
const icons = {
  Help: shape('M27 41Q32 14 65 14C104 14 114 51 85 69Q72 77 72 83H49C49 68 56 63 70 53C83 42 76 34 65 34Q53 34 49 48Z')
    + shape('M60 86L75 100 60 114 45 100Z',gold,6),
  Zoom: lens('M47 35H59V47H71V59H59V71H47V59H35V47H47Z'),
  Wide: lens('M35 47H71V59H35Z'),
  Map: shape('M15 35L47 20 81 34 113 20V93L81 108 47 94 15 108Z')
    + shape('M47 20L81 34V108L47 94Z',gold)
    + detail('M21 78L45 57 65 64 96 42 99 51 66 74 46 67 21 87Z')
    + disc(96,47,9,ink),
  Follow: shape('M15 49V26L26 15H49V31H31V49Z M79 15H102L113 26V49H97V31H79Z M15 79H31V97H49V113H26L15 102Z M113 79V102L102 113H79V97H97V79Z')
    + shape('M64 29C80 29 92 40 92 55Q92 71 64 98Q36 71 36 55C36 40 48 29 64 29Z',gold)
    + disc(64,55,11,ink),
  Leave: shape('M17 103V24L26 15H75V103Z')
    + detail('M31 29H63V91H31Z')
    + shape('M17 23L49 32V113L17 103Z')
    + shape('M55 53H81L75 33 114 62 75 92 81 71H55Z',gold),

  Abandon: shape('M30 25C64 3 78 45 110 24L101 70C62 86 63 42 27 66Z')
    + shape('M15 110L27 15 41 17 30 112Z',gold)
    + shape('M58 73L70 61 85 76 101 60 113 72 97 88 112 102 100 114 85 100 71 114 59 102 73 88Z','#ff9076',6),
  Sights: shape('M38 38H90V66L64 78 38 66Z',gold)
    + barrel + flip(barrel),
  Regions: shape('M45 100L84 38 114 100Z',gold)
    + shape('M14 100L53 25 95 100Z')
    + detail('M29 89L44 61 54 71 63 59 81 89Z')
    + detail('M53 72L63 59 81 89H65Z',gold),
  Duel: blade + flip(blade) + hilt + flip(hilt),
  Explore: split('M68 14L76 32 96 40 76 48 68 67 60 48 41 40 60 32Z',
    'M68 14L76 32 96 40 68 41 68 67 60 48 41 40 68 41Z')
    + shape('M29 79Q45 57 61 68L76 72Q85 75 77 84L96 68Q112 55 114 70L86 99Q78 106 63 104L38 101Z')
    + detail('M49 78L78 80 91 72 80 89 61 86Z')
    + split('M14 76L32 68 48 103 28 114Z','M23 72L32 68 48 103 38 109Z'),
  Ticket: turn(-16,split('M21 34H107V51C91 53 91 75 107 77V94H21V77C37 75 37 53 21 51Z',
    'M79 34H107V51C91 53 91 75 107 77V94H79Z')
    + detail('M75 34H83V48H75Z M75 57H83V71H75Z M75 80H83V94H75Z M52 43L58 57 70 64 58 71 52 85 46 71 34 64 46 57Z')),

  Baker: shape('M14 74C14 45 35 28 64 28S114 45 114 74L108 91Q64 107 20 91Z',gold)
    + shape('M14 74C14 45 35 28 64 28S114 45 114 74Q64 93 14 74Z')
    + detail('M31 66Q34 43 56 38L41 62Z M53 69Q56 47 78 38L63 65Z M76 70Q78 53 94 48L85 67Z'),
  Rescue: disc(64,64,46,ivory)
    + turn(27,`<circle cx="64" cy="64" r="37" fill="none" stroke="${gold}" stroke-width="18" stroke-dasharray="23.25 34.87"/>`)
    + disc(64,64,46,'none',7)
    + disc(64,64,29,ink)
    + detail('M44 65L84 44 63 84 61 67Z',ivory),
  Day: Array.from({length:8},(_,n)=>turn(45*n,ray)).join('') + disc(64,64,26,ivory,7),
  Night: shape('M60 16C41 55 81 82 107 60C102 98 49 111 25 82C4 54 24 20 60 16Z')
    + shape('M50 109Q50 95 66 94C72 71 102 76 102 93Q114 94 114 109Z',gold),
  Alive: disc(85,44,18,gold,7)
    + shape('M56 94V85C56 58 113 58 113 85V94Z',gold)
    + disc(46,42,21,ivory,7)
    + shape('M15 103V90C15 58 79 58 79 90V103Z'),
  Wins: shape('M14 29H114C114 65 99 74 64 74C29 74 14 65 14 29Z M29 43Q30 60 64 60T99 43Z',gold)
    + split('M34 19H94L91 49Q89 71 73 78V89L92 96V108H36V96L55 89V78Q39 71 37 49Z','M36 96H92V108H36Z')
    + detail('M64 30L77 46 64 63 51 46Z'),

  Tide: shape('M14 87C31 82 34 46 57 33C79 20 105 32 111 57C89 44 74 55 80 68Q86 82 114 78C95 105 75 89 60 89Q36 105 14 87Z')
    + detail('M27 87C48 80 54 40 85 40C62 46 63 77 77 87L59 80Q44 90 27 87Z',gold),
  Time: shape('M31 22H97Q98 49 77 64Q98 79 97 106H31Q30 79 51 64Q30 49 31 22Z')
    + detail('M44 35H84Q81 51 64 60Q47 51 44 35Z M44 95Q46 82 64 71Q82 82 84 95Z')
    + detail('M47 95L64 80 81 95Z',gold)
    + shape('M23 16H105L99 31H29Z M29 97H99L105 112H23Z',gold,6),
  Compass: shape('M46 87L64 114 82 87 64 76Z',ivory,6)
    + split('M64 14L105 100 64 82 23 100Z','M64 14L105 100 64 82Z'),
  Close: shape('M19 31L31 19 64 48 97 19 109 31 80 64 109 97 97 109 64 80 31 109 19 97 48 64Z')
    + detail('M64 53L75 64 64 75 53 64Z',gold),
  Previous: flip(chevron),
  Next: chevron,
};

export function shoreSVG() {
  const tiles = Object.entries(icons).map(([name,body],i) =>
    `<g id="${name}" transform="translate(${128*(i%6)} ${128*Math.floor(i/6)})">${body}</g>`);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="768" height="512" viewBox="0 0 768 512" fill-rule="evenodd" stroke="${ink}" stroke-linejoin="round">\n${tiles.join('\n')}\n</svg>\n`;
}

export async function shoreIcons() {
  const sheet=await sharp(Buffer.from(shoreSVG())).png().toBuffer();
  // Catch a stroke entering its neighbour's margin before invoking Unity.
  const alpha=await sharp(sheet).extractChannel('alpha').raw().toBuffer();
  for(let y=0;y<512;y++)for(let x=0;x<768;x++){
    if(x%128>=10 && x%128<118 && y%128>=10 && y%128<118)continue;
    if(alpha[y*768+x]){
      const name=Object.keys(icons)[6*Math.floor(y/128)+Math.floor(x/128)];
      throw Error(name+' enters the icon margin at '+x+', '+y);
    }
  }
  return sheet;
}
