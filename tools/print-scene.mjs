// The same registered painting supplies both the window and the overhanging parts.
// Full paintings stay in the source tree. Only cropped layers ship with either player.
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import sharp from 'sharp';
import {all} from '../game/cast.js';
import {folio} from '../game/folio.js';
import {grade,frameSVG} from '../game/frames.js';
sharp.concurrency(1);
sharp.cache({memory:32});
const colorFile=id=>'build/Atelier/'+id+'.png';
const edgeFile=id=>'build/Atelier/'+id+'-edge.png';
const cuts=JSON.parse(fs.readFileSync(process.env.MYTHOS_DRAFT_CUTS||'blender/illustrations/paint-cuts.json'));

const paintings='blender/illustrations/paintings/';
const draft=id=>'build/Atelier/Paint/'+id+'.png';
const master=id=>paintings+id+'.webp';
const namePattern=/^[a-z0-9_]+-\d+-[a-zA-Z]+$/;

async function keepPainting(id){
 if(!namePattern.test(id)||!Object.hasOwn(cuts,id))throw Error('Missing registered painting '+id);
 if(fs.existsSync(master(id)))return;
 const raw=await sharp(draft(id)).metadata();
 if(raw.width<900||raw.height<1200)throw Error('Check the resolution of '+id);
 fs.mkdirSync(paintings,{recursive:true});
 const source=await sharp(draft(id)).webp({quality:97,effort:5,smartSubsample:true}).toBuffer();
 fs.writeFileSync(master(id),source,{flag:'wx'});
}

function catalog(){
 return fs.readdirSync(paintings).filter(f=>f.endsWith('.webp')).map(f=>f.slice(0,-5)).sort();
}

const proof=process.env.MYTHOS_PRINT_DIR || 'build/Atelier/prints';
const unit=6,width=unit*100,height=Math.round(145.76*unit);
const offset=unit*15;
const w=width+2*offset,h=height+2*offset;
const trim=Math.round(unit*2.7);
const inner={left:offset+trim,top:offset+trim,width:width-2*trim,height:height-2*trim};
const canvas={width:w,height:h,channels:4,background:'#00000000'};
const raw={width:w,height:h,channels:4};

function bounds(mask,threshold){
 let left=w,top=h,right=-1,bottom=-1;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   if(mask[(x+y*w)*4+3]<threshold)continue;
   left=Math.min(left,x);right=Math.max(right,x);
   top=Math.min(top,y);bottom=Math.max(bottom,y);
 }
 if(left>right)throw Error('No visible overhang');
 return {left,top,width:right-left+1,height:bottom-top+1};
}
function extension(b){
 return (Math.max(offset-b.left,offset-b.top,b.left+b.width-offset-width,b.top+b.height-offset-height)/unit).toFixed(1);
}
// A painted plate may move a tip by a few pixels. Register both passes once and trace only
// the outlines that meet the rail. Everything in the picture window stays on the same plate.
async function illustrated(scene){
 const {window:[x,y,span],edges}=cuts[scene];
 const source=fs.existsSync(master(scene))?master(scene):draft(scene);
 const {width:iw,height:ih}=await sharp(source).metadata();
 const k=width/span;
 const left=offset-Math.round(x*k),top=offset-Math.round(y*k);
 const sw=Math.round(iw*k),sh=Math.round(ih*k);
 if(left>offset||top>offset||left+sw<offset+width||top+sh<offset+height)throw Error('Insufficient bleed on '+scene);
 const scaled=await sharp(source).resize(sw,sh,{fit:'fill'}).png().toBuffer();
 const input=await sharp(scaled).extract({left:Math.max(0,-left),top:Math.max(0,-top),
   width:Math.min(w,left+sw)-Math.max(0,left),height:Math.min(h,top+sh)-Math.max(0,top)}).png().toBuffer();
 const plate=await sharp({create:canvas}).composite([{input,left:Math.max(left,0),top:Math.max(top,0)}]).png().toBuffer();
 const paths=edges.map(d=>'<path d="'+d+'"/>').join('');
 const mask=Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'"><g transform="translate('+left+' '+top+') scale('+sw/iw+' '+sh/ih+')" fill="white">'+paths+'</g></svg>');
 const edge=await sharp(plate).composite([{input:mask,blend:'dest-in'}]).ensureAlpha().raw().toBuffer();
 return {plate,edge};
}

