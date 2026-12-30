// Collect only the measurements from completed development-player runs.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

const [out,front,reverse,effects,...islands]=process.argv.slice(2);
assert.ok(effects && islands.length===3,'Supply an output TSV, both seat scans, effects and three island runs');
const read=(root,file)=>fs.readFileSync(path.join(root,file),'utf8');
const rows=[['scene','case','samples','peak_board_drift_px']];
function record(scene,name,samples,peak){
  assert.ok(Number.isInteger(+samples) && +samples>0 && +peak===0,scene+' '+name);
  rows.push([scene,name,+samples,+peak]);
}
for(const [dir,name] of [[front,'first seats'],[reverse,'reversed seats']]){
  const log=read(dir,'scan.log');
  assert.match(log,/^MOTION CHECK 154 pairs, 0 failures, 0 load errors$/m);
  const matches=[...log.matchAll(/^FIXED VIEW (\d+) samples, peak board drift (\S+) px$/gm)];
  assert.equal(matches.length,1,name);
  record('roster',name,...matches[0].slice(1));
}
const plays=JSON.parse(read('unity/Mythos/Assets/Mythos/Rules.Tests/Golden','effects.json'));
for(const {name,check} of plays){
  const events=read(effects,name+'/events.txt');
  assert.ok(events.startsWith('0 begin '+name+'\n') && events.includes(' resolved '+check+'\n'),name);
  const view=events.match(/^(\d+) view samples=(\d+) drift=(\S+)\n\1 done lp=/m);
  assert.ok(view,name);
  record('effect',name,view[2],view[3]);
}
const sizes=new Set(['844x390','1280x720','1024x768']);
let sites;
for(const dir of islands){
  const log=read(dir,'Player.log');
  assert.match(log,/^Encounters complete \d+ pictures$/m);
  const {width,height}=await sharp(path.join(dir,'arrival.jpg')).metadata();
  const size=width+'x'+height;
  assert.ok(sizes.delete(size),'Unexpected or repeated layout '+size);
  const views=[...log.matchAll(/^FIXED VIEW (\w+) (\d+) samples, peak board drift (\S+) px$/gm)];
  const names=views.map(v=>v[1]);
  assert.equal(new Set(names).size,19,size);
  assert.deepEqual(names,[...log.matchAll(/^Encounter verified (\w+) at /gm)].map(v=>v[1]));
  sites??=names;
  assert.deepEqual(names,sites,size);
  for(const v of views)record('island '+size,...v.slice(1));
}
fs.writeFileSync(out,rows.map(row=>row.join('\t')).join('\n')+'\n');
console.log(rows.length-1,'checks,',rows.slice(1).reduce((n,r)=>n+r[2],0),'samples with zero measured board drift');
