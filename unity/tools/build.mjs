// Build named players one at a time from the same content export.
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {playerSource,sourceFile} from './player-source.mjs';

const targets={Web:'WebGL',Windows:'StandaloneWindows64',Mac:'StandaloneOSX',iOS:'iOS',Android:'Android',Check:'StandaloneOSX'};
const requested=process.argv.slice(2);
if (!requested.length) requested.push('Web');
process.chdir(path.resolve(import.meta.dirname,'../..'));
const version=fs.readFileSync('unity/Mythos/ProjectSettings/ProjectVersion.txt','utf8').match(/m_EditorVersion: (\S+)/)[1];
const editor=process.env.UNITY || ({
  darwin:'/Applications/Unity/Hub/Editor/'+version+'/Unity.app/Contents/MacOS/Unity',
  win32:path.join(process.env.ProgramFiles||'C:\\Program Files','Unity','Hub','Editor',version,'Editor','Unity.exe'),
  linux:path.join(process.env.HOME||'','Unity','Hub','Editor',version,'Editor','Unity')
})[process.platform];
if(requested.some(name=>!Object.hasOwn(targets,name))) throw Error('Choose from '+Object.keys(targets).join(', '));
if(!editor || !fs.existsSync(editor)) throw Error('Set UNITY to your licensed Unity '+version+' editor executable.');
const generated='unity/Mythos/Assets/Mythos/Generated/Resources/';
const resources='unity/Mythos/Assets/Mythos/Resources/';
const {walk}=JSON.parse(fs.readFileSync(resources+'mythos-data.json'));
for(const file of ['Encounter.bytes','DuelInlay.png','LastShore.bytes','ShoreLight.bytes','ShoreProps.bytes','Wayfarer.bytes','Townsfolk.bytes']){
  if(!fs.existsSync(resources+file))throw Error('Missing Story asset '+file);
}
for (const item of ['Controls.bytes','DuelPrint.bytes','ShoreGlass.bytes','ShoreIcons.bytes','Counters.bytes','SurfaceTiles.bytes','frames/monster3.bytes','frames/spell3.bytes','frames/trap3.bytes',
  ...walk.map(deck=>'boxes/'+deck.toLowerCase()+'.bytes'),
  'frames/monster-mask.bytes','frames/spell-mask.bytes','frames/trap-mask.bytes',
  'Pearl.bytes','Horizon.bytes','Insignia.bytes','LineOfDusk.bytes','lobby/dragon.bytes','Oxanium-800.ttf',
  'asap-500.ttf','asap-700.ttf','alegreya-800.ttf','alegreya-sc-800.ttf']) {
  if(!fs.existsSync(generated+item)) throw Error('Missing '+item+'. Run npm run unity:export');
}
if(!fs.existsSync('unity/Mythos/Assets/StreamingAssets/Mythos/detail/cards/dravenna.bytes'))
  throw Error('Generate the art and models first with npm run unity:export');
const run=(program,args)=>execFileSync(program,args,{stdio:'inherit'});
run(process.execPath,['unity/tools/check-cutouts.mjs']);
const source=playerSource();
if(!fs.existsSync(sourceFile)||fs.readFileSync(sourceFile,'utf8')!==source)
  fs.writeFileSync(sourceFile,source);
console.log('Shared Unity source',source);
for(const key of ['BEE_BUILD_THREADS','DOTNET_PROCESSOR_COUNT','UNITY_PROCESSOR_COUNT','EMCC_CORES','BINARYEN_CORES'])
  process.env[key]??='2';
fs.mkdirSync('build',{recursive:true});
for(const name of requested){
  if(process.env.MYTHOS_GATE)run(process.env.MYTHOS_GATE,[]);
  const log=path.resolve('build/build-'+name+'.log');
  const method=name==='iOS'?'Apple':name;
  console.log('Building',name,'·',log);
  run(editor,['-batchmode','-job-worker-count','2','-projectPath',path.resolve('unity/Mythos'),'-logFile',log,
    '-buildTarget',targets[name],'-executeMethod','Mythos.Editor.Build.'+method,'-quit']);
  const output=fs.readFileSync(log,'utf8');
  if(!output.includes('Mythos build complete') || /Shader error|error CS\d+/.test(output))
    throw Error('Check the compiler and shader messages in '+log);
  if(playerSource()!==source)throw Error('Unity source changed while building '+name+'. Rebuild the players together.');
  if(name==='Web')run(process.execPath,['unity/tools/web.mjs']);
  if(name==='Mac' && process.platform==='darwin')run('bash',['unity/tools/check-mac.sh']);
  if(name!=='Android' && name!=='Check')run(process.execPath,['unity/tools/verify-players.mjs',name]);
}
