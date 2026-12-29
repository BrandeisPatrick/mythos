// Wrap the files emitted by Unity without changing its loader or WebAssembly.
import fs from 'node:fs';
import path from 'node:path';
import {brandPath} from './controls.mjs';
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
const manifest=JSON.parse(fs.readFileSync('manifest.webmanifest'));
for (const icon of manifest.icons) {
  const dest = path.basename(icon.src);
  fs.copyFileSync(icon.src,path.join(player,dest));
  icon.src=dest;
}
Object.assign(manifest,{name:'Mythos · The Last Shore',short_name:'Mythos',start_url:'./',orientation:'landscape'});
write('manifest.webmanifest',JSON.stringify(manifest,null,2));
fs.copyFileSync('assets/look3/lit_dragon.webp',path.join(player,'dawn.webp'));
fs.copyFileSync('assets/look3/free_ashkarion.webp',path.join(player,'rider.webp'));
for(const font of ['alegreya-sc-800','asap-500','asap-700'])
  fs.copyFileSync('assets/fonts/'+font+'.woff2',path.join(player,font+'.woff2'));
write('index.html',`<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,height=device-height,initial-scale=1,viewport-fit=cover,user-scalable=no">
<meta name="theme-color" content="#0c1020">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png">
<link rel="manifest" href="manifest.webmanifest">
<title>Mythos · The Last Shore</title>
<style>
*{box-sizing:border-box}
@font-face{font-family:AlegreyaSC;src:url(alegreya-sc-800.woff2) format('woff2');font-weight:800;font-display:swap}
@font-face{font-family:Asap;src:url(asap-500.woff2) format('woff2');font-weight:500;font-display:swap}
@font-face{font-family:Asap;src:url(asap-700.woff2) format('woff2');font-weight:700;font-display:swap}
html,body,canvas,main{margin:0;width:100%;height:100%;overflow:hidden;overscroll-behavior:none;background:#080e1b;color:#faf6ee;font:500 16px Asap,system-ui,sans-serif}
canvas{position:absolute;inset:0;touch-action:none;outline:0}
main{position:absolute;inset:0;display:flex;align-items:center;background:linear-gradient(90deg,#090f20db,transparent),url(dawn.webp) center/cover}
main[hidden]{display:none}
section{margin-left:max(6vw,env(safe-area-inset-left));width:min(37vw,64vh);z-index:1}
h1{font:800 min(8.6vw,14vh)/1 AlegreyaSC,Georgia,serif;margin:.08em 0 .45em}
small{font-size:clamp(12px,1.3vw,24px);display:flex;align-items:center;gap:.7em;letter-spacing:.15em;color:#ffd68b;font-weight:700}
svg{width:2em;height:2em;fill:currentColor;fill-rule:evenodd}
img{position:absolute;right:3%;width:55%;height:94%;object-fit:contain}
progress{display:block;width:100%;height:max(4px,.6vh);border:0;accent-color:#ffd68b;background:#38506a}
progress::-webkit-progress-bar{background:#38506a}
progress::-webkit-progress-value{background:#ffd68b}
p,a{font-size:clamp(14px,1.45vw,24px)}
p{margin:.85em 0 1.55em;color:#e2ebf8}
a{display:inline-flex;align-items:center;min-height:40px;font-weight:700;padding:.7em 1.05em;background:#202c42;color:#faf6ee;text-decoration:none;border:1px solid #566a89;clip-path:polygon(0 0,100% 0,100% calc(100% - 11px),calc(100% - 11px) 100%,0 100%)}
a:hover,a:focus-visible{background:#344965;border-color:#76daff;outline:0}
#turn-device{display:none}
@media(orientation:portrait){#turn-device{position:fixed;inset:0;z-index:2147483647;background:#080e1b;color:#eef2ff;font:600 18px system-ui,sans-serif;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;text-align:center;padding:25px}#turn-device b{font:700 44px Georgia,serif}#turn-device i{width:75px;height:38px;border:3px solid #eac486;border-radius:7px;box-shadow:inset -6px 0 #eac486}}
</style>
</head>
<body>
<div id="turn-device" role="status"><i aria-hidden="true"></i><b>Mythos</b>Turn your device sideways to play</div>
<canvas id="player" aria-label="Mythos card duel" tabindex="0"></canvas>
<main id="splash"><img src="rider.webp" alt="">
<section><small><svg viewBox="0 0 32 32" aria-hidden="true"><path d="${brandPath}"/></svg>THE LAST SHORE</small><h1>Mythos</h1><progress id="progress" max="1" value="0" aria-label="Loading Mythos"></progress>
<p id="status" role="status">Preparing the table…</p>
<a href="https://brandeispatrick.github.io/mythos/">Play browser edition</a></section></main>
<script src="${find('.loader.js')}"></script>
<script>
const canvas=document.querySelector('#player'), statusLine=document.querySelector('#status');
const fail=message=>{statusLine.textContent='Could not load Mythos. Reload or open the browser edition.';console.error(message)};
const config=${JSON.stringify(config)};
config.devicePixelRatio=Math.min(devicePixelRatio||1,matchMedia('(pointer:coarse)').matches ? 1.5 : 1.75);
if(typeof createUnityInstance!=='function')fail('Loader unavailable');
else createUnityInstance(canvas,config,value=>{
 document.querySelector('#progress').value=value;
 statusLine.textContent=value<.9?'Loading the island · '+Math.floor(value*100)+'%':'Preparing the table…';
}).then(instance=>{
 document.querySelector('#splash').hidden=true;canvas.focus();
}).catch(fail);
</script>
</body></html>`);
console.log('Unity web shell ready',files.length,'player files');