async function layers(scene){
 const {plate,edge}=cuts[scene]?await illustrated(scene):{
   plate:await sharp(colorFile(scene)).resize(w,h,{fit:'fill'}).png().toBuffer(),
   edge:await sharp(edgeFile(scene)).resize(w,h,{fit:'fill'}).ensureAlpha().raw().toBuffer()
 };
 // Preserve the diagonal and curved ends of the frame as well as its straight rails.
 // Clearing a plain rectangle here leaves small dark notches where a tip crosses a corner.
 const inset=offset+unit*6;
 for(let y=inset;y<h-inset;y++){
   const margin=(y<offset+unit*17||y>=h-offset-unit*17)?offset+unit*10:inset;
   edge.fill(0,(y*w+margin)*4,((y+1)*w-margin)*4);
 }
 const crop=bounds(edge,12);
 const reach=extension(bounds(edge,175));
 const pos=[crop.left-offset,crop.top-offset,crop.width,crop.height].map(p=>+(p/unit).toFixed(3));
 const art=await sharp(plate).extract(inner).webp({quality:96,effort:4}).toBuffer();
 const rim=await sharp(edge,{raw}).extract(crop).webp({quality:97,alphaQuality:100,effort:4}).toBuffer();
 return {art,rim,reach,crop,pos};
}

export async function printScene(scene){
 if(!/^[a-z0-9_]+-\d+(-[a-zA-Z]+)?$/.test(scene))throw Error('Invalid shot '+scene);
 const key=scene.split('-')[0];
 const monster=all.find(m=>m.slug===key);
 if(!monster&&!fs.existsSync('assets/spells/'+key+'.webp'))throw Error('Unknown card '+key);
 const kind=monster?'monster':'spell';
 const rank=grade(monster||{kind:key.split('_')[0]});
 const frame=await sharp(Buffer.from(frameSVG(kind,rank))).resize(width,height,{fit:'fill'}).png().toBuffer();
 const {art,rim,reach,crop,pos}=await layers(scene);
 const radius=(monster?5:13)*unit;
 const shape=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${inner.width}" height="${inner.height}"><rect width="100%" height="100%" rx="${radius}" fill="white"/></svg>`);
 const face=await sharp(art).ensureAlpha().composite([{input:shape,blend:'dest-in'}]).png().toBuffer();
 const composite=await sharp({create:canvas}).composite([
  {input:face,left:inner.left,top:inner.top},{input:frame,left:offset,top:offset},
  {input:rim,left:crop.left,top:crop.top}]).png().toBuffer();
 fs.mkdirSync(proof,{recursive:true});
 await sharp(composite).resize(524).png().toFile(path.join(proof,scene+'.png'));
 console.log(scene,'visible edge',reach+'%',pos.join(' '));
 return {key,art,rim,reach:+reach,pos};
}
if(path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const args=process.argv.slice(2);
 const pack=args.includes('--pack');
 const allPrints=args.includes('--all');
 const archive=args.includes('--archive');
 if(process.env.MYTHOS_DRAFT_CUTS&&(archive||pack||allPrints))throw Error('Draft sessions print proofs only.');
 const names=args.filter(a=>!['--pack','--archive','--all'].includes(a));
 if(allPrints&&names.length)throw Error('Choose named prints or the entire catalog.');
 const scenes=allPrints?catalog():names;
 if(!scenes.length)throw Error('Specify a shot or --all.');
 const updated=new Map();
 for(const scene of scenes){
   if(process.env.MYTHOS_GATE)execFileSync(process.env.MYTHOS_GATE);
   if(archive)await keepPainting(scene);
   const result=await printScene(scene);
   if(!pack)continue;
   if(!Object.hasOwn(cuts,scene)||!fs.existsSync(master(scene)))throw Error('Archive the registered painting first. '+scene);
   if(updated.has(result.key))throw Error('Pick one painting of '+result.key);
   if(result.reach<1 || result.reach>15)throw Error('Check the edge of '+scene);
   updated.set(result.key,result);
 }
 if(updated.size){
   if(allPrints)for(const key of Object.keys(folio))if(!updated.has(key))throw Error('Missing source painting for '+key);
   fs.mkdirSync('assets/folio',{recursive:true});
   for(const {key,art,rim,pos} of updated.values()){
     fs.writeFileSync('assets/folio/'+key+'.webp',art);
     fs.writeFileSync('assets/folio/'+key+'-rim.webp',rim);
     folio[key]=pos;
   }
   const rows=Object.keys(folio).sort().map(id=>'  '+id+': '+JSON.stringify(folio[id])+',');
   fs.writeFileSync('game/folio.js','// Card-space edges for the painted Blender scenes. See tools/print-scene.mjs.\nexport const folio = {\n'+rows.join('\n')+'\n};\n');
 }
}
