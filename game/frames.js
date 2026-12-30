// One stationary finish per rarity. Spell art stays inside the round window.
import { STYLES, SPELLS } from './rules.js';

export const grades = [
  {name:'Common', finish:'Matte', color:'#a67050', light:'#ce9271', shade:'#80513e'},
  {name:'Rare', finish:'Brushed', color:'#56a9df', light:'#bdeaff', shade:'#346788'},
  {name:'Super Rare', finish:'Woven', color:'#9f77da', light:'#e6cdfa', shade:'#643e98'},
  {name:'Ultra Rare', finish:'Foil', color:'#e8a63c', light:'#ffefb0', shade:'#b66c2d'}
];

export function grade(c) {
  if(!c.slug){
    if(c.kind==='sign') return 3;
    if(['make','way','revive','deny'].includes(c.kind)) return 2;
    return ['field','mirror','pit','dusk','hush','smite','draw'].includes(c.kind) ? 1 : 0;
  }
  const deck=STYLES[c.deck];
  if(deck?.ace===c.slug || deck?.great?.includes(c.slug)) return 3;
  if(c.role==='token')return 0;
  if(c.extra || c.level>=6)return 2;
  return c.level>=4 ? 1 : 0;
}

// The exposed top half of the fan carries a different silhouette for each type.
// Frame and mask use the same centreline and outer stroke at every grade.
export const rails = {monster:'#e48739',spell:'#28c9b7',trap:'#ce539b'};
const shapes = {
  monster:'M17 3H83L97 17V135L89 143H11L3 135V17Z',
  spell:'M16 80A47 47 0 1 1 84 80V143H16Z',
  trap:'M3 3H31L50 13L69 3H97V95L87 106L97 117V143H74L50 129L26 143H3V117L13 106L3 95Z'
};
// The short inlay follows each lower edge. Most of the rail keeps its type colour.
const inlays = {
  monster:'M6 137L11 142H89L94 137',
  spell:'M17 125V142H83V125',
  trap:'M8 142H26L50 128L74 142H92'
};
const texture = [
  '',
  '<path d="M0 .5h8M1 2h5" stroke="white" stroke-width=".39" opacity=".34"/>',
  '<path d="M0 0l4 4 4-4M0 8l4-4 4 4" stroke="white" stroke-width=".67" fill="none" opacity=".42"/><path d="M0 2l4 4 4-4" stroke="#160f2f" stroke-width=".6" fill="none" opacity=".24"/>',
  '<path d="M0 0h8L2 5Z" fill="#fff" opacity=".38"/><path d="M0 8l2-3 6 3Z" fill="#cd682a" opacity=".32"/><path d="M8 0v8L2 5Z" fill="#ffefbb" opacity=".30"/>'
];

export function frameKind(id){
  const key=id.split('_')[0];
  return SPELLS[key]?.trap?'trap':SPELLS[key]?'spell':'monster';
}
const start='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 146" width="500" height="730" stroke-linejoin="round">';
function profile(kind,fill,edge) {
  if(!Object.hasOwn(shapes,kind))throw new RangeError('Unknown frame');
  return '<path d="'+shapes[kind]+'" fill="'+fill+'" stroke="'+edge+'" stroke-width="6"/>';
}
export function frameMaskSVG(kind){
  const ring=kind==='spell'?'<circle cx="50" cy="49" r="49.75" fill="white"/>':'';
  return start+profile(kind,'white','white')+ring+'</svg>';
}
export function artMaskSVG(kind){
  return kind==='spell'?start+'<circle cx="50" cy="49" r="46.5" fill="white"/></svg>':frameMaskSVG(kind);
}

// The base meets the underside of the circle beneath its dark outline.
const spellBase='<path d="M16 80A46 46 0 0 0 84 80V143H16Z" fill="#122731"/>';
function spellWindow(rank){
  const ring='<circle cx="50" cy="49" r="47"';
  return '<path d="M20.75 102H78.75M20.75 137.75H78.75" stroke="#1b746f" stroke-width=".75"/>'+
    '<path d="M49.75 107.75L56.75 118.25 49.75 130.75 42.75 118.25Z M49.75 113.75 47 118.25 49.75 124.75 52.5 118.25Z" fill="#57d8c2" fill-rule="evenodd"/>'+
    ring+' stroke="#061320" stroke-width="5.5"/>'+
    ring+' stroke="#39e2cb" stroke-width="3.35"/>'+
    (rank?ring+' stroke="url(#grain)" stroke-width="3"/>':'')+
    '<circle cx="50" cy="49" r="43.2" stroke="#84ead9" stroke-width=".6"/>'+
    '<path d="M44 2H56L50 9Z" fill="#ecfffc"/>';
}

export function frameSVG(kind,rank){
  if(!Number.isInteger(rank)||!grades[rank])throw new RangeError('Unknown finish');
  const {color,light,shade}=grades[rank];
  const stops=rank===3?[shade,color,light,color,shade,light,color,light,shade]:[shade,color,light,color,shade];
  const colors=stops.map((c,i)=>'<stop offset="'+i/(stops.length-1)+'" stop-color="'+c+'"/>').join('');
  const spell=kind==='spell';
  const contour=profile(kind,'none',spell?'#0c1926':'#101322');
  const rail='<path d="'+shapes[kind]+'"';
  const foot='<path d="'+inlays[kind]+'"';
  return start+'<defs><linearGradient id="t" x1="0" y1="0" x2=".83" y2="1">'+colors+'</linearGradient>'+
    '<pattern id="grain" patternUnits="userSpaceOnUse" width="8" height="'+(rank===1?2.6:8)+'" patternTransform="rotate(-23)">'+texture[rank]+'</pattern></defs>'+
    '<g fill="none">'+(spell?spellBase:'')+contour+rail+' stroke="'+rails[kind]+'" stroke-width="'+(spell?3.3:4.25)+'"/>'+
    (rank?rail+' stroke="url(#grain)" stroke-width="'+(spell?3:3.9)+'"/>':'')+
    (spell?spellWindow(rank):'')+
    (rank?foot+' stroke="#101322" stroke-width="4"/>'+foot+' stroke="url(#t)" stroke-width="3.25"/>':'')+
    (rank===3?foot+' stroke="#fff1ae" stroke-width=".75"/>':'')+'</g></svg>';
}
const cache=new Map();
export function frameURL(kind,rank){
  const key=kind+rank;
  if(!cache.has(key))cache.set(key,'data:image/svg+xml,'+encodeURIComponent(frameSVG(kind,rank)));
  return cache.get(key);
}
