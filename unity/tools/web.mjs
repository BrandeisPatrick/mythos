// Wrap the files emitted by Unity without changing its loader or WebAssembly.
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {brandPath} from './controls.mjs';
import {downloadCSS,downloadHTML} from './desktop-downloads.mjs';
const player = path.resolve('unity/builds/Web');
const files = fs.readdirSync(path.join(player, 'Build'));
function find(ext) {
  const found = files.filter(f => f.endsWith(ext));
  if (found.length !== 1) throw new Error('Expected one ' + ext + ' in ' + player);
  return 'Build/' + found[0];
}
const config = {
  dataUrl: find('.data.unityweb'),
  frameworkUrl: find('.framework.js.unityweb'),
  codeUrl: find('.wasm.unityweb'),
  streamingAssetsUrl: 'StreamingAssets',
  companyName:'Mythos',productName:'Mythos',productVersion:'1.0',
};
const write = (file,data) => fs.writeFileSync(path.join(player,file), data);
const soundDir=path.join(player,'assets/sound/fx');
fs.mkdirSync(soundDir,{recursive:true});
fs.copyFileSync('game/sound.js',path.join(player,'sound.js'));
const {tableGains}=JSON.parse(fs.readFileSync('unity/Mythos/Assets/Mythos/Resources/mythos-data.json'));
const cues=Object.keys(tableGains).map(key=>key+'.mp3').sort();
for(const file of fs.readdirSync(soundDir))
  if(file.endsWith('.mp3') && !cues.includes(file)) fs.unlinkSync(path.join(soundDir,file));
const audio=createHash('sha256').update(fs.readFileSync('game/sound.js'));
for(const file of cues){
  const bytes=fs.readFileSync(path.join('assets/sound/fx',file));
  fs.writeFileSync(path.join(soundDir,file),bytes);
  audio.update(file).update(bytes);
}
const audioVersion=audio.digest('hex').slice(0,16);
const manifest=JSON.parse(fs.readFileSync('manifest.webmanifest'));
for (const icon of manifest.icons) {
  const dest = path.basename(icon.src);
  fs.copyFileSync(icon.src,path.join(player,dest));
  icon.src=dest;
}
Object.assign(manifest,{name:'Mythos',short_name:'Mythos',start_url:'./',orientation:'landscape'});
write('manifest.webmanifest',JSON.stringify(manifest,null,2));
fs.copyFileSync('assets/lobby/Pearl.webp',path.join(player,'dawn.webp'));
fs.copyFileSync('assets/lobby/ashkarion.webp',path.join(player,'rider.webp'));
for(const font of ['alegreya-sc-800','asap-500','asap-700'])
  fs.copyFileSync('assets/fonts/'+font+'.woff2',path.join(player,font+'.woff2'));
