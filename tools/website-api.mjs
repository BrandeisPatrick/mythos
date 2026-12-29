// Compare the published bytes with the local release. Use --all to include every picture and model.
import fs from 'node:fs';
import path from 'node:path';
import { setTimeout as wait } from 'node:timers/promises';
const root='https://brandeispatrick.github.io/mythos/';
const revision=fs.readFileSync('build/site/revision.txt','utf8').trim();
const full=process.argv.includes('--all');
const entries=[];
for (const [directory, prefix] of [['build/site',''],['unity/builds/Web','unity/']]) {
  if(!fs.existsSync(directory)) throw new Error('Missing build '+directory);
  for (const file of fs.readdirSync(directory,{recursive:true}).sort()) {
    const source=path.join(directory,file);
    if(!fs.statSync(source).isFile()) continue;
    if(prefix && !/^(Build\/|StreamingAssets\/|index\.html$|manifest\.webmanifest$|[^/]+\.(?:webp|png|woff2)$)/.test(file))continue;
    if(!full && !/^(revision\.txt|kept\.json|manifest\.webmanifest|index\.html|sw\.js|game\/(?:table|world|rules|identity)\.js|assets\/monsters\/index\.json|Build\/.*loader\.js|.*\/(?:dravenna|bun)(?:_web\.glb|\.bytes))$/.test(file))continue;
    entries.push([prefix+file,source]);
  }
}
let index=0;
async function verify(){
  while(index<entries.length){
    const [file,source]=entries[index++];
    const url = new URL(file.split('/').map(encodeURIComponent).join('/'),root);
    url.searchParams.set('v',revision);
    const expected=fs.readFileSync(source);
    for(let n=0;n<3;n++) {
      try {
        const res=await fetch(url,{signal:AbortSignal.timeout(60000)});
        if(!res.ok)throw new Error(file+' · HTTP '+res.status);
        if(!expected.equals(Buffer.from(await res.arrayBuffer()))) throw new Error('Changed content '+file);
        break;
      } catch(e) { if(n===2)throw e; await wait(1500*(n+1)); }
    }
  }
}
await Promise.all([verify(),verify(),verify()]);
console.log('LIVE = '+revision+' ('+entries.length+' files compared)');
