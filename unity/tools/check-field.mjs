// Check the in-game camera, including the brightest part of each spell.
import assert from 'node:assert/strict';
import sharp from 'sharp';

const dir=process.argv[2]||'build/fields';
const width=768,height=432;
sharp.concurrency(1);
async function frame(name){
  const {data,info}=await sharp(dir+'/'+name+'.jpg').removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[width,height,3],name);
  return data;
}

const empty=await frame('empty');
for(const name of ['draw','dusk','equip','hush','mirror','pit','revive']){
  let edge=0,maxLight=0,maxArea=0;
  for(let i=0;i<8;i++){
    const pixels=await frame(name+'-'+i);
    let area=0,light=0;
    // Exclude moving torches on both sides and small changes from JPEG compression.
    for(let y=0;y<height;y++)for(let x=141;x<width-141;x++){
      const k=(y*width+x)*3;
      const delta=Math.abs(pixels[k]-empty[k])+Math.abs(pixels[k+1]-empty[k+1])+Math.abs(pixels[k+2]-empty[k+2]);
      if(delta<113)continue;
      if(y<2 || y>=height-2)edge++;
      if(Math.min(pixels[k],pixels[k+1],pixels[k+2])>241)light++;
      area++;
    }
    maxLight=Math.max(light,maxLight);
    maxArea=Math.max(area,maxArea);
  }
  const percent=100*maxLight/(width*height);
  console.log(name,maxArea,'changed pixels,',edge,'at top or bottom,',percent.toFixed(2)+'% near-white');
  assert.ok(maxArea>1000,name+' missing or too small');
  assert.equal(edge,0,name+' reaches the top or bottom of the central play area');
  assert.ok(percent<1,name+' covers more than 1% of the screen in near-white light');
}
