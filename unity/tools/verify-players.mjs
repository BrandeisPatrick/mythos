// Check the files Unity streams and the actual TextAssets loaded by Resources.Load.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import {gunzipSync} from 'node:zlib';
import {timedClips} from './clip-times.mjs';
import {folio} from '../../game/folio.js';
import {frameKind} from '../../game/frames.js';
import {playerSource,sourceFile} from './player-source.mjs';

const roots={
  Web:'Web/StreamingAssets',
  Mac:'Mac/Mythos.app/Contents/Resources/Data/StreamingAssets',
  Windows:'Windows/Mythos_Data/StreamingAssets',
  iOS:'iOS/Data/Raw',
};
const project='unity/Mythos/Assets/Mythos/';
const generated=project+'Generated/Resources/';
const dataFile=project+'Resources/mythos-data.json';
const exported=JSON.parse(fs.readFileSync(dataFile));
const {walk,monsters,spells,decks,over,tableGains,styles}=exported;
// The demo uses a play plan for every deck. Keep draft story text in the source archive.
for(const deck of walk)assert.ok(styles[deck].win?.trim(),'Missing play plan for '+deck);
function checkDemoCopy(value){
  if(!value || typeof value!=='object')return;
  for(const [key,entry] of Object.entries(value)){
    assert.doesNotMatch(key,/^(?:lore|story|backstory|flavou?r)$/i,'Story field in the playable demo');
    checkDemoCopy(entry);
  }
}
checkDemoCopy(exported);
const cues=Object.keys(tableGains).map(key=>key+'.mp3').sort();
function verifySound(folder) {
  const files=fs.readdirSync(folder).filter(file=>file.endsWith('.mp3')).sort();
  assert.deepEqual(files,cues,folder+' must match the table mix');
  for(const file of cues)
    assert.ok(fs.readFileSync(path.join(folder,file)).equals(fs.readFileSync('assets/sound/fx/'+file)),folder+'/'+file);
}
verifySound(generated+'fx');
const approved=fs.readFileSync('docs/qa/illustrations.tsv','utf8').trimEnd().split('\n').slice(1).map(row=>{
  const [,,key,,kind]=row.split('\t');
  return (kind==='spell'?'spells/':'cards/')+key;
});
// Starting lists omit three summoned companions and the Topology field.
const faces=monsters.map(m=>'cards/'+m.slug);
function spell(key,file){
  assert.equal(path.basename(file,'.webp'),key,'Wrong spell painting for '+key);
  faces.push('spells/'+key);
}
for(const [kind,s] of Object.entries(spells))if(s.art)spell(kind,s.art);
for(const deck of walk)for(const [kind,file] of Object.entries(decks[deck].art))
  spell(kind+'_'+deck.toLowerCase(),file);
assert.deepEqual(faces.sort(),approved.sort(),'Illustrations in the Unity card data');
assert.deepEqual(Object.keys(folio).sort(),faces.map(key=>path.basename(key)).sort(),'Approved paintings');
assert.deepEqual(over,folio,'Exported card rim positions');

// A stale export and a stale player could match. Check the new print's baseline JPEG size too.
const baseline=Buffer.from('ffc0001108','hex');
const closeups=new Map(faces.map(key=>[path.join('detail',key+'.bytes'),key]));
const round=new Set(faces.filter(key=>frameKind(path.basename(key))==='spell'));
function checkPrint(bytes,width,height,label){
  const p=bytes.indexOf(baseline);
  assert.ok(p>=0 && bytes.readUInt16BE(p+5)===height && bytes.readUInt16BE(p+7)===width,
    label+' should be a '+width+'×'+height+' print');
}
function catalog(root){
  const dir=path.join(root,'Mythos');
  return fs.readdirSync(dir,{recursive:true}).filter(name=>name.endsWith('.bytes')).sort().map(name=>{
    const bytes=fs.readFileSync(path.join(dir,name));
    if(closeups.has(name)){
      if(round.has(closeups.get(name)))checkPrint(bytes,640,640,path.join(dir,name));
      else checkPrint(bytes,568,843,path.join(dir,name));
    }
    return [name,createHash('sha256').update(bytes).digest('hex')];
  });
}
const embedded=new Map([['mythos-source',sourceFile],['mythos-data',dataFile]]);
for(const asset of ['LastShore','ShoreLight','Wayfarer','Encounter','Townsfolk','ShoreProps'])
  embedded.set(asset.toLowerCase(),project+'Resources/'+asset+'.bytes');
