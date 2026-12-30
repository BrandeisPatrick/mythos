// Package the browser paintings directly. A change of art never needs a model conversion.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import sharp from 'sharp';
import {folio} from '../../game/folio.js';
import {frameKind} from '../../game/frames.js';
import {spellFace} from '../../tools/spell-art.mjs';
import {all} from '../../game/cast.js';
import {WALK} from '../../game/decks.js';
import {cutouts,closer,innerWindow} from '../../game/cutouts.js';
import {OVER} from '../../viewer/over.js';

const base='unity/Mythos/Assets/';
const home=base+'Mythos/Generated/Resources/';
const large=base+'StreamingAssets/Mythos/detail/';
function write(name,bytes,dir=home){
  const file=dir+name+'.bytes';
  fs.mkdirSync(path.dirname(file),{recursive:true});
  if(!fs.existsSync(file)||!bytes.equals(fs.readFileSync(file)))fs.writeFileSync(file,bytes);
}

// Bake the same game-space clip as the browser. Only the small part crossing the rim needs alpha.
async function windowSprites(file,key,cut) {
  const [x,y,w,h]=cut.art;
  const scale=5, size={width:146*scale,height:216*scale};
  const sheet=await sharp(file).resize({...size,fit:'cover'}).png().toBuffer();
  const mask=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${size.width}" height="${size.height}" viewBox="0 0 146 216"><polygon fill="white" points="${cut.outline}"/></svg>`);
  const [left,top,width,height]=cut.box.map(n=>n*scale);
  const clip=await sharp(sheet).ensureAlpha().composite([{input:mask,blend:'dest-in'}]).png().toBuffer();
  write('over/'+key,await sharp(clip).extract({left,top,width,height}).png().toBuffer());
  return sharp(sheet).extract({left:Math.round((2.7-x)/w*size.width),top:Math.round((2.7-y)/h*size.height),
    width:Math.round(94.6/w*size.width),height:Math.round(140.36/h*size.height)}).png().toBuffer();
}

async function face(key,folder,src){
  const fresh=Object.hasOwn(folio,key);
  const file=fresh?'assets/folio/'+key+'.webp':src;
  let input=file;
  if(fresh||OVER[key]){
    const edge=fresh?'assets/folio/'+key+'-rim.webp':src.replace(/(_pic)?\.webp$/,'_over.webp');
    const size=fresh?{width:392,height:490,fit:'inside'}:{width:352};
    write('over/'+key,await sharp(edge).resize({...size,withoutEnlargement:true}).png().toBuffer());
  }
  if(fresh&&frameKind(key)==='spell')return roundSpell(key);
  if(!fresh && cutouts[key] && !OVER[key])input=await windowSprites(file,key,cutouts[key]);
  else if(!fresh && closer.has(key)){
    const zoom=innerWindow[2]/94.6;
    const {width:w,height:h}=await sharp(file).metadata();
    input=await sharp(file).extract({left:Math.round(w*(1-1/zoom)/2),top:Math.round(h*(1-1/zoom)/2),
      width:Math.round(w/zoom),height:Math.round(h/zoom)}).png().toBuffer();
  }
  await painting(sharp(input),folder+'/'+key,288,640);
}

async function roundSpell(key){
  await painting(await spellFace(key),'spells/'+key,288,640);
}

export async function printPair(input,small=288,big=640){
  const picture=width=>input.clone().resize({width,withoutEnlargement:true}).flatten({background:'#191929'});
  const hand=await picture(small).jpeg({quality:91}).toBuffer();
  const detail=await picture(big).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toBuffer();
  return {hand,detail};
}

async function painting(input,name,small,big){
  const {hand,detail}=await printPair(input,small,big);
  write(name,hand);
  write(name,detail,large);
}

export async function printArt({roundOnly=false}={}){
  let count=0;
  function check(){
    if(count++%7===0 && process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE);
  }
  if(roundOnly){
    for(const key of Object.keys(folio).filter(id=>frameKind(id)==='spell')){
      check();
      await roundSpell(key);
    }
    console.log('Unity printed',count,'round spells at hand and detail size.');
    return;
  }
  for(const {slug} of all){
    check();
    await face(slug,'cards','assets/monsters/'+slug+'/'+slug+'_pic.webp');
  }
  for(const file of fs.readdirSync('assets/spells').sort()){
    if(!file.endsWith('.webp')||file.endsWith('_over.webp'))continue;
    check();
    await face(path.basename(file,'.webp'),'spells','assets/spells/'+file);
  }
  for(const deck of WALK){
    const key='lit_'+deck.toLowerCase();
    await painting(sharp('assets/look3/'+key+'.webp'),key,914,1600);
  }
  write('back',await sharp('assets/cards/back.webp').resize({width:256,withoutEnlargement:true})
    .flatten({background:'#191929'}).jpeg({quality:88}).toBuffer());
  console.log('Unity printed',count,'card faces including',Object.keys(folio).length,'new scenes and',WALK.length,'settings.');
}

if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  sharp.concurrency(1);
  sharp.cache(false);
  const args=process.argv.slice(2);
  if(args.length&&args.join(' ')!=='--round-spells')throw Error('Usage: node unity/tools/print-art.mjs [--round-spells]');
  await printArt({roundOnly:args.length>0});
}
