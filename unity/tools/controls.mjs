// Original single-ink icons on a 32 unit grid. Pack once for mouse and touch.
import sharp from 'sharp';

const icons={
  Brand:'!M16 1l4 6-4 5-4-5zM1 5l9 4 6 7 6-7 9-4-3 9-5 1 3 1-2 4-4 1-4 10-4-10-4-1-2-4 3-1-5-1zM9 12l5 7-1 3 3 4 3-4-1-3 5-7-7 6z',
  Duel:'M6 26l6-6M5 18l9 9M17 14L27 4v6L14 23M26 26l-6-6M27 18l-9 9M12 17l-7-7V4l9 9M19 17l4 4M4 26l2 2M28 26l-2 2',
  Story:'M3 7l8-3 10 3 8-3v21l-8 3-10-3-8 3ZM11 4v8m0 8v5M21 7v5m0 8v8M6 18l5-2 4 2 5-3M23 13l4 4m0-4-4 4',
  Practice:'M22 5a12 12 0 1 0 5 5M18 10a7 7 0 1 0 4 4M15 17l9-9M23 9V6l5-4v4h3l-5 4z',
  Sound:'M4 12h6l7-6v20l-7-6H4ZM21 11a7 7 0 0 1 0 10m4-14a13 13 0 0 1 0 18',
  Muted:'M4 12h6l7-6v20l-7-6H4ZM22 13l7 7m0-7-7 7',
  Cards:'M12 8h13a2 2 0 0 1 2 2v17H12zM8 24l-4-17 14-3m1 9 3 4-3 4-3-4z',
  Decks:'M4 10l12-6 12 6-12 6ZM4 16l12 6 12-6M4 22l12 6 12-6',
  Rivals:'M4 12l3-7 9 3 9-3 3 7-4 10-8 6-8-6zM9 13l5 3-3 1-2-4M23 13l-5 3 3 1 2-4M16 21v5',
  Friends:'M19 26v-2c0-4-3-6-8-6s-8 2-8 6v2M16 10a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM21 6a5 5 0 0 1 0 9m2 4c4 0 6 2 6 6',
  Back:'M14 6L4 16l10 10M5 16h23',
  Left:'M20 6L10 16l10 10',
  Right:'M12 6l10 10-10 10',
  Go:'M5 6l10 10L5 26M17 6l10 10-10 10',
  Menu:'M4 7h24M4 16h18M4 25h24',
  Log:'M11 5h16v20H11a4 4 0 0 1-4-4V9a4 4 0 0 1 4-4ZM11 25h16v3H10a3 3 0 0 1 0-6h17M13 11h8M13 16h5',
  Check:'M5 16l7 7L27 8',
  Close:'M7 7l18 18M25 7L7 25',
  Play:'!M9 4l19 12L9 28Z',
  Again:'M26 11a11 11 0 1 0 0 10M26 4v8h-8',
  Home:'M3 15L16 4l13 11M7 12v15h6v-8h6v8h6V12',
  Attack:'M8 24l6-6m-8-2 10 10M10 20L23 5l6-2-2 7-14 13M4 26l2 2',
  Guard:'M16 3L5 7v8q0 8 11 14 11-6 11-14V7Z M16 9v13',
  Level:'!M16 1l4 10 11 1-8 7 2 11-9-6-9 6 2-11-8-7 11-1Z',
  Magic:'!M16 1l4 11 10 4-10 4-4 11-4-11-10-4 10-4zM5 2l1.5 3L10 6.5 6.5 8 5 11 3.5 8 0 6.5 3.5 5zM26 21l1.5 3 3.5 1.5-3.5 1.5-1.5 3-1.5-3-3-1.5 3-1.5z',
  Summon:'M5 22l11 6 11-6M5 16l11 6 11-6M16 16V3M9 10l7-7 7 7',
  Set:'M4 11h24v17H4zM10 4h12m-14 3h16M12 20l4-4 4 4-4 4z',
  Hand:'M4 12l-2 2 4 13 5-2M7 13V8l5-1m2 18h13l3-17-13-3Z',
  Chain:'M12 21l-1 1a5 5 0 0 1-7-7l6-6a5 5 0 0 1 7 0M20 11l1-1a5 5 0 0 1 7 7l-6 6a5 5 0 0 1-7 0M11 16h10',
  Info:'M28 16a12 12 0 1 1-24 0 12 12 0 1 1 24 0ZM16 15v7M16 9v1',
  End:'M5 6l12 10L5 26zM24 6v20',
  Lock:'M6 14h20v13H6ZM10 14V9a6 6 0 0 1 12 0v5M16 19v3',
  Arrow:'M4 16h23M18 7l9 9-9 9',
  Trophy:'M9 4h14v8a7 7 0 1 1-14 0zM9 7H3q0 10 7 10m13-10h6q0 10-7 10M16 20v7M10 28h12',
  Heart:'!M16 29 5 18C-5 7 8-2 16 8 24-2 37 7 27 18Z',
  Marker:'M16 29Q5 18 5 12a11 10 0 0 1 22 0Q27 18 16 29ZM20 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0Z',
  Gem:'!M16 2 28 16 16 30 4 16zM16 9l-6 7 6 7 6-7z',
  Skip:'M4 23l10-7L4 9ZM16 23l10-7-10-7ZM29 8v16',
  Sun:'M22 16a6 6 0 1 1-12 0 6 6 0 1 1 12 0ZM16 2v3m0 22v3M2 16h3m22 0h3M6 6l2 2m16 16 2 2M6 26l2-2M24 8l2-2',
  Focus:'M4 12V4h8m8 0h8v8m0 8v8h-8m-8 0H4v-8M16 12l4 4-4 4-4-4z',
  MenuCut:'!M0 2Q0 0 2 0H30Q32 0 32 2V24L24 32H2Q0 32 0 30Z',
  ButtonCut:'!M0 4L4 0H30Q32 0 32 2V23L23 32H2Q0 32 0 30Z',
  Corner:'!M0 0H32L0 32Z',
  Ring:'!M16 1a15 15 0 1 1 0 30 15 15 0 1 1 0-30M16 2.25a13.75 13.75 0 1 1 0 27.5 13.75 13.75 0 1 1 0-27.5',
  Hour:'M27 11a12 12 0 1 0 0 10M27 4v8h-8M16 8v8l5 4M5 16h2M16 25v2',
  Edit:'M5 21l16-16a4 4 0 0 1 6 6L11 27l-8 2zM17 9l6 6M5 21l6 6',
  Plus:'M6 16h20M16 6v20',
  Minus:'M6 16h20',
  Undo:'M12 5L3 14l9 9M4 14h13q11 0 11 12',
  Redo:'M20 5l9 9-9 9m8-9H15Q4 14 4 26',
  Search:'M22 13a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM20 20l9 9',
  Save:'M5 4h17l5 5v19H5zM10 4v8h11V4M11 27V17h10v10',
  Tip:'!M1 0h29q2 0 2 2v28q0 2-2 2H0Q0 32 0 30V2Q0 0 1 0Z',
  TrophyStar:'!M16 1l4 9 11 2-8 7 2 10-9-5-9 5 2-10-8-7 11-2Z',
  Sort:'M3 8h17M3 16h12M3 24h7M24 12v15M19 22l5 5 5-5',
  Down:'M6 11l10 10 10-10',
  Eye:'M2 16Q16-5 30 16 16 37 2 16ZM21 16a5 5 0 1 1-10 0 5 5 0 0 1 10 0Z',
  Ready:'!M1 24L16 5l15 19-15-8z',
  Slash:'!M0 0H32L20 32H0Z',
  Chevron:'!M2 4h20l9 12-9 12H2l9-12z',
  Copy:'M11 10h16v18H11zM6 23H4V4h16v2',
  Pause:'!M7 4h6v24H7zm12 0h6v24h-6z',
  Aim:'!M16 1a15 15 0 1 1 0 30 15 15 0 1 1 0-30M16 3.1a12.9 12.9 0 1 1 0 25.8 12.9 12.9 0 1 1 0-25.8M13 3.8l3 4.4 3-4.4zM13 28.2l3-4.4 3 4.4zM3.8 13l4.4 3-4.4 3zM28.2 13l-4.4 3 4.4 3z',
};
export const glyphs=Object.keys(icons);
export const brandPath=icons.Brand.slice(1);
export async function controlSheet(){
  const draw=Object.entries(icons).map(([name,d],i)=>{
    const fill=d.startsWith('!');
    const inset=['ButtonCut','MenuCut','Corner','Slash'].includes(name)?0:1;
    const x=32*(i%8),y=32*Math.floor(i/8);
    return '<g transform="translate('+(x+inset)+' '+(y+inset)+') scale('+(1-inset/16)+')"><path fill-rule="evenodd" stroke-width="2.45" stroke-linecap="round" stroke-linejoin="round" fill="'+(fill?'white':'none')+'" stroke="'+(fill?'none':'white')+'" d="'+d.replace(/^!/,'')+'"/></g>';
  }).join('');
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="768" height="768" viewBox="0 0 256 256">'+draw+'</svg>';
  return sharp(Buffer.from(svg)).png({palette:true,colors:128}).toBuffer();
}
