"""Bundles the web build for a small host: python3 tools/pack.py out_dir
   Every land becomes one file for its meshes and one for its own pictures; what several lands share, the heroes, the units and the screens get a file each.
   index.html hands the player the slices, so the player itself does not know about it."""
import gzip,json,os,shutil,struct,sys,re
here=os.path.dirname(os.path.abspath(__file__)); web=os.path.join(here,'../../builds/Prototype/Web'); S=web+'/StreamingAssets'; out=sys.argv[1]; MOST=250<<20 # the host holds 256 MB in one page
for d in ('Build','pack','StreamingAssets'): shutil.rmtree(f'{out}/{d}',ignore_errors=True); os.makedirs(f'{out}/{d}')
for a,b in (('loader.js','loader.js'),('data.unityweb','data.bin'),('framework.js.unityweb','framework_js.bin'),('wasm.unityweb','wasm.bin')): shutil.copy(f'{web}/Build/Web.{a}',f'{out}/Build/{b}')
# a small host takes files up to 32 MB: a larger player is cut in pieces and joined again on the page
whole=open(f'{out}/Build/data.bin','rb').read(); cut=28<<20; PARTS=[f'Build/data{i}.bin' for i in range(-(-len(whole)//cut))]; os.remove(f'{out}/Build/data.bin')
for i,p in enumerate(PARTS): open(f'{out}/{p}','wb').write(whole[i*cut:(i+1)*cut])
ls=lambda d:sorted(f for f in os.listdir(f'{S}/{d}') if not f.startswith('.') and not f.endswith('.meta'))
names={}
for f in ls('land'):
    b=gzip.open(f'{S}/land/{f}').read(); b=b[16:] if b[:4]==b'MYZ1' else b; n=struct.unpack('<4sI',b[:8])[1]; h=json.loads(b[8:8+n]); names[f[:-6]]=json.dumps([h['mats'],h['sky']])
cs=open(here+'/../Assets/Runtime/Screens.cs').read(); house={u:m[0] for m in re.findall(r"Id = '(\w)'.*?Units = new\[\] \{([^}]*)\}",cs) for u in re.findall(r'"(\w+)"',m[1])}
P={}
def put(pack,f): P.setdefault(pack,[]).append(f)
for f in ls('land'): put('land_'+f[:-6],'land/'+f)
for d in ('art','tex'):
    for f in ls(d):
        k=f.rsplit('.',1)[0]; k=k[:-3] if k.endswith('_rh') else k; u=[l for l,s in names.items() if f'"{k}"' in s]; put('pic_'+u[0] if len(u)==1 else 'pic_shared',f'{d}/{f}')
for f in ls('fig'): m=re.match(r'(hero|run|stand|folk|soft)_(\w)',f); put('fig_'+(m[2] if m else 'F'),'fig/'+f)
for f in ls('unit'): put('unit_'+house.get(re.split(r'[_.]',f)[0],'shared'),'unit/'+f)
for f in ls('ui'): m=re.match(r'h[bf]_(\w)',f); put('ui_'+m[1] if m else 'ui','ui/'+f)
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
index={}
for p,fs in P.items():
    at=16
    with open(f'{out}/pack/{p}.bin','wb') as o:
        o.write(b'MYTHOSPACK 1\0\0\0\0') # a host that looks at the first bytes must not take a pack for the picture that comes first in it
        for f in fs: b=open(fx+f[3:] if f[0]=='@' else f'{S}/{f}','rb').read(); o.write(b); index[f]=[p,at,len(b)]; at+=len(b)
    if at>31e6: print('TOO BIG',p,at)
page=open(here+'/web.html').read()
for a,b in (('Build/Web.loader.js','Build/loader.js'),('Build/Web.data.unityweb','Build/data.bin'),('Build/Web.framework.js.unityweb','Build/framework_js.bin'),('Build/Web.wasm.unityweb','Build/wasm.bin')): assert a in page,a; page=page.replace(a,b)
js="""<script>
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
    const blob = (await bundle(slot[0])).slice(slot[1], slot[1] + slot[2], 'application/octet-stream');
    return new Response(blob, { status: 200, headers: { 'Content-Length': String(slot[2]), 'Content-Type': 'application/octet-stream' } });
  };
}
</script>
"""%(json.dumps(index,separators=(',',':')),json.dumps({p:os.path.getsize(f"{out}/pack/{p}.bin") for p in P},separators=(',',':')),json.dumps(PARTS),len(whole))
i=page.index('<script src="Build/loader.js">'); page=page[:i]+js+page[i:]
extra='../builds/Prototype/head.html' # lines only the host of this page needs
if os.path.exists(extra): page=page.replace('</title>','</title>\n'+open(extra).read().strip())
open(f'{out}/index.html','w').write(page); print(len(index),'files in',len(P),'bundles'); print(' '.join(f'{p}:{os.path.getsize(f"{out}/pack/{p}.bin")/1e6:.1f}' for p in P))

size=sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk(out) for f in fs); print('%.1f MB in all'%(size/1048576)); assert size<MOST,'too large for the host'