const source=playerSource();
assert.ok(fs.existsSync(sourceFile)&&fs.readFileSync(sourceFile,'utf8')===source,
  'Shared Unity source changed. Rebuild all release targets using npm run unity:build.');
console.log('Checking shared Unity source',source);
for(const file of fs.readdirSync(generated,{recursive:true}).filter(f=>f.endsWith('.bytes')))
  embedded.set(file.slice(0,-6).split(path.sep).join('/').toLowerCase(),path.join(generated,file));
const files=catalog('unity/Mythos/Assets/StreamingAssets');
const detail=files.filter(([name])=>name.startsWith('detail'+path.sep));
for(const face of faces){
  const rim='over/'+path.basename(face);
  assert.ok(embedded.has(face) && embedded.has(rim),'Missing hand painting or rim for '+face);
}
for(const family of ['cards','spells','lobby']){
  const art=[...embedded.keys()].filter(key=>key.startsWith(family+'/'))
    .map(key=>path.join('detail',key+'.bytes')).sort();
  assert.deepEqual(detail.map(([name])=>name).filter(f=>f.split(path.sep)[1]===family),art,family);
}
for(const deck of walk){
  const id=deck.toLowerCase();
  assert.ok(embedded.has('boxes/'+id),'Missing printed deck box for '+deck);
  for(const key of [path.join('lobby',id),'lit_'+id]){
    const file=path.join('detail',key+'.bytes');
    assert.ok(detail.some(([name])=>name===file),file);
  }
}
assert.equal(detail.filter(([name])=>path.basename(name).startsWith('ace_')).length,0,'obsolete cover');
for(const [type,total] of Object.entries({monsters:154,grounds:24,props:30,graves:23}))
  assert.equal(files.filter(([name])=>name.split(path.sep)[0]===type).length,total,type);
let solidParts=0,solidRigs=0;
for(const card of monsters) {
  const packed=fs.readFileSync('unity/Mythos/Assets/StreamingAssets/Mythos/monsters/'+card.slug+'.bytes');
  const model=gunzipSync(packed,{maxOutputLength:32*1024*1024});
  assert.deepEqual(timedClips(model,card),card.clips,card.slug+' packed animation lengths');
  const shot=card.shot;
  if(!shot?.solid)continue;
  // A renamed joint used to leave the visible jaws at the author's original
  // distance while the spark hit the defender. Check the packed skin itself.
  const rig=JSON.parse(model.toString('utf8',20,20+model.readUInt32LE(12)));
  const tracks=rig.animations.find(a=>a.name==='attack').channels;
  const joints=new Set(rig.skins.flatMap(s=>s.joints));
  assert.equal(card.range,'ranged',card.slug);
  assert.ok(shot.end>shot.from && shot.from>=0,card.slug+' shot range');
  const matched=new Set();
  for(const prefix of shot.solid){
    const parts=[...joints].filter(i=>rig.nodes[i].name?.startsWith(prefix));
    assert.ok(parts.length,card.slug+' missing '+prefix);
    for(const i of parts){
      assert.ok(!matched.has(i),card.slug+' overlapping shot groups');
      const name=rig.nodes[i].name;
      assert.doesNotMatch(name,/^fx_(eye|guard|wall|core|waist|tail)/,card.slug+' stationary part');
      assert.ok(tracks.some(t=>t.target.node===i && t.target.path==='translation'),card.slug+' attack '+name);
      matched.add(i);
    }
  }
  solidRigs++;
  solidParts+=matched.size;
}
assert.deepEqual([solidRigs,solidParts],[12,127],'Check painted projectiles in both seating orders after a rig change');

