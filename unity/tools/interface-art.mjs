// Rebuild screen assets independently of model conversion.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import sharp from 'sharp';
import {emblem} from '../../game/identity.js';
import {grades,rails,frameSVG,frameMaskSVG} from '../../game/frames.js';
import {controlSheet} from './controls.mjs';
import {duelPrint} from './duel-print.mjs';
import {shoreIcons} from './shore-icons.mjs';

// This shades the distant landscape behind the names on the deck selector.
function atmosphere(){
 const pixels=Buffer.alloc(256*4);
 for(let i=0;i<256;i++){
   const t=i/255;
   pixels.set([255,255,255,Math.round((1-t*t*(3-2*t))*255)],i*4);
 }
 return sharp(pixels,{raw:{width:256,height:1,channels:4}}).png().toBuffer();
}
const root='unity/Mythos/Assets/';
const resources=root+'Mythos/Generated/Resources/';
const streaming=root+'StreamingAssets/';
function save(f,buf){
 fs.mkdirSync(path.dirname(f),{recursive:true});
 if(!fs.existsSync(f)||!fs.readFileSync(f).equals(buf))fs.writeFileSync(f,buf);
}
const put=(key,buf)=>save(resources+key+'.bytes',buf);

export async function paintFrames(destination=resources+'frames/'){
 const write=async (name,svg)=>save(path.join(destination,name+'.bytes'),await sharp(Buffer.from(svg)).png().toBuffer());
 for(const kind of Object.keys(rails)){
  await write(kind+'-mask',frameMaskSVG(kind));
  for(const rank of grades.keys())await write(kind+rank,frameSVG(kind,rank));
 }
}

export async function paintBoxes(destination=resources+'boxes/'){
 const {walk}=JSON.parse(fs.readFileSync('unity/Mythos/Assets/Mythos/Resources/mythos-data.json'));
 for(const key of walk){
  const id=key.toLowerCase();
  const box=await sharp('assets/lobby/boxes/'+id+'.webp').resize(320,440,{fit:'inside'})
   .png({palette:true,colours:256,effort:4,dither:.68}).toBuffer();
  save(path.join(destination,id+'.bytes'),box);
 }
}

// Leave the landscape visible through the glass. Use a broken bevel so
// the gold on the illustration stays brighter than the control around it.
export async function paintShore(){
 const glass=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160" width="160" height="160">
  <defs>
   <linearGradient id="ink" x1="0" y1="0" x2=".28" y2="1">
    <stop stop-color="#223954" stop-opacity=".54"/><stop offset="1" stop-color="#07101f" stop-opacity=".42"/>
   </linearGradient>
   <linearGradient id="rim" x1="0" y1="0" x2=".8" y2="1">
    <stop stop-color="#fff4c8" stop-opacity=".85"/><stop offset=".52" stop-color="#f5fbff" stop-opacity=".26"/>
    <stop offset="1" stop-color="#a8d3f0" stop-opacity=".6"/>
   </linearGradient>
  </defs>
  <circle cx="80" cy="80" r="72" fill="url(#ink)" stroke="#08162c" stroke-opacity=".29" stroke-width="6"/>
  <circle cx="80" cy="80" r="73" fill="none" stroke="url(#rim)" stroke-width="2.5"/>
  <path d="M18 61A65 65 0 0 1 67 16M107 139A65 65 0 0 0 143 97" fill="none" stroke="#ffe5aa" stroke-opacity=".66" stroke-linecap="round" stroke-width="2"/>
 </svg>`;
 put('ShoreGlass',await sharp(Buffer.from(glass)).png().toBuffer());
 put('ShoreIcons',await shoreIcons());
}

export async function paintUI(){
 await paintShore();
 await paintBoxes();
 put('Controls',await controlSheet());
 put('DuelPrint',await duelPrint());
 put('LineOfDusk',await atmosphere());
 for(const face of ['Oxanium']){
  save(resources+face+'-800.ttf',fs.readFileSync('assets/fonts/'+face+'-800.ttf'));
  const notice='OFL-'+face.toLowerCase()+'.txt';
  save(streaming+'Notices/'+notice,fs.readFileSync('assets/fonts/'+notice));
 }
 put('Pearl',await sharp('assets/lobby/Pearl.webp').resize(2352).jpeg({quality:96,chromaSubsampling:'4:4:4'}).toBuffer());
 put('Horizon',await sharp('assets/lobby/Horizon.webp').resize(1640).jpeg({quality:93}).toBuffer());
 put('Insignia',await sharp('assets/lobby/Insignia.webp').resize(576).png({palette:true,effort:4}).toBuffer());
 const {sign}=JSON.parse(fs.readFileSync('assets/look3/look.json'));
 const {walk,decks}=JSON.parse(fs.readFileSync('unity/Mythos/Assets/Mythos/Resources/mythos-data.json'));
 for(const k of walk){
  const slug=k.toLowerCase();
  put('crest_'+slug,await sharp(Buffer.from(emblem(k,sign))).resize(192).png().toBuffer());
  const picture='assets/lobby/'+decks[k].ace+'.webp';
  put('lobby/'+slug,await sharp(picture).resize(480,480,{fit:'inside',withoutEnlargement:true})
    .png({palette:true,colours:256,effort:3}).toBuffer());
  const target=streaming+'Mythos/detail/lobby/'+slug+'.bytes';
  save(target,await sharp(picture).resize(1160,1160,{fit:'inside',withoutEnlargement:true}).png().toBuffer());
  // The new lobby uses the same champion in the cover, lineup and results.
  for(const stem of [resources+'ace_',resources+'face_',streaming+'Mythos/detail/ace_']){
   for(const ext of ['.bytes','.bytes.meta']) fs.rmSync(stem+slug+ext,{force:true});
  }
 }
 await paintFrames();
}
if(process.argv[1] && path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 sharp.concurrency(1);
 await paintUI();
 console.log('Lobby, controls, 23 matchups and 12 card finishes ready.');
}
