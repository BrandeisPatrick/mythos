import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {playerSource} from '../unity/tools/player-source.mjs';

const read=file=>fs.readFileSync(new URL('../'+file,import.meta.url),'utf8');

test('the root, Home Screen and build commands select one Unity player',()=>{
  const root=read('index.html'),manifest=JSON.parse(read('manifest.webmanifest'));
  assert.ok(root.includes("location.replace('./unity/' + location.search + location.hash)"));
  assert.doesNotMatch(root,/importmap|game\/|three\.js/);
  assert.equal(manifest.start_url,'./unity/');
  assert.equal(manifest.orientation,'landscape');
  const {scripts}=JSON.parse(read('package.json'));
  assert.equal(scripts.build,'node unity/tools/build.mjs Web');
  assert.equal(scripts.check,'bash tools/chain.sh');
  assert.doesNotMatch(JSON.stringify(scripts),/classic|site\.mjs/);
  assert.match(read('sw.js'),/registration\.unregister\(/);
  assert.doesNotMatch(read('sw.js'),/addEventListener\(['"]fetch/);
});

test('source identity follows gameplay and ignores generated output',t=>{
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'mythos-source-'));
  t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
  const write=(file,content)=>{
    const dest=path.join(root,file);
    fs.mkdirSync(path.dirname(dest),{recursive:true});
    fs.writeFileSync(dest,content);
  };
  const inputs=['ProjectSettings/ProjectVersion.txt','Packages/manifest.json','Packages/packages-lock.json',
    'Assets/Mythos/Runtime/Play.cs','Assets/Mythos/Rules/Card.cs','Assets/Mythos/Duel.unity',
    'Assets/Mythos/Resources/Summon.shader','Assets/Mythos/Resources/mythos-data.json','Assets/Plugins/WebGL/Sound.jslib'];
  for(const file of inputs)write(file,'example\n');
  const original=playerSource(root);
  write('Assets/Mythos/Generated/Resources/other.json','generated');
  for(const file of inputs){
    write(file,'change\n');
    assert.notEqual(playerSource(root),original,file);
    write(file,'example\r\n');
    assert.equal(playerSource(root),original,file);
  }
});
