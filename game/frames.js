// One stationary finish per rarity. The art is always drawn above the edge.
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
export const rails = {monster:'#e48739',spell:'#26c5af',trap:'#ce539b'};
const shapes = {
  monster:'M17 3H83L97 17V135L89 143H11L3 135V17Z',
  spell:'M3 8H29A47 47 0 0 1 71 8H97V143H3Z',
  trap:'M3 3H31L50 13L69 3H97V95L87 106L97 117V143H74L50 129L26 143H3V117L13 106L3 95Z'
};
// The short inlay follows each lower edge. Most of the rail keeps its type colour.
const inlays = {
  monster:'M6 137L11 142H89L94 137',
  spell:'M5 125V142H95V125',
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
  return start+profile(kind,'white','white')+'</svg>';
}

export function frameSVG(kind,rank){
  if(!Number.isInteger(rank)||!grades[rank])throw new RangeError('Unknown finish');
  const {color,light,shade}=grades[rank];
  const stops=rank===3?[shade,color,light,color,shade,light,color,light,shade]:[shade,color,light,color,shade];
  const colors=stops.map((c,i)=>'<stop offset="'+i/(stops.length-1)+'" stop-color="'+c+'"/>').join('');
  const contour=profile(kind,'none','#101322');
  const rail='<path d="'+shapes[kind]+'"';
  // The interrupted ring leaves the focal point of the painting open.
  const circle=kind!=='spell'?'':'<path d="M33 93A46.8 46.8 0 1 1 67 93" stroke="#081d25" stroke-width="5"/>'+
    '<path d="M33 93A46.8 46.8 0 1 1 67 93" stroke="#37d5bd" stroke-width="3.1"/>'+
    '<path d="M8 50A42 42 0 0 1 92 50" stroke="#bafff4" stroke-width="1.15"/>'+
    '<path d="M42 3H58L50 11Z" fill="#d8fff5"/>';
  const foot='<path d="'+inlays[kind]+'"';
  return start+'<defs><linearGradient id="t" x1="0" y1="0" x2=".83" y2="1">'+colors+'</linearGradient>'+
    '<pattern id="grain" patternUnits="userSpaceOnUse" width="8" height="'+(rank===1?2.6:8)+'" patternTransform="rotate(-23)">'+texture[rank]+'</pattern></defs>'+
    '<g fill="none">'+contour+rail+' stroke="'+rails[kind]+'" stroke-width="4.25"/>'+
    (rank?rail+' stroke="url(#grain)" stroke-width="3.9"/>':'')+
    circle+(rank?foot+' stroke="#101322" stroke-width="4"/>'+foot+' stroke="url(#t)" stroke-width="3.25"/>':'')+
    (rank===3?foot+' stroke="#fff1ae" stroke-width=".75"/>':'')+'</g></svg>';
}
const cache=new Map();
export function frameURL(kind,rank){
  const key=kind+rank;
  if(!cache.has(key))cache.set(key,'data:image/svg+xml,'+encodeURIComponent(frameSVG(kind,rank)));
  return cache.get(key);
}
