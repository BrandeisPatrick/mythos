// Share the tabletop geometry, vertex colours and spacing with the browser player.
import { pieces } from '../../game/tokens.js';
import { Color } from 'three';

export function counters(){
  const chunks=[];
  for(const [name,k] of Object.entries(pieces)){
    const source=k.shape();
    const g=source.index?source.toNonIndexed():source;
    const {position,color}=g.attributes;
    const bytes=Buffer.alloc(1+name.length+20+position.count*16);
    let off=0;
    bytes[off++]=name.length;
    off+=bytes.write(name,off,'ascii');
    off=bytes.writeUInt32LE(position.count,off);
    for (const n of [k.row,k.step,k.edge,k.ring?(k.high||.045):0]) off=bytes.writeFloatLE(n||0,off);
    const rgb=new Color();
    for(let i=0;i<position.count;i++){
      const v=[position.getX(i),position.getY(i),-position.getZ(i)];
      for(const f of v) off=bytes.writeFloatLE(f,off);
      rgb.fromBufferAttribute(color,i).convertLinearToSRGB();
      for(const c of [rgb.r,rgb.g,rgb.b,1]) bytes[off++]=Math.round(c*255);
    }
    g.dispose();
    if (g!==source) source.dispose();
    chunks.push(bytes);
  }
  return Buffer.concat(chunks);
}