// Unity 6000.7 writes a gzip archive containing a UnityFS 9 bundle of raw or LZ4 blocks.
const align=(n,unit=4)=>Math.ceil(n/unit)*unit;
function unpack(src,out,codec){
  if(codec===0){assert.equal(src.length,out.length);src.copy(out);return;}
  assert.ok(codec===2 || codec===3,'Unsupported UnityFS block compression');
  let i=0,p=0;
  function length(n){
    if(n===15){
      let more;
      do {more=src.readUInt8(i++);n+=more;} while(more===255);
    }
    return n;
  }
  while(i<src.length){
    const token=src.readUInt8(i++), literals=length(token>>4);
    assert.ok(i+literals<=src.length && p+literals<=out.length,'Truncated LZ4 literals');
    src.copy(out,p,i,i+literals);
    i+=literals;p+=literals;
    if(i===src.length)break;
    const back=src.readUInt16LE(i);i+=2;
    const end=p+4+length(token&15);
    assert.ok(back && back<=p && end<=out.length,'Invalid LZ4 match');
    for(;p<end;p++)out[p]=out[p-back]; // Copies may overlap.
  }
  assert.equal(p,out.length,'Incomplete UnityFS block');
}
function webResources(dir){
  const files=fs.readdirSync(path.join(dir,'Build')).filter(f=>f.endsWith('.data.unityweb'));
  assert.equal(files.length,1,'Web data archive');
  assert.ok(fs.readFileSync(path.join(dir,'index.html')).includes(files[0]),'Web data URL');
  const maxOutputLength=128*1024*1024;
  const raw=gunzipSync(fs.readFileSync(path.join(dir,'Build',files[0])),{maxOutputLength});
  const entry=raw.indexOf('data.unity3d');
  assert.ok(entry>=32 && entry<raw.readUInt32LE(16),'Missing Web data bundle');
  const bundle=raw.subarray(raw.readUInt32LE(entry-12));
  assert.equal(bundle.readUInt32BE(8),9,'UnityFS version');
  const header=bundle.indexOf(0,bundle.indexOf(0,12)+1)+1;
  const start=align(header+20,16), end=start+bundle.readUInt32BE(header+8);
  const size=bundle.readUInt32BE(header+12), flags=bundle.readUInt32BE(header+16);
  assert.ok(size<=maxOutputLength && (flags&0x280)===0x200,'Unexpected UnityFS header');
  const info=Buffer.alloc(size);
  unpack(bundle.subarray(start,end),info,flags&63);
  const table=20+18*info.readUInt32BE(16); // Each block records two sizes, flags and its offset.
  const entries=new Map();
  let total=0,pos=table+4;
  for(let n=info.readUInt32BE(table);n>0;n--){
    const offset=Number(info.readBigUInt64BE(pos)), length=Number(info.readBigUInt64BE(pos+8));
    const stop=info.indexOf(0,pos+20);
    assert.ok(stop>=0 && offset+length<=maxOutputLength,'Invalid UnityFS entry');
    entries.set(info.toString('utf8',pos+20,stop),[offset,offset+length]);
    total=Math.max(total,offset+length);
    pos=stop+1;
  }
  const data=Buffer.alloc(total);
  let cursor=0;
  for(let p=20;p<table;p+=18){
    const length=info.readUInt32BE(p), compressed=info.readUInt32BE(p+4);
    const offset=align(end,16)+Number(info.readBigUInt64BE(p+10));
    unpack(bundle.subarray(offset,offset+compressed),data.subarray(cursor,cursor+length),info.readUInt16BE(p+8)&63);
    cursor+=length;
  }
  assert.equal(cursor,total,'Web bundle size');
  return file=>{
    assert.ok(entries.has(file),'Missing Web '+file);
    return data.subarray(...entries.get(file));
  };
}

