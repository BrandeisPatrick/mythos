"""Standalone painting and bone-region rules adapted from the supplied hue and mix."""
import math
import numpy as np

# sRGB to Oklab through linear RGB and cube-root LMS.
M1=np.array([[.4122214708,.5363325363,.0514459929],
             [.2119034982,.6806995451,.1073969566],
             [.0883024619,.2817188376,.6299787005]])
M2=np.array([[.2104542553,.7936177850,-.0040720468],
             [1.9779984951,-2.4285922050,.4505937099],
             [.0259040371,.7827717662,-.8086757660]])

def lab(c):
    c=np.clip(c,0,1)
    linear=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    return np.cbrt(linear@M1.T)@M2.T

def rgb(k):
    linear=((k@np.linalg.inv(M2).T)**3)@np.linalg.inv(M1).T
    linear=np.clip(linear,0,1)
    return np.where(linear<=.0031308,linear*12.92,1.055*linear**(1/2.4)-.055)

def hx(h):
    return np.array([int(h[i:i+2],16) for i in (1,3,5)])/255

def base(m):
    nodes=m.node_tree.nodes if m.node_tree else []
    p=next((x for x in nodes if x.type=='BSDF_PRINCIPLED'),None)
    if p is None: return None,None
    bc=p.inputs['Base Color']
    queue=[link.from_node for link in bc.links]
    while queue:
        x=queue.pop()
        if x.type=='TEX_IMAGE': return bc,x
        queue.extend(link.from_node for socket in x.inputs for link in socket.links)
    return bc,None

def pixels(im):
    w,h=im.size
    a=np.empty(w*h*4,'f')
    im.pixels.foreach_get(a)
    return a.reshape(h,w,4)

def family(k,h,wd,c0=.045,l0=0,l1=1.0):
    chroma=np.hypot(k[...,1],k[...,2])
    angle=np.degrees(np.arctan2(k[...,2],k[...,1]))
    d=np.abs((angle-h+180)%360-180)
    return (np.clip((wd-d)/10+.5,0,1)*np.clip((chroma-c0)/.02+.5,0,1)
            *np.clip((k[...,0]-l0)/.04+.5,0,1)*np.clip((l1-k[...,0])/.04+.5,0,1))

def ramp(x,stops):
    levels=[p for p,_ in stops]
    colours=np.array([lab(hx(h)) for _,h in stops])
    return np.stack([np.interp(x,levels,colours[:,i]) for i in range(3)],-1)

def convert(image,rules,region,used):
    """Evaluate percentiles on the original painting, recolour only the atlas island."""
    k=image[used]
    y=k.copy()
    for fm,rule in rules:
        weights=family(image,*fm) if fm is not None else None
        w=weights[used,None] if fm is not None else 1.
        if isinstance(rule,dict):
            z=k.copy()
            z[:,0]=np.clip(z[:,0]*rule.get('val',1)+rule.get('add',0),0,1)
            angle=math.radians(rule.get('hue',0))
            c,s=math.cos(angle),math.sin(angle)
            u,v=k[:,1:].T*rule.get('sat',1)
            z[:,1],z[:,2]=u*c-v*s,u*s+v*c
        else:
            q=weights>.5 if fm is not None else np.ones(used.shape,bool)
            if region is not None and (q&region).sum()>200: q&=region
            if q.sum()<50: continue
            lo,hi=np.percentile(image[:,:,0][q],(3,97))
            z=ramp(np.clip((k[:,0]-lo)/max(hi-lo,.02),0,1),rule)
        y=y*(1-w)+z*w
    return rgb(y)

def split(o,regions):
    """Split by the dominant bone at the first corner, as in hue.dress."""
    me=o.data
    dom=np.full(len(me.vertices),-1)
    for v in me.vertices:
        if v.groups: dom[v.index]=max(v.groups,key=lambda g:g.weight).group
    which=np.full(len(o.vertex_groups)+1,-1)
    for i,g in enumerate(o.vertex_groups):
        which[i]=next((k for k,(_,test) in enumerate(regions) if test(g.name)),-1)
    mi=np.empty(len(me.polygons),'i')
    me.polygons.foreach_get('material_index',mi)
    first=np.array([p.vertices[0] for p in me.polygons])
    fr=which[dom[first]]
    new=mi.copy()
    original=list(me.materials)
    for k,(region,_) in enumerate(regions):
        for i,m in enumerate(original):
            q=(fr==k)&(mi==i)
            if not q.any() or m is None: continue
            copy=m.copy()
            copy.name=m.name.split('.')[0]+'@'+region
            me.materials.append(copy)
            new[q]=len(me.materials)-1
    me.polygons.foreach_set('material_index',new)
    me.update()

def uv_mask(uv,side):
    size=384
    if side%size: return None
    u=(uv*size).astype(int)%size
    mask=np.zeros((size,size),bool)
    mask[u[:,1],u[:,0]]=True
    for axis in (0,1):
        mask|=np.roll(mask,1,axis)|np.roll(mask,-1,axis)
    return mask.repeat(side//size,0).repeat(side//size,1)
