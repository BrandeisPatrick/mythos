import assert from 'node:assert/strict';

// The last animated bone or particle can outlast the pose in the original
// scene notes. glTFast uses the longest channel, including that follow-through.
export function timedClips(bytes, card) {
  const {slug,clips}=card;
  assert.equal(bytes.readUInt32LE(0),0x46546c67,slug+' glTF');
  assert.equal(bytes.readUInt32LE(16),0x4e4f534a,slug+' JSON');
  const end=20+bytes.readUInt32LE(12);
  const glb=JSON.parse(bytes.toString('utf8',20,end));
  const result={...clips};
  assert.deepEqual(glb.animations.map(a=>a.name).sort(),Object.keys(clips).sort(),slug+' clips');
  for(const {name,samplers} of glb.animations){
    const last=Math.max(...samplers.map(s=>glb.accessors[s.input].max?.[0]));
    assert.ok(Number.isFinite(last) && last>0 && (!clips[name].hit || clips[name].hit<last),
      slug+' '+name+' duration');
    result[name]={...clips[name],seconds:Number(last.toFixed(3))};
  }
  return result;
}