write('index.html',`<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,height=device-height,initial-scale=1,viewport-fit=cover,user-scalable=no">
<meta name="theme-color" content="#f5f0e6">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png">
<link rel="manifest" href="manifest.webmanifest">
<title>Mythos</title>
<style>
*{box-sizing:border-box}
@font-face{font-family:AlegreyaSC;src:url(alegreya-sc-800.woff2) format('woff2');font-weight:800;font-display:swap}
@font-face{font-family:Asap;src:url(asap-500.woff2) format('woff2');font-weight:500;font-display:swap}
@font-face{font-family:Asap;src:url(asap-700.woff2) format('woff2');font-weight:700;font-display:swap}
html,body,canvas,main{margin:0;width:100%;height:100%;overflow:hidden;overscroll-behavior:none;background:#080e1b;color:#faf6ee;font:500 16px Asap,system-ui,sans-serif}
canvas{position:absolute;inset:0;touch-action:none;outline:0}
main{position:absolute;inset:0;display:flex;align-items:center;background:#f6f2e9 url(dawn.webp) 66.6667% 50%/cover no-repeat;color:#1e2f4a}
main[hidden]{display:none}
section{margin-left:max(6.25vw,env(safe-area-inset-left));width:min(27vw,54vh);position:relative;display:flex;flex-direction:column;align-items:center}
h1{font:800 min(6.6vw,12vh)/1 AlegreyaSC,Georgia,serif;margin:.14em 0 .44em;letter-spacing:-.045em}
small{font-size:clamp(12px,1.14vw,20px);display:flex;flex-direction:column;align-items:center;gap:.8em;letter-spacing:.18em;color:#435a77;font-weight:700}
svg{width:min(6vw,10vh);height:min(6vw,10vh);color:#ba8134;fill:currentColor;fill-rule:evenodd}
img{position:absolute;top:50%;left:66.6667%;transform:translate(-50%,-50%);width:min(57.8vw,84vh);height:min(57.8vw,84vh);object-fit:contain}
progress{display:block;width:95%;height:max(5px,.7vh);border:0;accent-color:#bd4439;background:#d3d8d9;transform:skew(-20deg)}
progress::-webkit-progress-bar{background:#d3d8d9}
progress::-webkit-progress-value{background:#bd4439}
p,a{font-size:clamp(13px,1.25vw,22px)}
p{margin:.85em 0;color:#344964;text-align:center;font-variant-numeric:tabular-nums}
a{display:inline-flex;align-items:center;justify-content:center;min-height:42px;font-weight:700;padding:0 1em;text-decoration:none;color:#435a77;position:absolute;top:100%;left:0;right:0}
a:hover,a:focus-visible{color:#12263d;text-decoration:underline}
main:not(.failed) a{display:none}
#turn-device{display:none}
@media(orientation:portrait){#turn-device{position:fixed;inset:0;z-index:2147483647;background:#080e1b;color:#eef2ff;font:600 18px system-ui,sans-serif;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;text-align:center;padding:25px}#turn-device b{font:700 44px Georgia,serif}#turn-device i{width:75px;height:38px;border:3px solid #eac486;border-radius:7px;box-shadow:inset -6px 0 #eac486}}
${downloadCSS}
</style>
</head>
<body>
<div id="turn-device" role="status"><i aria-hidden="true"></i><b>Mythos</b>Turn your device sideways to play</div>
<canvas id="player" aria-label="Mythos card duel" tabindex="0"></canvas>
<main id="splash"><img src="rider.webp" alt="">
<section><small><svg viewBox="0 0 32 32" aria-hidden="true"><path d="${brandPath}"/></svg>THE LAST SHORE</small><h1>MYTHOS</h1><progress id="progress" max="1" value="0" aria-label="Loading Mythos"></progress>
<p id="status" role="status">Preparing the table…</p>
<a href="./" onclick="event.preventDefault();location.reload()">Retry loading</a></section></main>
${downloadHTML}
<script type="module">
import {sound} from './sound.js?v=${audioVersion}';
sound.tableMix();
globalThis.mythosEffects=sound;
let warmed=false;
const openSound=()=>{
 sound.wake();
 if(warmed)return;
 warmed=true;
 sound.load();
};
for(const e of ['pointerdown','pointerup','touchend','keydown'])
 document.addEventListener(e,openSound,{capture:true,passive:true});
</script>
<script src="${find('.loader.js')}"></script>
<script>
const canvas=document.querySelector('#player'), statusLine=document.querySelector('#status');
const fail=message=>{document.getElementById('splash').classList.add('failed');statusLine.textContent='Could not load Mythos. Check your connection and try again.';console.error(message)};
const config=${JSON.stringify(config)};
// Spend the available pixels on fine ink without multiplying a full tablet or
// laptop panel by its entire display scale. Use the same logical touch targets.
const touch=matchMedia('(pointer:coarse)').matches;
const limited=(navigator.deviceMemory||8)<=4 || (navigator.hardwareConcurrency||4)<6;
const budget=touch ? (limited?840000:1450000) : (limited?1900000:3600000);
const area=Math.max(innerWidth*innerHeight,1);
const limit=limited ? (touch?1.5:1.75) : 2;
config.devicePixelRatio=Math.min(devicePixelRatio||1,limit,Math.max(1,Math.sqrt(budget/area)));
if(typeof createUnityInstance!=='function')fail('Loader unavailable');
else createUnityInstance(canvas,config,value=>{
 document.querySelector('#progress').value=value;
 statusLine.textContent=value<.9?'Loading · '+Math.floor(value*100)+'%':'Preparing the table…';
}).then(instance=>{
 // Let Unity size the canvas and submit its first frame before uncovering it.
 requestAnimationFrame(()=>requestAnimationFrame(()=>{
   document.querySelector('#splash').hidden=true;
   if(!document.querySelector('#desktop-dialog').open)canvas.focus();
 }));
}).catch(fail);
</script>
</body></html>`);
console.log('Unity web shell ready',files.length,'player files');
