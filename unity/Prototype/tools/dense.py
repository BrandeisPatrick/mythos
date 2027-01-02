"""Packs a mesh file far tighter than gzip: each 32 KB of it is first written as the difference to the corner before (whichever step fits that stretch best), then LZMA takes all of it.
   A city of 13 MB comes down to 3.3. tools/unlz.js reads it. Results are kept in builds/Prototype/dense, so only what changed is packed again. Needs numpy: run it with Blender's Python."""
import gzip,hashlib,lzma,os,zlib
import numpy as np
STEPS=(0,2,4,6,8,12,16,20,24,32,48); K=1<<15; KEEP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../builds/Prototype/dense'); WAYS=((3,0,2),(1,2,4),(0,2,2))
def tight(path): # (what stands before the gzip, steps and packed bytes, settings, full length); None when it does not pay
    b=open(path,'rb').read(); head=b'' if b[:2]==b'\x1f\x8b' else b[:16] if b[:4]==b'MYZ1' else None
    if head is None: return None
    raw=gzip.decompress(b[len(head):]); kept=f'{KEEP}/{hashlib.sha1(b).hexdigest()}'
    if os.path.exists(kept): c=open(kept,'rb').read(); return None if not c else (head,c[1:],c[0],len(raw))
    a=np.frombuffer(raw,'u1'); by={0:a}; out=a.copy(); steps=bytearray()
    for d in STEPS[1:]: q=a.copy(); q[d:]=a[d:]-a[:-d]; by[d]=q
    for i in range(0,len(a),K): d=min(STEPS,key=lambda d:len(zlib.compress(by[d][i+K//4:i+K//4*3].tobytes(),1))*(1 if d else .97)); steps.append(d); out[i:i+K]=by[d][i:i+K]
    plain=bytes(len(steps)); best=None
    for s,r in ((bytes(steps),out.tobytes()),(plain,raw)):
        for n,(lc,lp,pb) in enumerate(WAYS):
            c=s+lzma.compress(r,format=lzma.FORMAT_RAW,filters=[{'id':lzma.FILTER_LZMA1,'preset':6,'lc':lc,'lp':lp,'pb':pb,'dict_size':1<<26}])
            if not best or len(c)<len(best[1]): best=(n,c)
        if s==plain: break
    pays=len(best[1])<len(b)*.93; os.makedirs(KEEP,exist_ok=True); open(kept+'.new','wb').write(bytes([best[0]])+best[1] if pays else b''); os.replace(kept+'.new',kept)
    return (head,best[1],best[0],len(raw)) if pays else None
