// Platform binaries differ. Each one embeds the same identifier for its shared sources.
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

export const sourceFile='unity/Mythos/Assets/Mythos/Generated/Resources/mythos-source.bytes';

export function playerSource(project='unity/Mythos'){
  const files=['ProjectSettings/ProjectVersion.txt','Packages/manifest.json','Packages/packages-lock.json'];
  for(const root of ['Assets/Mythos','Assets/Plugins']){
    for(const name of fs.readdirSync(path.join(project,root),{recursive:true})){
      const file=name.split(path.sep).join('/');
      if(!file.startsWith('Generated/') && /\.(cs|asmdef|unity|shader|cginc|hlsl|jslib|json|bytes|png|png\.meta)$/.test(file))
        files.push(root+'/'+file);
    }
  }
  const hash=createHash('sha256');
  for(const file of files.sort()){
    const bytes=fs.readFileSync(path.join(project,file));
    const source=/\.(bytes|png)$/.test(file)?bytes:bytes.toString('utf8').replaceAll('\r\n','\n');
    hash.update(file).update('\0').update(source).update('\0');
  }
  return hash.digest('hex');
}
