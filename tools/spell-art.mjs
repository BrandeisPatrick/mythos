// Coordinates are [centre x, centre y, visible radius, optional side margin]
// in pixels of the full approved painting. Keep the margin clear of the subject.
// The inner line is at 43 card units. Print through the 47-unit centre of the rail.
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import sharp from 'sharp';

const archive=new URL('../blender/illustrations/',import.meta.url);
const windows=JSON.parse(fs.readFileSync(new URL('spell-windows.json',archive)));
export const spellScenes=new Map(Object.keys(windows).map(scene=>[scene.split('-')[0],scene]));

// Continue just the outer scenery into the bleed. Move gradually from
// the original scale so the join stays smooth without reflecting the edge.
function stretch(data,size,pad,margin,origin,across,along){
  if(!pad||!margin)return;
  const span=pad+margin;
  for(let x=0;x<span;x++){
    const d=span-x;
    const u=span-d/(1+d*pad/(margin*span));
    const offset=(Math.floor(u)-x)*across,weight=u-Math.floor(u);
    for(let y=0,p=origin+x*across;y<size;y++,p+=along){
      for(let i=p;i<p+3;i++){
        const a=data[i+offset],b=data[i+offset+across];
        data[i]=Math.round(a+(b-a)*weight);
      }
    }
  }
}

export async function spellFace(id){
  const scene=spellScenes.get(id);
  if(!scene)throw Error('Missing round spell registration for '+id);
  const [cx,cy,radius,margin=72]=windows[scene];
  const source=sharp(fileURLToPath(new URL('paintings/'+scene+'.webp',archive)));
  const {width,height}=await source.metadata();
  const r=Math.round(radius*47/43);
  const left=Math.max(0,r-cx),right=Math.max(0,cx+r-width);
  const top=Math.max(0,r-cy),bottom=Math.max(0,cy+r-height);
  const crop={left:cx-r+left,top:cy-r+top,width:2*r-left-right,height:2*r-top-bottom};
  const square=await source.extract(crop).removeAlpha()
    .extend({left,right,top,bottom,extendWith:'copy'}).raw().toBuffer({resolveWithObject:true});
  const size=640;
  const {data,info}=await sharp(square.data,{raw:square.info}).resize(size).raw().toBuffer({resolveWithObject:true});

  if(left||right||top||bottom){
    const scale=size/(2*r),row=size*3;
    stretch(data,size,left*scale,margin*scale,0,3,row);
    stretch(data,size,right*scale,margin*scale,row-3,-3,row);
    const soft=await sharp(data,{raw:info}).blur(14).raw().toBuffer();
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      const d=Math.max(left*scale-x,right*scale-size+1+x,top*scale-y,bottom*scale-size+1+y);
      if(d<=0)continue;
      const mix=Math.min(1,d/(margin?52:18)),light=1-Math.min(.25,d/410);
      const start=y*row+x*3;
      for(let p=start;p<start+3;p++)data[p]=Math.round(light*(data[p]+(soft[p]-data[p])*mix));
    }
  }
  return sharp(data,{raw:info});
}
