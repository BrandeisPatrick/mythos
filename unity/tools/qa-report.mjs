// Write portable measurements without machine names, temporary URLs or screenshots.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';

const [out,actors,props,...profiles]=process.argv.slice(2);
assert.ok(out && actors && props && profiles.length,'Supply output, actor scan, prop scan and browser report directories');
const read=(dir,file)=>JSON.parse(fs.readFileSync(path.join(dir,file+'.json'),'utf8'));
const units=read(actors,'review'),objects=read(props,'review');
const clips=[...units,...objects];
const table=[['deck','model','clip','source_s','sample_count','changed_pixels','edge_pixels','largest_pose_pixels']];
for(const [rows,required] of [[units,['idle','attack','summon','defend']],[objects,['work']]]){
  for(const [slug,takes] of Map.groupBy(rows,r=>r.slug)){
    const names=new Set(takes.map(r=>r.name));
    assert.equal(names.size,takes.length,'Duplicate clip on '+slug);
    for(const name of required)assert.ok(names.has(name),slug+' lacks '+name);
  }
}
for(const r of clips){
  const largest=Math.max(...r.extent);
  assert.ok(r.extent.length===8 && r.time>0 && r.changed>0 && largest>=25,r.slug+' '+r.name);
  table.push([r.deck,r.slug,r.name,r.time.toFixed(3),r.extent.length,r.changed,r.edge,largest]);
}
const timing=[['mode','viewport','buffer','sample','kind','seconds','fps','p50_ms','p95_ms','p99_ms','worst_ms','gaps_over_50_ms','gaps_over_100_ms']];
const actions=['hand to field','F summon','S summon','X summon','R summon','attack and fall','reveal and defend'];
for(const dir of profiles){
  const r=read(dir,'report');
  assert.deepEqual(r.errors,[],dir);
  const seen=r.samples.filter(s=>s.kind==='animation').map(s=>s.name);
  for(const name of actions)assert.ok(seen.includes(name),dir+' lacks '+name);
  for(const s of r.samples){
    timing.push([r.mode,r.width+'x'+r.height,r.startup.width+'x'+r.startup.height,s.name,s.kind,
      (s.durationMs/1000).toFixed(2),s.fps,s.medianMs,s.p95Ms,s.p99Ms,s.worstMs,s.over50ms,s.over100ms]);
  }
}
fs.mkdirSync(out,{recursive:true});
for(const [name,rows] of [['animation-clips',table],['frame-pacing',timing]]){
  fs.writeFileSync(path.join(out,name+'.tsv'),rows.map(row=>row.join('\t')).join('\n')+'\n');
  console.log(name,rows.length-1,'samples');
}
