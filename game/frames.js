// One stationary finish per rarity. The art is always drawn above the edge.
import { STYLES } from './rules.js';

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

// A thin continuous rail carries the card type even where the foil crosses it.
export const rails = {monster:'#b27042',spell:'#128374'};
const texture = [
  '',
  '<path d="M0 .5h8M1 2h5" stroke="white" stroke-width=".39" opacity=".34"/>',
  '<path d="M0 0l4 4 4-4M0 8l4-4 4 4" stroke="white" stroke-width=".67" fill="none" opacity=".42"/><path d="M0 2l4 4 4-4" stroke="#160f2f" stroke-width=".6" fill="none" opacity=".24"/>',
  '<path d="M0 0h8L2 5Z" fill="#fff" opacity=".38"/><path d="M0 8l2-3 6 3Z" fill="#cd682a" opacity=".32"/><path d="M8 0v8L2 5Z" fill="#ffefbb" opacity=".30"/>'
];

export function frameSVG(kind,rank){
  if(!Object.hasOwn(rails,kind) || !grades[rank])throw new RangeError('Unknown frame');
  const {color,light,shade}=grades[rank];
  const shape=kind==='monster'?'M7 2H93L98 7V139L93 144H7L2 139V7Z':
    'M17 2H83Q98 2 98 17V129Q98 144 83 144H17Q2 144 2 129V17Q2 2 17 2Z';
  const stops=rank===3?[shade,color,light,color,shade,light,color,light,shade]:[shade,color,light,color,shade];
  const colors=stops.map((c,i)=>'<stop offset="'+i/(stops.length-1)+'" stop-color="'+c+'"/>').join('');
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 146" width="500" height="730">'+
    '<defs><linearGradient id="t" x1="0" y1="0" x2=".83" y2="1">'+colors+'</linearGradient>'+
    '<pattern id="grain" patternUnits="userSpaceOnUse" width="8" height="'+(rank===1?2.6:8)+'" patternTransform="rotate(-23)">'+texture[rank]+'</pattern></defs>'+
    '<g fill="none" stroke-linejoin="round"><path d="'+shape+'" stroke="#0c1020" stroke-width="6"/>'+
    '<path d="'+shape+'" stroke="'+rails[kind]+'" stroke-width="4.35"/>'+
    '<path d="'+shape+'" stroke="'+(rank?'url(#t)':kind==='monster'?'#ad714f':'#5eb5a6')+'" stroke-width="2.55"/>'+
    (rank?'<path d="'+shape+'" stroke="url(#grain)" stroke-width="2.45"/>':'')+
    (rank===3?'<path d="M18 2H82" stroke="#fff1ae" stroke-width="1.35"/>':'')+'</g></svg>';
}
const cache=new Map();
export function frameURL(kind,rank){
  const key=kind+rank;
  if(!cache.has(key))cache.set(key,'data:image/svg+xml,'+encodeURIComponent(frameSVG(kind,rank)));
  return cache.get(key);
}
