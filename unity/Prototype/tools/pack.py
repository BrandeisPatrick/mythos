"""Bundles the web build for a small host: <Blender's python> tools/pack.py out_dir
   Every land becomes one file; what several lands share, the heroes, the units and the screens get a file each. Meshes are packed a second time (dense.py),
   which makes a city four times smaller than gzip does. index.html unpacks them beside the page and hands the player the slices, so the player itself does not know about it."""
import gzip,json,multiprocessing,os,shutil,struct,subprocess,sys,re
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from dense import tight,KEEP,WAYS
here=os.path.dirname(os.path.abspath(__file__)); web=os.path.join(here,'../../builds/Prototype/Web'); S=web+'/StreamingAssets'; out=sys.argv[1]; MOST=243<<20 # the host holds 256 MB in one page
for d in ('Build','pack','StreamingAssets'): shutil.rmtree(f'{out}/{d}',ignore_errors=True); os.makedirs(f'{out}/{d}')
for a,b in (('loader.js','loader.js'),('data.unityweb','data.bin'),('framework.js.unityweb','framework_js.bin'),('wasm.unityweb','wasm.bin')): shutil.copy(f'{web}/Build/Web.{a}',f'{out}/Build/{b}')
# a small host takes files up to 32 MB: a larger player is cut in pieces and joined again on the page
whole=open(f'{out}/Build/data.bin','rb').read(); cut=28<<20; PARTS=[f'Build/data{i}.bin' for i in range(-(-len(whole)//cut))]; os.remove(f'{out}/Build/data.bin')
for i,p in enumerate(PARTS): open(f'{out}/{p}','wb').write(whole[i*cut:(i+1)*cut])
ls=lambda d:sorted(f for f in os.listdir(f'{S}/{d}') if not f.startswith('.') and not f.endswith('.meta'))
names={}; ARENAS=re.findall(r'"(\w+)"',re.search(r'Stations = \{([^}]*)\}',open(here+'/../Assets/Runtime/Versus.cs').read())[1])
lands=[a+'.bytes' for a in ARENAS] # of the old single places only those a duel is played in
for f in lands:
    b=gzip.open(f'{S}/land/{f}').read(); b=b[16:] if b[:4]==b'MYZ1' else b; n=struct.unpack('<4sI',b[:8])[1]; h=json.loads(b[8:8+n]); names[f[:-6]]=json.dumps([h['mats'],h['sky']])
cs=open(here+'/../Assets/Runtime/Screens.cs').read(); house={u:m[0] for m in re.findall(r"Id = '(\w)'.*?Units = new\[\] \{([^}]*)\}",cs) for u in re.findall(r'"(\w+)"',m[1])}
P={}
def put(pack,f): P.setdefault(pack,[]).append(f)
for f in lands: put('land_'+f[:-6],'land/'+f)
for f in ls('world'): k=f.rsplit('.',1)[0].replace('signs_',''); put('far' if k.endswith('_far') else 'ride' if k in 'VTCG' else 'ground' if len(k)>1 else 'world_'+k,'world/'+f)
for d in ('art','tex'):
    for f in ls(d):
        k=f.rsplit('.',1)[0]; k=k[:-3] if k.endswith('_rh') else k; u=[l for l,s in names.items() if f'"{k}"' in s]; put('pic_'+u[0] if len(u)==1 else 'pic_shared' if u else 'pic_world',f'{d}/{f}') if u or d=='tex' else None
for f in ls('fig'): m=re.match(r'(hero|run|stand|folk|soft|man|ride)_(\w)',f); put('fig_'+(m[2] if m else 'F'),'fig/'+f)
for f in ls('unit'): put('unit_'+house.get(re.split(r'[_.]',f)[0],'shared'),'unit/'+f)
put('fig_F','people.json')
for f in ls('ui'): put('origin' if f[:3] in ('hb_','hc_') else 'decks' if f[:4]=='box_' else 'ui','ui/'+f) if f[:3]!='hf_' else None
# the real decks: one bundle each, and one for the spells all of them share
game=here+'/../../Mythos/Assets/Mythos/Resources/mythos-data.json'; data=json.load(open(game)); home={m['slug']:data['decks'][m['deck']]['file'] for m in data['monsters'] if m.get('deck') in data['decks']}; files={d['file'] for d in data['decks'].values()}
for d,_,fs in sorted(os.walk(S+'/Mythos')):
    for f in sorted(fs):
        if not f.endswith('.bytes') or d.endswith('detail/lobby'): continue # the large pictures of the lobby are not shown here; the small ones are in the player
        k=f[:-6]; own=home.get(k) or next((w for w in (k,k.split('_')[-1]) if w in files),None); put('deck_'+(own or 'shared'),os.path.relpath(f'{d}/{f}',S))
fx=here+'/../../../assets/sound/fx'
for k in sorted(data['tableGains']): put('sound','@fx/'+k+'.mp3')
shutil.copy(here+'/../../../game/sound.js',out+'/sound.js')
os.makedirs(f'{out}/StreamingAssets/film')
for f in ls('film'): shutil.copy(f'{S}/film/{f}',f'{out}/StreamingAssets/film/{f}')
every=[f for fs in P.values() for f in fs if f.endswith('.bytes')]
with ProcessPoolExecutor(6,mp_context=multiprocessing.get_context('fork')) as pool: TIGHT=dict(zip(every,pool.map(tight,[f'{S}/{f}' for f in every])))
SMALL={} # large pictures go out smaller: longest side in pixels
for start,px in (('world/signs_',2048),('ui/box_',800),('ui/hc_',1500)):
    for f in [f for fs in P.values() for f in fs if f.startswith(start)]:
        SMALL[f]=f'{KEEP}/{os.path.basename(f)}'; subprocess.run(['sips','-Z',str(px),f'{S}/{f}','--out',SMALL[f]],check=True,stdout=subprocess.DEVNULL)
index={}
for p,fs in P.items():
    at=16
    with open(f'{out}/pack/{p}.bin','wb') as o:
        o.write(b'MYTHOSPACK 1\0\0\0\0') # a host that looks at the first bytes must not take a pack for the picture that comes first in it
        for f in fs:
            t=TIGHT.get(f); b=t[0]+t[1] if t else open(fx+f[3:] if f[0]=='@' else SMALL.get(f,f'{S}/{f}'),'rb').read(); o.write(b); index[f]=[p,at,len(b)]+([len(t[0]),t[2],t[3]] if t else []); at+=len(b)
    if at>31e6: print('TOO BIG',p,at)
page=open(here+'/web.html').read()
for a,b in (('Build/Web.loader.js','Build/loader.js'),('Build/Web.data.unityweb','Build/data.bin'),('Build/Web.framework.js.unityweb','Build/framework_js.bin'),('Build/Web.wasm.unityweb','Build/wasm.bin')): assert a in page,a; page=page.replace(a,b)
js="""<script id="unpack" type="text/plain">
%s
const crcs=new Uint32Array(256).map((_,n)=>{for(let k=0;k<8;k++)n=n&1?0xedb88320^(n>>>1):n>>>1;return n});
onmessage=async e=>{try{
  const {blob,head,how,size}=e.data,b=new Uint8Array(await blob.arrayBuffer()),raw=new Uint8Array(size),K=32768,steps=b.subarray(head,head+Math.ceil(size/K)),way=%s[how];
  if(unlzma(b.subarray(head+steps.length),raw,...way)!==size)throw new Error('A file came broken. Please reload the page.');
  for(let k=0;k<steps.length;k++){const d=steps[k];if(d)for(let i=Math.max(k*K,d),end=Math.min(size,k*K+K);i<end;i++)raw[i]+=raw[i-d]}
  const n=Math.ceil(size/65535),out=new Uint8Array(head+10+size+5*n+8),v=new DataView(out.buffer);let at=head+10,c=0xffffffff;
  out.set(b.subarray(0,head));out.set([31,139,8,0,0,0,0,0,0,255],head);
  for(let i=0;i<n;i++){const from=i*65535,q=Math.min(65535,size-from);out[at]=i===n-1?1:0;v.setUint16(at+1,q,true);v.setUint16(at+3,~q&65535,true);out.set(raw.subarray(from,from+q),at+5);at+=5+q}
  for(let i=0;i<size;i++)c=crcs[(c^raw[i])&255]^(c>>>8);
  v.setUint32(at,~c>>>0,true);v.setUint32(at+4,size,true);postMessage({out:out.buffer},[out.buffer]);
}catch(x){postMessage({why:String(x.message||x)})}};
</script>
<script>
{
  // the player asks for single files; they are slices of a few bundles
  const index = %s;
  const packs = {}, real = window.fetch.bind(window), sizes = %s;
  // always ask the server whether the stored copy is still right: an old pack under a new page would be read at the wrong places
  const fresh = (url, cache = 'no-cache') => real(url, { cache });
  const bundle = (name) => packs[name] ||= (async () => {
    for (const how of ['no-cache', 'reload']) {
      const r = await fresh('pack/' + name + '.bin', how);
      if (!r.ok) throw new Error(r.status + ' ' + name);
      const b = await r.blob(); if (b.size === sizes[name]) return b;
    }
    throw new Error('This page is older than its files. Please reload it.');
  })().catch((e) => { delete packs[name]; throw e; });
  // the meshes are packed tighter than the player can read: helpers beside the page unpack them and hand them over as a gzip that is only a wrapping
  let ahead = false;
  const helper = URL.createObjectURL(new Blob([document.getElementById('unpack').textContent], { type: 'text/javascript' })), helpers = [], waiting = [];
  const give = () => { while (waiting.length) { let w = helpers.find((h) => !h.job); if (!w) { if (helpers.length >= 3) return; w = new Worker(helper); w.onmessage = (e) => { const j = w.job; w.job = null; e.data.why ? j.no(new Error(e.data.why)) : j.ok(e.data.out); give(); }; w.onerror = (e) => { const j = w.job; w.job = null; helpers.splice(helpers.indexOf(w), 1); j?.no(new Error(e.message)); give(); }; helpers.push(w); } const j = w.job = waiting.shift(); w.postMessage(j.what); } };
  const unpack = (blob, head, how, size) => new Promise((ok, no) => { waiting.push({ what: { blob, head, how, size }, ok, no }); give(); });
  window.fetch = async (what, init) => {
    const url = new URL(typeof what === 'string' ? what : what.url || String(what), location.href);
    if (url.pathname.endsWith('/Build/data.bin')) {
      const parts = %s.map((p) => fresh(p)), size = %d;
      const stream = new ReadableStream({ async start(c) {
        try { for (const p of parts) { const r = (await p).body.getReader(); for (;;) { const { done, value } = await r.read(); if (done) break; c.enqueue(value); } } c.close(); } catch (e) { c.error(e); }
      } });
      return new Response(stream, { status: 200, headers: { 'Content-Length': String(size), 'Content-Type': 'application/octet-stream' } });
    }
    const fx = url.pathname.split('/assets/sound/fx/')[1], at = fx ? '@fx/' + fx : url.pathname.split('/StreamingAssets/')[1], slot = at && index[at];
    if (!slot) return url.pathname.includes('/Build/') ? fresh(url.href) : real(what, init);
    // while the player looks at the four origins, what the ride needs comes in already: no empty page after Begin
    if (slot[0] === 'origin' && !ahead) { ahead = true; (async () => { for (const n of ['ground', 'pic_shared', 'ride', 'pic_street', 'pic_curtain', 'fig_F', 'fig_D', 'world_W']) await bundle(n).catch(() => 0); })(); }
    let blob = (await bundle(slot[0])).slice(slot[1], slot[1] + slot[2], 'application/octet-stream');
    if (slot.length > 3) blob = new Blob([await unpack(blob, slot[3], slot[4], slot[5])]);
    return new Response(blob, { status: 200, headers: { 'Content-Length': String(blob.size), 'Content-Type': 'application/octet-stream' } });
  };
}
</script>
"""%(open(here+'/unlz.js').read(),json.dumps(WAYS),json.dumps(index,separators=(',',':')),json.dumps({p:os.path.getsize(f"{out}/pack/{p}.bin") for p in P},separators=(',',':')),json.dumps(PARTS),len(whole))
i=page.index('<script src="Build/loader.js">'); page=page[:i]+js+page[i:]
extra='../builds/Prototype/head.html' # lines only the host of this page needs
if os.path.exists(extra): page=page.replace('</title>','</title>\n'+open(extra).read().strip())
open(f'{out}/index.html','w').write(page); print(len(index),'files in',len(P),'bundles'); print(' '.join(f'{p}:{os.path.getsize(f"{out}/pack/{p}.bin")/1e6:.1f}' for p in P))

size=sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk(out) for f in fs); print('%.1f MB in all'%(size/1048576)); assert size<MOST,'too large for the host'
