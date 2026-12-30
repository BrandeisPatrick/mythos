// Catch an outline triangle that jumps across the table for just one frame.
// Use continuous (-mythosMotion, MYTHOS_FILM=1) captures from both seats.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

sharp.concurrency(1);
sharp.cache(false);
const folders=process.argv.slice(2);
assert.equal(folders.length,2,'Pass the two folders of 60 Hz captures');
const seen=new Map();
const failures=[];
let worst=0;
for(const dir of folders){
  const table=fs.readFileSync(path.join(dir,'duels.tsv'),'utf8').trim().split('\n');
  const keys=table.shift().split('\t');
  for(const row of table){
    const values=row.split('\t');
    const {slug,seat,seat_s}=Object.fromEntries(keys.map((k,i)=>[k,values[i]]));
    const track=seen.get(slug)??new Set();
    assert.ok(!track.has(seat),slug+' repeated seat');
    track.add(seat);
    seen.set(slug,track);
    // While the print fades, count dark pixels which disappear again on
    // the very next frame. Two adjacent checks exclude a moving silhouette.
    const start=Math.round(Number(seat_s)*60);
    let before,now,peak=0,at=0;
    for(let i=start;i<=start+22;i++){
      const file=path.join(dir,slug,String(i).padStart(4,'0')+'.jpg');
      const {data:next,info}=await sharp(file).greyscale().raw().toBuffer({resolveWithObject:true});
      assert.equal(info.width,384,file);
      assert.equal(info.height,216,file);
      if(before){
        let dark=0;
        for(let y=0;y<157;y++)for(let x=95;x<292;x++){
          const k=y*384+x;
          if(now[k]<46 && before[k]-now[k]>35 && next[k]-now[k]>35)dark++;
        }
        if(dark>peak){peak=dark;at=i-1;}
      }
      before=now;
      now=next;
    }
    worst=Math.max(worst,peak);
    if(peak>42)failures.push({dir,slug,seat,frame:at,dark:peak});
  }
}
assert.ok(seen.size>0,'No filmed summons');
for(const [name,seats] of seen)assert.deepEqual(seats,new Set(['0','1']),name);
console.log(seen.size*2,'entrances, peak isolated dark pixels',worst);
assert.deepEqual(failures,[],'Inspect the listed frames for streaks during the transfer');
