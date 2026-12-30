// The gallery, printed proofs and finish sheet use the same registration as Art.BindFrame.
import sharp from 'sharp';
import {artMaskSVG} from '../game/frames.js';

const masks=new Map();
export async function cardWindow(face,kind,w,h,pad=0){
  const trim=Math.round(.027*w);
  let left=trim,top=trim,width=w-2*trim,height=h-2*trim;
  if(kind==='spell'){
    const {data,info}=await face.raw().toBuffer({resolveWithObject:true});
    if(info.width===info.height){
      // Registered prints cover the 94-unit ring centred at (50,49).
      width=Math.round(w*.94);
      height=Math.round(h*94/146);
      left=Math.round((w-width)/2);
      top=Math.round((h*98/146-height)/2);
      face=sharp(data,{raw:info}).resize(width,height,{fit:'fill'});
    }else{
      // Keep the earlier gallery edition and unregistered draft proofs as shown.
      const scaled=Math.round(h*542/584),skip=Math.round(h*71/584);
      width=Math.round(w*370/400);
      height=Math.round(h*382/584);
      left=Math.round((w-width)/2);
      top=0;
      face=sharp(data,{raw:info}).resize(width,scaled,{fit:'fill'}).extract({left:0,top:skip,width,height});
    }
  }
  const key=[kind,w,h,left,top,width,height].join('/');
  if(!masks.has(key)){
    const mask=sharp(Buffer.from(artMaskSVG(kind))).resize(w,h,{fit:'fill'}).extract({left,top,width,height});
    masks.set(key,await mask.png().toBuffer());
  }
  const {data,info}=await face.ensureAlpha().composite([{input:masks.get(key),blend:'dest-in'}])
    .raw().toBuffer({resolveWithObject:true});
  return {input:data,raw:info,left:left+pad,top:top+pad};
}
