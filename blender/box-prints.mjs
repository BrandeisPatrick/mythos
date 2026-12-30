// The three printing plates for the cardboard model in deckbox.py.
// Run from the project root with node blender/box-prints.mjs [Dragon Kitchen ...]
import fs from 'node:fs';
import sharp from 'sharp';
import {chromium} from 'playwright';
import {identity,emblem} from '../game/identity.js';
import {brandPath} from '../unity/tools/controls.mjs';

sharp.concurrency(1);
sharp.cache(false);
const root='build/DeckBoxes';
fs.mkdirSync(root,{recursive:true});
const {sign}=JSON.parse(fs.readFileSync('assets/look3/look.json'));
const {decks,walk}=JSON.parse(fs.readFileSync('unity/Mythos/Assets/Mythos/Resources/mythos-data.json'));
const foils='#ffd68b', stock='#fffaf0', ink='#0f172c';
const svg=(w,h,body)=>Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${body}</svg>`);
const at=(input,left=0,top=0)=>({input,left,top});
function mark(x,y,side,fill){
  return `<path fill-rule="evenodd" fill="${fill}" transform="translate(${x} ${y}) scale(${side/32})" d="${brandPath}"/>`;
}
// Use the packaged face even when the workstation has no game fonts installed.
const renderer=await chromium.launch({args:['--disable-gpu']});
const sheet=await renderer.newPage();
await sheet.evaluate(async data=>{
  const face=new FontFace('MythosDeck','url(data:font/ttf;base64,'+data+')');
  document.fonts.add(await face.load());
},fs.readFileSync('assets/fonts/Oxanium-800.ttf').toString('base64'));
async function text(name,color,cx,cy,width,height,angle=0){
  const png=await sheet.evaluate(({title,ink})=>{
    const canvas=document.createElement('canvas');
    const ctx=canvas.getContext('2d');
    ctx.font='240px MythosDeck';
    const box=ctx.measureText(title);
    canvas.width=Math.ceil(box.actualBoundingBoxLeft+box.actualBoundingBoxRight);
    canvas.height=Math.ceil(box.actualBoundingBoxAscent+box.actualBoundingBoxDescent);
    ctx.font='240px MythosDeck';
    ctx.fillStyle=ink;
    ctx.fillText(title,box.actualBoundingBoxLeft,box.actualBoundingBoxAscent);
    return canvas.toDataURL().split(',')[1];
  },{title:name.toUpperCase(),ink:color});
  const mask=Buffer.from(png,'base64');
  const {data,info}=await sharp(mask).resize(width,height,{fit:'fill'}).rotate(angle).png().toBuffer({resolveWithObject:true});
  return at(data,Math.floor(cx-info.width/2),Math.floor(cy-info.height/2));
}
const userKeys=process.argv.slice(2);
try{
for(const key of userKeys.length?userKeys:walk){
  if(!walk.includes(key))throw Error('Unknown deck '+key);
  const deck=decks[key],{color,ink:letter,path:outline}=identity(key),title=deck.title;
  const index=String(walk.indexOf(key)+1).padStart(2,'0');
  const dir=root+'/'+key.toLowerCase();
  fs.mkdirSync(dir,{recursive:true});
  const crest=async size=>sharp(Buffer.from(emblem(key,sign))).resize(size).png().toBuffer();
  // The fold cuts through the very top of the picture. Keep the champion below it.
  const face=svg(640,900,`
    <defs>
     <radialGradient id="sky" cx=".47" cy=".45" r=".65">
       <stop stop-color="${stock}"/><stop offset=".26" stop-color="${foils}"/>
       <stop offset=".58" stop-color="${color}"/><stop offset="1" stop-color="${ink}"/>
     </radialGradient>
     <pattern id="weave" width="16" height="16" patternUnits="userSpaceOnUse">
       <path stroke="white" stroke-width="1.3" d="M0 0L16 16M0 16L16 0"/>
     </pattern>
    </defs>
    <path fill="url(#sky)" d="M0 0H640V900H0Z"/>
    <path fill="url(#weave)" opacity=".16" d="M0 0H640V900H0Z"/>
    <path fill="${color}" d="M0 530L640 94V0H0Z"/>
    <path fill="${ink}" opacity=".40" d="M0 488L640 82V0H0Z"/>
    <path fill="${stock}" opacity=".12" d="M0 491L615 99L300 397L639 205L314 469L0 565L213 440Z"/>
    <path fill="none" stroke="${foils}" stroke-width="6" d="M30 398V31H611V151M608 408V760H35V655"/>
    <g transform="translate(320 411) rotate(-17)">
      <path d="${outline}" transform="scale(2.32)" fill="none" stroke="${foils}" stroke-width="7"/>
      <path d="${outline}" transform="scale(2.19)" fill="none" stroke="${stock}" stroke-width="1.6"/>
    </g>
    <path fill="${ink}" d="M0 0H640V106L464 85 0 141Z"/>
    <path fill="${foils}" d="M0 127L451 79 0 136Z"/>
    ${mark(55,23,78,foils)}
  `);
  const finish=svg(640,900,`
    <path fill="${color}" d="M0 715L640 592V900H0Z"/>
    <path fill="${foils}" d="M0 725L640 627V900H0Z"/>
    <path fill="${ink}" d="M0 735L640 640V900H0Z"/>
    <path fill="${color}" d="M0 873L592 849 640 800V900H0Z"/>
    <path fill="${foils}" d="M0 882L573 861 0 899Z"/>
    <path stroke="${foils}" fill="none" stroke-width="5" d="M19 693V810M620 518V626"/>
  `);
  const champion='assets/lobby/'+deck.ace+'.webp';
  // Keep long noses, the muzzle of the gun and the book's wingtips inside the fold.
  const wide=['Dino','Starship','Magician','Trooper','Tech'].includes(key);
  const illustration=await sharp(champion).resize(wide?610:640,632,
    {fit:wide?'contain':'cover',position:'centre',background:'#00000000'}).png().toBuffer();
  const model=at(illustration,wide?15:0,['Hero','Undead'].includes(key)?160:97);
  const name=await text(title,stock,313,793,Math.min(535,title.length*94),91);
  const label=await text('MYTHOS',stock,286,55,264,47);
  const seal=at(await crest(125),488,11);
  const plates=[at(face),model,at(finish),name,label,seal];
  await sharp({create:{width:640,height:900,channels:3,background:ink}}).composite(plates).png().toFile(dir+'/front.png');
  const spine=svg(288,900,`
    <path fill="${color}" d="M0 0H288V900H0Z"/>
    <path fill="${ink}" d="M0 0H288V124L0 106Z M0 644L288 593V790L0 811Z"/>
    <path fill="${foils}" d="M0 630L288 580V591L0 644Z M0 825L288 805V815L0 838Z"/>
    <path fill="${ink}" opacity=".23" d="M0 124L288 351V180Z M0 554V391L288 581Z"/>
    <path fill="none" stroke="${letter}" opacity=".65" stroke-width="4" d="M23 135V574 M265 144V537"/>
    ${mark(101,15,86,foils)}
  `);
  await sharp(spine).composite([await text(title,letter,143,368,Math.min(title.length*61,363),85,90),
    at(await crest(158),70,624),await text('M '+index,letter,142,859,132,36)]).png().toFile(dir+'/side.png');
  const lid=svg(640,288,`
    <path fill="${color}" d="M0 0H640V288H0Z"/>
    <path fill="${ink}" d="M0 0H621L533 288H0Z"/>
    <path fill="${foils}" d="M544 0H573L469 288H453Z"/>
    ${mark(83,34,212,foils)}
  `);
  await sharp(lid).composite([await text('M '+index,stock,394,140,168,60)]).png().toFile(dir+'/lid.png');
  console.log(key,deck.ace,deck.summon);
}
}finally{await renderer.close()}
