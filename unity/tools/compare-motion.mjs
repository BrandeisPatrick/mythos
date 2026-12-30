// Pair the two development-camera passes by slug. Preserve the recorded times, including worker-frame rounding.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import path from 'node:path';
const [one='build/cast-front',two='build/cast-reverse',out='build/animation-timing.tsv']=process.argv.slice(2);
const roster=JSON.parse(fs.readFileSync('unity/Mythos/Assets/Mythos/Resources/mythos-data.json')).monsters;
const records=dir=>new Map(JSON.parse(fs.readFileSync(path.join(dir,'review.json'))).measurements.map(row=>[row.slug,row]));
const a=records(one),b=records(two);
assert.equal(a.size,roster.length);
assert.equal(b.size,roster.length);
const lines=['deck\tattacker\tdefender\tnear_arrival_s\tfar_arrival_s\tnear_hit_s\tfar_hit_s\tnear_end_s\tfar_end_s\tdefender_falls_when_attacker_is'];
const timings={arrival_s:[],contact_s:[],attack_s:[],recovery_s:[]};
for(const m of roster){
  const rows=[a.get(m.slug),b.get(m.slug)].sort((x,y)=>Number(x.seat)-Number(y.seat));
  assert.deepEqual(rows.map(r=>r.seat),['0','1'],m.slug+' seat coverage');
  assert.equal(rows[0].defender,rows[1].defender,m.slug+' opponent changed');
  assert.notEqual(rows[0].fall,rows[1].fall,m.slug+' needs both a block and a defeat');
  for(const r of rows){
    assert.equal(r.deck,m.deck);
    assert.equal(r.ok,'True');
    assert.ok(+r.arrival_s>1.65&&+r.contact_s>.75&&r.attack_s-r.contact_s>.64);
    for(const k of ['arrival_s','contact_s','attack_s'])timings[k].push(+r[k]);
    timings.recovery_s.push(r.attack_s-r.contact_s);
  }
  const [near,far]=rows;
  lines.push([m.deck,m.slug,near.defender,near.arrival_s,far.arrival_s,near.contact_s,far.contact_s,near.attack_s,far.attack_s,near.fall==='True'?'near':'far'].join('\t'));
}
for(const [key,values] of Object.entries(timings)){
  values.sort((a,b)=>a-b);
  const n=values.length;
  console.log(key,'min / median / max',values[0].toFixed(3),((values[n/2-1]+values[n/2])/2).toFixed(3),values.at(-1).toFixed(3));
}
fs.writeFileSync(out,lines.join('\n')+'\n');
console.log(roster.length,'attackers,',roster.length,'defenders, both seats,',roster.length*32,'sampled frames');
