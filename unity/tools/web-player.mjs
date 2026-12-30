import { chromium, webkit, devices } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import sharp from 'sharp';

export async function distance(a,b){
  const sample=x=>sharp(x).resize(100,48,{fit:'fill'}).removeAlpha().raw().toBuffer();
  const x=await sample(a),y=await sample(b);
  let n=0;
  for(let i=0;i<x.length;i++)n+=Math.abs(x[i]-y[i]);
  return n/x.length;
}

export async function player(mode='wide',address) {
  const home=path.resolve('unity/builds/Web');
  const types={'.html':'text/html','.js':'text/javascript','.wasm':'application/wasm','.webp':'image/webp','.png':'image/png','.webmanifest':'application/manifest+json'};
  types['.woff2']='font/woff2';
  types['.mp3']='audio/mpeg';
  const server=http.createServer((req,res)=>{
    const url=new URL(req.url,'http://localhost/');
    const f=path.resolve(home, '.'+url.pathname.replace(/\/$/,'/index.html'));
    if(!f.startsWith(home+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()){res.writeHead(404);return res.end();}
    res.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream','content-length':fs.statSync(f).size});
    fs.createReadStream(f).pipe(res);
  });
  if(!address)await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
  const url=address||'http://127.0.0.1:'+server.address().port+'/';
  const apple=mode==='webkit';
  const touch=mode!=='wide'&&mode!=='desktop';
  const [width,height]=mode==='desktop'?[1920,1080]:mode==='tablet'?[1024,768]:touch?[844,390]:[1280,720];
  let browser;
  try{
    browser=apple?await webkit.launch():await chromium.launch({args:['--ignore-gpu-blocklist','--mute-audio','--num-raster-threads=2',...(process.platform==='darwin'?['--use-angle=metal','--enable-gpu']:['--enable-unsafe-swiftshader','--use-angle=swiftshader'])]});
    const p=await browser.newPage({viewport:{width,height},hasTouch:touch,isMobile:touch,deviceScaleFactor:Number(process.env.MYTHOS_DPI||1),...(apple?{userAgent:devices['iPhone 14'].userAgent}:{})});
    return {p,url,width,height,touch,close:async()=>{await browser.close(); server.close();}};
  }catch(e){if(browser)await browser.close();server.close();throw e;}
}
