// Each player must contain the same exported character, ground and effect models.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const roots={
  Web:'Web/StreamingAssets',
  Mac:'Mac/Mythos.app/Contents/Resources/Data/StreamingAssets',
  Windows:'Windows/Mythos_Data/StreamingAssets',
  iOS:'iOS/Data/Raw',
};
function catalog(root){
  const dir=path.join(root,'Mythos');
  return fs.readdirSync(dir,{recursive:true}).filter(name=>name.endsWith('.bytes')).sort().map(name=>[
    name,createHash('sha256').update(fs.readFileSync(path.join(dir,name))).digest('hex')
  ]);
}
const files=catalog('unity/Mythos/Assets/StreamingAssets');
const detail=files.filter(([name])=>name.startsWith('detail'+path.sep));
for(const family of ['cards','spells']){
  const art=fs.readdirSync('unity/Mythos/Assets/Mythos/Generated/Resources/'+family)
    .filter(f=>f.endsWith('.bytes')).map(f=>path.join('detail',family,f)).sort();
  assert.deepEqual(detail.map(([name])=>name).filter(f=>f.split(path.sep)[1]===family),art,family);
}
for (const key of ['lit_','ace_'])
  assert.equal(detail.filter(([name])=>path.basename(name).startsWith(key)).length,23,key);
for(const [type,total] of Object.entries({monsters:154,grounds:24,props:30,graves:23}))
  assert.equal(files.filter(([name])=>name.split(path.sep)[0]===type).length,total,type);
const args=process.argv.slice(2);
for(const platform of args.length ? args : ['Web','Windows','Mac']){
  assert.ok(Object.hasOwn(roots,platform),'Unknown platform '+platform);
  const root=path.join('unity/builds',roots[platform]);
  const built=catalog(root);
  assert.deepEqual(built,files,platform+' models do not match the source export');
  for(const file of ['OFL-alegreya.txt','OFL-asap.txt'])
    assert.ok(fs.readFileSync(path.join(root,'Notices',file)).equals(fs.readFileSync('assets/fonts/'+file)),platform+' '+file);
  if(platform==='Web')for(const file of ['alegreya-sc-800.woff2','asap-500.woff2','asap-700.woff2'])
    assert.ok(fs.readFileSync('unity/builds/Web/'+file).equals(fs.readFileSync('assets/fonts/'+file)),file);
  console.log(platform,files.length-detail.length,'models and',detail.length,'paintings verified');
}
