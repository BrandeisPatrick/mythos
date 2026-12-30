import sharp from 'sharp';

// Stencils for the translucent duel controls. Each is drawn and tinted separately
// so a deck can carry its own ink without another texture or shader.
export async function duelPrint(){
  const tiles=[
    // Two short cuts, one long leading edge. Trim the shadow to the edge of the paper.
    'M15 7 223 3 247 13 234 89 18 94 7 74Z',
    'M13 75 21 87 233 82 244 31 248 91 32 98Z M8 85l13 13H2Z',
    // A banner with a leading fin for the life crest, and the wick below it.
    'M4 66 21 9 234 5 251 20 232 81 211 94 42 97Z',
    'M5 22H249L239 78 3 86Z',
    // Two joined cuts for the turn pennant. The right edge extends to the edge of the screen.
    'M26 10 256 4 256 90 7 98 18 63 7 64Z',
    'M22 9 256 1 256 95 3 91 27 26 13 27Z',
    // Small navigation, panel label, attack and waiting arrow.
    'M0 4H251L222 94 0 97Z',
    'M3 10 228 3 251 25 237 90 22 96 5 78Z',
    'M5 90 23 12 156 9 192 1 250 48 190 99 158 90Z',
    'M1 12 252 5 235 89 36 96 5 67Z',
    // Life and action stencils, cut by hand around the type.
    'M4 97 28 3H241L228 89Z M234 92 249 27 252 57 243 94Z',
    'M13 12 32 7 14 79 1 94Z M23 86 31 61 33 71 28 87Z M238 12 251 6 239 59 229 73Z',
    // Quiet breaks in a long reading surface. The writing is drawn on top.
    'M3 0 246 0 256 5 256 95 249 100 7 100 0 93 0 4Z',
    'M0 0H256V100H0Z',
    'M0 94 15 52 2 55 23 12 251 6 236 91Z',
  ].map(path=>'<path d="'+path+'"/>');
  const dots=[];
  for(let i=0;i<24;i++)for(let j=0;j<9;j++){
    const r=Math.max(.23,4.2-i*.19-j*.07);
    dots.push('<circle cx="'+(9+10*i+(j%2)*5)+'" cy="'+(8+10*j)+'" r="'+r+'"/>');
  }
  tiles.push(dots.join(''));
  const body=tiles.map((tile,i)=>'<g fill="#fff" transform="translate('+(i%4*264+4)+' '+(Math.floor(i/4)*108+4)+')">'+tile+'</g>').join('');
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1056" height="432" viewBox="0 0 1056 432">'+body+'</svg>';
  return sharp(Buffer.from(svg)).png({palette:true,colours:128}).toBuffer();
}
