"""Makes street people: blender -b -P make.py -- out_dir F_0[:walk,idle] ...   Writes out_dir/fig/man_*.bytes, out_dir/blend/man_*.blend and out_dir/parts/man_*.json"""
import bpy,sys,os,json,time
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here); sys.path.insert(0,os.path.dirname(here)); sys.path.insert(0,os.path.join(os.path.dirname(here),'figures'))
ARGS=sys.argv[sys.argv.index('--')+1:]; OUT=ARGS[0]; sys.argv=sys.argv[:sys.argv.index('--')+1]+[OUT+'/fig']
import numpy as np, figures, lib, colours, importlib
from body import *
import core
figures.COARSE[:]=[float(os.environ.get('STEP','.0020')),int(os.environ.get('NSTEP','9'))]
N=dict(walk=16,idle=12,talk=16,work=16,sit=12)
def material(land,key):
    fold=key.endswith('*'); c=colours.LAND[land][key.rstrip('*')]; n='%s'%c[0]
    if fold: return lib.glow(n+' fold',c[3] if key.count('*')==1 else c[2],1.)
    return lib.glow(n,c[1],c[2]) if len(c)==3 else lib.cel(n,*c[1:4],spec=c[4] if len(c)>4 else None)
def collect(name,F,land,ink):
    col=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col); obs=[]
    for w,(V,fs,ids) in sorted(F.V.items()):
        me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(),[],fs); ms=list(dict.fromkeys(ids))
        for m in ms: me.materials.append(material(land,m))
        ix={m:i for i,m in enumerate(ms)}; me.polygons.foreach_set('material_index',[ix[m] for m in ids]); me.shade_smooth(); o=bpy.data.objects.new('%s %.4f'%(name,w),me); o['inkw']=w; col.objects.link(o); obs.append(o)
    return obs
BASE=tuple(figures.COARSE)
def person(C,only=None):
    s=C(); figures.COARSE[:]=getattr(s,'coarse',BASE); b=Body(**s.body); land=s.key[0]; lib.fresh(); lib.MATS.clear(); figures.PALS.clear(); figures.PN.clear(); lib.inkmat(colours.INK[land]); info=dict(name=s.name,land=land,loops={}); tot=0
    for lp,sec in s.loops.items():
        if only and lp not in only: continue
        n=N[lp]; fn=lambda p: s.spec(b,lp,p); d=level(b,fn,n*2) if lp!='sit' else 0; Ps=[]
        for i in range(n): q=fn(i/n); r=q['root']; q['root']=(r[0],r[1],r[2]-d); P=pose(b,q); P.loop=lp; P.i=i; P.n=n; P.sec=sec; Ps.append(P)
        cloth=s.cloth(b,lp,Ps,sec) if hasattr(s,'cloth') else None; turned=None; fr=[]; tri=0; top=0; low=9
        for i,P in enumerate(Ps):
            F=core.Fig(turned); s.draw(F,P,None,{k:v[i] for k,v in cloth.items()} if cloth else None); turned=F.turned; C_=F.count if i==0 else C_; fr.append(figures.gather(collect('%s_%02d'%(lp,i),F,land,colours.INK[land]))); tri=F.n; z=np.concatenate([np.concatenate(v[0])[:,2] for v in F.V.values()]); top=max(top,z.max()); low=min(low,z.min())
        name='man_%s_%s'%(s.key,lp); figures.write(name,fr); kb=os.path.getsize(OUT+'/fig/%s.bytes'%name)/1000; tot+=kb; info['loops'][lp]=dict(seconds=sec,frames=n); info['triangles']=tri; info.setdefault('height',round(float(top),3)); print('LOOP',name,'triangles',tri,'low %.4f'%low,'top %.3f'%top,'%.0f kB'%kb,flush=True)
        if os.environ.get('COUNT'): print('  corners',sum(C_.values()),sorted(C_.items(),key=lambda x:-x[1]))
        if lp=='walk': info['metres']=round(s.gait['L'],3)
    info['kB']=round(tot); info.update(getattr(s,'info',{})); print('PERSON',s.key,s.name,'%.0f kB'%tot,flush=True); os.makedirs(OUT+'/blend',exist_ok=True); os.makedirs(OUT+'/parts',exist_ok=True)
    if not only: json.dump(info,open(OUT+'/parts/man_%s.json'%s.key,'w')); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=OUT+'/blend/man_%s.blend'%s.key,compress=True)
for job in ARGS[1:]:
    k,*o=job.split(':'); M=importlib.import_module('cast_'+k[0])
    for C in M.CAST:
        if C.key==k or len(k)==1: t=time.time(); person(C,o[0].split(',') if o else None); print('took %.1f s'%(time.time()-t),flush=True)