// Follow each Resources.Load path through the manager's small lookup table to its TextAsset.
// The face and rim share a basename, so finding image bytes anywhere would miss a swap.
function verifyResources(platform,dir){
  const read=platform==='Web'?webResources(dir):file=>fs.readFileSync(path.join(dir,file));
  const manager=read('globalgamemanagers'), assets=read('resources.assets');
  assert.equal(assets.readUInt32BE(8),26,'Unity serialized file version');
  const base=Number(assets.readBigUInt64BE(32));
  const types=assets.indexOf(0,48)+5; // Version string, platform, then stripped type table.
  assert.equal(assets[types],0,'Expected stripped resource types');
  const table=types+5+23*assets.readUInt32LE(types+1);
  const objects=new Map();
  let p=align(table+4);
  for(let n=assets.readUInt32LE(table);n>0;n--,p+=24){
    if(assets.readUInt32LE(types+5+23*assets.readUInt32LE(p+20))!==49)continue; // TextAsset
    const start=base+Number(assets.readBigUInt64LE(p+8));
    objects.set(assets.readBigUInt64LE(p),assets.subarray(start,start+assets.readUInt32LE(p+16)));
  }
  let resourceFile;
  for(const [key,file] of embedded){
    const label=platform+' '+key;
    const name=Buffer.alloc(4+key.length);
    name.writeUInt32LE(key.length);name.write(key,4);
    const at=manager.indexOf(name);
    assert.ok(at>=0,'Missing '+label);
    const ref=align(at+name.length);
    resourceFile??=manager.readUInt32LE(ref);
    assert.equal(manager.readUInt32LE(ref),resourceFile,'Wrong resource file for '+label);
    const asset=objects.get(manager.readBigUInt64LE(ref+4));
    assert.ok(asset,'Missing TextAsset for '+label);
    const atSize=align(4+asset.readUInt32LE(0)), size=asset.readUInt32LE(atSize);
    const payload=asset.subarray(atSize+4,atSize+4+size);
    assert.ok(size && payload.length===size && payload.equals(fs.readFileSync(file)),'Stale or wrong resource for '+label);
    if(faces.includes(key))checkPrint(payload,288,round.has(key)?288:427,label);
    if(key.startsWith('boxes/'))
      assert.ok(payload.toString('ascii',1,4)==='PNG' && payload.readUInt32BE(16)>=300 && payload.readUInt32BE(20)>=408,
        'Deck box too small or missing for '+label);
    if(key.startsWith('over/'))assert.ok(payload.toString('ascii',1,4)==='PNG' && payload[25]===6,label+' needs an RGBA rim');
  }
}
const args=process.argv.slice(2);
for(const platform of args.length ? args : ['Web','Windows','Mac']){
  assert.ok(Object.hasOwn(roots,platform),'Unknown platform '+platform);
  const root=path.join('unity/builds',roots[platform]);
  const built=catalog(root);
  assert.deepEqual(built,files,platform+' streamed models or paintings do not match the source export');
  verifyResources(platform,path.dirname(root));
  for(const file of ['OFL-alegreya.txt','OFL-asap.txt','OFL-oxanium.txt'])
    assert.ok(fs.readFileSync(path.join(root,'Notices',file)).equals(fs.readFileSync('assets/fonts/'+file)),platform+' '+file);
  if(platform==='Web'){
    const same=(file,src)=>assert.ok(fs.readFileSync('unity/builds/Web/'+file).equals(fs.readFileSync(src)),file);
    for(const file of ['alegreya-sc-800.woff2','asap-500.woff2','asap-700.woff2'])same(file,'assets/fonts/'+file);
    same('sound.js','game/sound.js');
    verifySound('unity/builds/Web/assets/sound/fx');
  }
  console.log(platform,files.length-detail.length,'models,',detail.length,'details and',faces.length,'card faces with rims verified');
}
