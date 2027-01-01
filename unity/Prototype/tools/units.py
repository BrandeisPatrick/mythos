"""Bake skinned glTF idle clips into gzip-compressed MYU1 units.

blender -b -P units.py -- out name:look:faction:H:W ...
The no-argument build (sh bl.sh units.py) writes the full deck to out/.
"""
import sys, struct, gzip, json, math
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy, bmesh
import numpy as np
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import looks, hue


def import_glb(path):
    """Remove empty mesh references and meshopt NONE filters in a private copy."""
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    empty={i for i,m in enumerate(doc['meshes']) if not m['primitives']}
    for node in doc['nodes']:
        if node.get('mesh') in empty:
            node.pop('mesh')
            node.pop('skin',None)
    for i in empty:
        # The importer still validates unreferenced mesh definitions.
        doc['meshes'][i]['primitives']=next(m['primitives'] for m in doc['meshes'] if m['primitives'])
    for view in doc['bufferViews']:
        for ext in view.get('extensions',{}).values():
            if isinstance(ext,dict) and ext.get('filter')=='NONE':
                ext.pop('filter')
    head=json.dumps(doc,separators=(',',':')).encode()
    head+=b' '*(-len(head)%4)
    tail=data[20+n:]
    with TemporaryDirectory(dir=ROOT) as folder:
        fixed=Path(folder)/path.name
        header=struct.pack('<II4s',20+len(head)+len(tail),len(head),b'JSON')
        fixed.write_bytes(data[:8]+header+head+tail)
        bpy.ops.import_scene.gltf(filepath=str(fixed),merge_vertices=True)

def array(items, field, width=1, dtype='f'):
    a=np.empty(len(items)*width,dtype)
    items.foreach_get(field,a)
    return a.reshape(-1,width) if width>1 else a

def pose(t):
    bpy.context.scene.frame_set(math.floor(t),subframe=float(t%1))
    return bpy.context.evaluated_depsgraph_get()

def world(o,dg):
    e=o.evaluated_get(dg)
    m=np.array(e.matrix_world)
    return array(e.data.vertices,'co',3)@m[:3,:3].T+m[:3,3]

def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import_glb(ROOT/'monsters'/name/(name+'_web.glb'))
    scene=bpy.context.scene
    idle=bpy.data.actions['idle']
    for o in scene.objects:
        if o.type=='ARMATURE':
            ad=o.animation_data_create()
            for track in ad.nla_tracks: track.mute=True
            ad.action=idle
            ad.action_slot=idle.slots[0]
    return [o for o in scene.objects if o.type=='MESH' and 'Icosphere' not in o.name],tuple(idle.frame_range)

def linear(h):
    c=hue.hx(h)
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).tolist()

def choose_loop(obs,a,b):
    def sample(t):
        dg=pose(t)
        return np.concatenate([world(o,dg)[::5] for o in obs])
    start,end=sample(a),sample(b)
    err=lambda x,y: np.sqrt(np.mean((x-y)**2))
    if err(start,end)<1e-6: return a,b,False
    # Prefer a long period in a tie. Search subframes near the best match.
    ts=np.linspace(a,b,65)
    pp=[sample(t) for t in ts]
    _,i,j=min((err(pp[i],pp[j])+1e-7*(64+i-j),i,j)
              for i in range(33) for j in range(i+32,65))
    x,y=ts[i],ts[j]
    for step in ((b-a)/128,(b-a)/256,(b-a)/512):
        left=[(t,sample(t)) for t in (x-step,x,x+step) if t>=a]
        right=[(t,sample(t)) for t in (y-step,y,y+step) if t<=b]
        _,x,y=min((err(p,q),u,v) for u,p in left for v,q in right if v-u>=(b-a)*.49)
    print('loop',a,b,x,y,flush=True)
    # A one-way turn has no matching endpoint. Traverse it forward and back
    # over the original duration rather than jumping on the twelfth step.
    gap=err(sample(x),sample(y))
    if gap>max(err(pp[i],pp[i+5]) for i in range(60))*1.5:
        print('reflected loop',flush=True)
        return a,b,True
    return x,y,False

def simplify(o,budget):
    # Collapse once in bind space, before the armature. Weld UV splits while
    # keeping loop UVs, and let the modifier interpolate the deform weights.
    bpy.context.view_layer.objects.active=o
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
    bm.to_mesh(o.data)
    bm.free()
    m=o.data
    if len(m.polygons)>budget:
        protect={g.index for g in o.vertex_groups if g.name.lower().startswith(
            ('head','jaw','eye','hand','finger','thumb','mouth','claw','face','paw','beak'))}
        detail=[v.index for v in m.vertices if any(g.weight>.3 and g.group in protect for g in v.groups)]
        vg=o.vertex_groups.new(name='collapse')
        vg.add(list(range(len(m.vertices))),1,'REPLACE')
        if detail: vg.add(detail,.45,'REPLACE')
        md=o.modifiers.new('reduce','DECIMATE')
        md.ratio=budget/len(m.polygons)
        md.use_collapse_triangulate=True
        md.vertex_group=vg.name
        md.vertex_group_factor=2
        bpy.ops.object.modifier_move_to_index(modifier=md.name,index=0)
        bpy.ops.object.modifier_apply(modifier=md.name)
    m=o.data
    orient(m)
    if m.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
    m.edges.foreach_set('use_edge_sharp',np.zeros(len(m.edges),bool))
    m.update()

def norm(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)

def wrap(P,N,F,U,M):
    """Clip in barycentric space so new vertices follow the same skin at every pose."""
    U=U.astype(float)
    U-=np.floor(U.min(axis=1,keepdims=True))
    crosses=(U>1).any((1,2))
    if not crosses.any(): return P,N,F,U,M
    new_p=[]; new_n=[]; faces=[]; coords=[]; mats=[]
    for i in np.flatnonzero(crosses):
        polygons=[np.eye(3)]
        for axis in range(2):
            values=U[i,:,axis]
            for boundary in range(1,math.ceil(values.max())):
                split=[]
                for poly in polygons:
                    d=poly@values-boundary
                    if d.min()>=0 or d.max()<=0:
                        split.append(poly)
                        continue
                    left=[]; right=[]
                    for j,w in enumerate(poly):
                        if d[j-1]*d[j]<0:
                            t=d[j-1]/(d[j-1]-d[j])
                            edge=(1-t)*poly[j-1]+t*w
                            left.append(edge)
                            right.append(edge)
                        if d[j]<=0: left.append(w)
                        if d[j]>=0: right.append(w)
                    split.extend((np.array(left),np.array(right)))
                polygons=split
        for poly in polygons:
            xy=poly@U[i]
            xy=np.clip(xy-np.floor(xy.mean(0)),0,1)
            start=P.shape[1]+len(new_p)
            for w in poly:
                new_p.append(w@P[:,F[i]])
                new_n.append(norm(w@N[:,F[i]]))
            for j in range(1,len(poly)-1):
                ix=np.array([0,j,j+1])
                faces.append(start+ix)
                coords.append(xy[ix])
                mats.append(M[i])
    print('wrapped',crosses.sum(),'into',len(faces),flush=True)
    return (np.concatenate((P,np.stack(new_p,1)),1),np.concatenate((N,np.stack(new_n,1)),1),
            np.concatenate((F[~crosses],faces)),np.concatenate((U[~crosses],coords)),
            np.concatenate((M[~crosses],mats)))

def visible(o,dg):
    p=world(o,dg)
    faces=array(o.data.loops,'vertex_index',1,'i').reshape(-1,3)
    a,b,c=p[faces.T]
    keep=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-9
    return p[np.unique(faces[keep])]

def orient(m):
    """Correct negative-volume closed components, preserving open sheet winding."""
    bm=bmesh.new()
    bm.from_mesh(m)
    # A tiny closed shell can collapse to a pair of coincident faces.
    seen=set()
    duplicates=[]
    for face in bm.faces:
        key=tuple(sorted(v.index for v in face.verts))
        if key in seen: duplicates.append(face)
        seen.add(key)
    if duplicates: bmesh.ops.delete(bm,geom=duplicates,context='FACES')
    remaining=set(bm.faces)
    while remaining:
        group=[remaining.pop()]
        closed=True
        for face in group:
            for edge in face.edges:
                closed &= edge.is_manifold
                for other in edge.link_faces:
                    if other in remaining:
                        remaining.remove(other)
                        group.append(other)
        if closed:
            if any(not e.is_contiguous for f in group for e in f.edges):
                bmesh.ops.recalc_face_normals(bm,faces=group)
            origin=group[0].verts[0].co.copy()
            volume=sum(f.normal.dot(f.calc_center_median()-origin)*f.calc_area() for f in group)
            if volume<0: bmesh.ops.reverse_faces(bm,faces=group)
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()

def corners(P,N,F,U):
    """Split shading on folds where averaging would point through the surface.
    The outline always follows the welded vertex across UV and shading splits.
    """
    lo=P.min((0,1))
    sz=np.maximum(P.max((0,1))-lo,1e-5)
    decoded=np.rint((P-lo)/sz*65535)*sz/65535
    a,b,c=decoded[:,F.T].transpose(1,0,2,3)
    normals=norm(np.cross(b-a,c-a))
    dots=(normals*N[:,F].mean(2)).sum(-1)
    sharp=(dots<.045).any(0)
    face_id=np.where(sharp,np.arange(len(F))+1,0)
    uv=np.rint(U.reshape(-1,2)*65535).astype('<u2')
    key=np.column_stack((F.ravel(),uv,np.repeat(face_id,3)))
    _,first,idx=np.unique(key,axis=0,return_index=True,return_inverse=True)
    vi=F.ravel()[first]
    q=N[:,vi].copy()
    n=q.copy()
    hard=sharp[first//3]
    n[:,hard]=normals[:,first[hard]//3]
    missing=np.linalg.norm(n,axis=2)<.1
    n[missing]=q[missing]
    missing=np.linalg.norm(q,axis=2)<.1
    q[missing]=n[missing]
    idx=idx.reshape(-1,3)[:,[0,2,1]]
    return P[:,vi][:,:,[0,2,1]],n[:,:,[0,2,1]],q[:,:,[0,2,1]],uv[first],idx

def geometry(obs,times,center,scale):
    frames=[]
    for t in times:
        dg=pose(t)
        ps=[]; ns=[]
        for o in obs:
            e=o.evaluated_get(dg)
            ps.append((world(o,dg)-center)*scale)
            ns.append(norm(array(e.data.vertices,'normal',3)@np.linalg.inv(np.array(e.matrix_world)[:3,:3])))
        frames.append(np.stack([np.concatenate(ps),np.concatenate(ns)]))
    P,N=np.stack(frames,axis=1)
    faces=[]; uv=[]; mats=[]; slots=[]
    base=0
    for o in obs:
        m=o.data
        m.calc_loop_triangles()
        li=array(m.loop_triangles,'loops',3,'i')
        if o.matrix_world.to_3x3().determinant()<0: li=li[:,[0,2,1]]
        faces.append(array(m.loops,'vertex_index',1,'i')[li]+base)
        layer=m.uv_layers.active
        uv.append(array(layer.data,'uv',2)[li] if layer else np.zeros((*li.shape,2)))
        mats.append(array(m.loop_triangles,'material_index',1,'i')+len(slots))
        slots.extend(m.materials)
        base+=len(m.vertices)
    F,U,M=map(np.concatenate,(faces,uv,mats))
    # Discard triangles that remain collapsed throughout idle.
    alive=np.zeros(len(F),bool)
    for p in P:
        a,b,c=p[F.T]
        alive|=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-10
    F,U,M=F[alive],U[alive],M[alive]
    # Coincident double-sided faces sometimes survive an edge collapse.
    _,unique=np.unique(np.sort(F,axis=1),axis=0,return_index=True)
    F,U,M=F[unique],U[unique],M[unique]
    P,N,F,U,M=wrap(P,N,F,U,M)
    ix=np.argsort(M,kind='stable')
    F,U,M=F[ix],U[ix],M[ix]
    assert U.min()>=0 and U.max()<=1
    # Compact before quantization so unused effect vertices never enlarge the box.
    used,remap=np.unique(F,return_inverse=True)
    return (*corners(P[:,used],N[:,used],remap.reshape(F.shape),U),M,slots)

def coverage(tri,size):
    """Rasterise UV triangles in bounded batches. Include subpixel corners."""
    t=tri.astype('f')*(size/65535.)
    mask=np.zeros((size,size),bool)
    for start in range(0,len(t),256):
        q=t[start:start+256]
        lo=np.floor(q.min(1)).astype(int)
        dim=np.floor(q.max(1)).astype(int)-lo+1
        count=dim.prod(1)
        k=np.repeat(np.arange(len(q)),count)
        pixel=np.arange(len(k))-(np.cumsum(count)-count)[k]
        x=lo[k,0]+pixel%dim[k,0]
        y=lo[k,1]+pixel//dim[k,0]
        inside=np.ones(len(k),bool)
        for j in range(3):
            a=q[:,j]
            edge=q[:,j-1]-a
            other=q[:,j-2]-a
            sign=np.sign(edge[:,0]*other[:,1]-edge[:,1]*other[:,0])
            # Half a pixel of padding protects narrow islands.
            dx,dy=edge.T
            d=dx[k]*(y+.5-a[k,1])-dy[k]*(x+.5-a[k,0])
            inside&=d*sign[k]>=-.5*(abs(dx[k])+abs(dy[k]))
        mask[y[inside]%size,x[inside]%size]=True
    return mask

def paint_atlas(im,groups,uv,idx,samples):
    """Use one painting. Expand each region into the original island gutters."""
    src=hue.pixels(im)
    if not any(rule for rule,parts in groups): return src
    size=len(src)
    labels=np.full((size,size),-1,'i')
    # Assign small details last, so they win at shared edges.
    groups.sort(key=lambda item:-sum(p['count'] for p in item[1]))
    image=hue.lab(src[:,:,:3])
    for k,(rule,parts) in enumerate(groups):
        tri=np.concatenate([idx[p['first']//3:(p['first']+p['count'])//3] for p in parts])
        labels[coverage(uv[tri],size)]=k
    for _ in range(5):
        expanded=labels.copy()
        for d in (-1,1):
            for axis in (0,1):
                adjacent=np.roll(labels,d,axis)
                np.copyto(expanded,adjacent,where=expanded<0)
        labels=expanded
    result=src.copy()
    for k,(rule,parts) in enumerate(groups):
        if not rule: continue
        used=labels==k
        # Same percentile mask as hue.dress, evaluated on the source painting.
        mask=hue.uv_mask(samples[parts[0]['first']],size)
        result[used,:3]=hue.convert(image,rule,mask,used)
    return result

def materials(name,look,M,slots,out,uv,idx,original_uv):
    samples={}
    lights=look.get('light',{})
    parts=[]; paints={}
    for i in np.unique(M):
        m=slots[i]
        k=m.name.split('.')[0]
        kind=k.split(':')[0].split('@')[0]
        key=kind+('@'+k.split('@')[1] if '@' in k else '')
        sp=lights.get('spec',{}).get(kind)
        rim=lights.get('rim')
        bc,t=hue.base(m)
        col=[1,1,1]
        if kind=='fx': col=linear(look.get('fx','#fff1dc'))
        elif not t and kind=='glow' and ':#' in k: col=linear(k.split(':')[1][:7])
        elif not t: col=list(bc.default_value[:3]) if bc else col
        part=dict(first=int(np.searchsorted(M,i))*3,count=int((M==i).sum())*3,
                  col=col,glow=int(kind in ('glow','fx')),tex=None,clip=0,
                  sh=lights.get('sh',[[.19,.15,.28],[.60,.55,.72]]),
                  spec=[linear(sp[0]),*sp[1:3]] if sp else None,
                  rim=[linear(rim[0]),[rim[1][j] for j in (0,2,1)],rim[2],rim[3]] if rim else None,
                  val=lights.get('val',1),sat=lights.get('sat',1))
        parts.append(part)
        if t and kind!='fx':
            rules=look.get('rules',{})
            R=rules.get(key,rules.get(kind,[]))
            if R: samples[part['first']]=original_uv[m.name]
            paints.setdefault((t.image,m.name if R else ''),(R,[]))[1].append(part)
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    fmt=scene.render.image_settings
    images=list(dict.fromkeys(im for im,_ in paints))
    for j,im in enumerate(images):
        groups=[group for (image,_),group in paints.items() if image==im]
        a=paint_atlas(im,groups,uv,idx,samples)
        side=min(im.size[0],int(1024/math.sqrt(len(images)))//4*4)
        cut=bool(a[:,:,3].min()<.5)
        pic=bpy.data.images.new('painting',im.size[0],im.size[1],alpha=cut)
        pic.pixels.foreach_set(a.ravel())
        if side!=im.size[0]: pic.scale(side,side)
        fmt.file_format='PNG' if cut else 'JPEG'
        fmt.color_mode='RGBA' if cut else 'RGB'
        fmt.quality=85
        file=name+'_'+str(j)+('.png' if cut else '.jpg')
        pic.save_render(str(out/file),scene=scene)
        for _,group in groups:
            for p in group: p.update(tex=file,clip=int(cut))
        bpy.data.images.remove(pic)
    return parts

def combine(parts,idx):
    """Region-specific rules are baked. Only different uniforms require a draw."""
    groups={}
    for part in parts:
        start=part['first']//3
        end=start+part['count']//3
        uniforms={k:v for k,v in part.items() if k not in ('first','count')}
        key=json.dumps(uniforms,sort_keys=True)
        groups.setdefault(key,(uniforms,[]))[1].append(idx[start:end])
    result=[]
    triangles=[]
    cursor=0
    for uniforms,batches in groups.values():
        count=sum(b.size for b in batches)
        result.append(dict(first=cursor,count=count,**uniforms))
        triangles.extend(batches)
        cursor+=count
    return result,np.concatenate(triangles)

def pack(name,P,N,Q,uv,idx,parts,seconds,ink):
    lo=P.min((0,1))
    sz=np.maximum(P.max((0,1))-lo,1e-5)
    nv=P.shape[1]
    # off[0:3] = uint indices, UNorm16 UVs, UNorm8 widths.
    # Each pose then contributes three aligned streams: position, normal, hull.
    data=bytearray()
    off=[]
    def put(a):
        data.extend(bytes(-len(data)%4))
        off.append(len(data))
        data.extend(a.tobytes())
    put(idx.astype('<u4'))
    put(uv)
    put(np.full(nv,round(.012/.03*255),'u1'))
    for p,n,q in zip(P,N,Q):
        pos=np.zeros((nv,4),'<u2')
        pos[:,:3]=np.rint((p-lo)/sz*65535)
        normal=np.zeros((nv,4),'i1')
        normal[:,:3]=np.rint(n*127)
        put(pos)
        put(normal)
        normal[:,:3]=np.rint(q*127)
        put(normal)
    h=dict(name=name,frames=len(P),seconds=seconds,nv=nv,ni=idx.size,lo=lo.tolist(),
           sz=sz.tolist(),off=off,parts=parts,ink=linear(ink))
    j=json.dumps(h,separators=(',',':'),allow_nan=False).encode()
    j+=b' '*(-len(j)%4)
    return gzip.compress(struct.pack('<4sI',b'MYU1',len(j))+j+data,6,mtime=0)

def verify(path,reference,uv,idx):
    """Read back from disk using only the public header and stream layout."""
    raw=gzip.decompress(path.read_bytes())
    magic,n=struct.unpack_from('<4sI',raw)
    assert magic==b'MYU1' and n%4==0
    h=json.loads(raw[8:8+n])
    data=memoryview(raw)[8+n:]
    count=h['nv']
    off=h['off']
    assert h['name']==path.stem and h['frames']==len(reference)==12 and h['seconds']>0
    assert count==reference.shape[1] and h['ni']==idx.size<=66000 and idx.size%3==0
    assert len(off)==39 and off[0]==0 and all(i%4==0 for i in off)
    def read(slot,dtype,width,rows=count):
        a=np.frombuffer(data,dtype,rows*width,off[slot])
        end=off[slot]+a.nbytes
        assert (end+3)//4*4==(off[slot+1] if slot+1<len(off) else len(data))
        return a.reshape(rows,width)
    tri=read(0,'<u4',3,h['ni']//3)
    assert tri.max()<count and len(np.unique(tri))==count and np.array_equal(tri,idx)
    tex=read(1,'<u2',2)/65535.
    assert np.array_equal(tex,uv/65535.) and tex.min()>=0 and tex.max()<=1
    assert (read(2,'u1',1)==102).all()
    cursor=0
    pics=set()
    for part in h['parts']:
        assert part['first']==cursor and part['count']>0 and part['count']%3==0
        cursor+=part['count']
        if part['tex']: pics.add(path.parent/part['tex'])
    assert cursor==tri.size
    pixels=0
    total=path.stat().st_size
    for pic in pics:
        total+=pic.stat().st_size
        im=bpy.data.images.load(str(pic),check_existing=False)
        w,height=im.size
        assert w>0 and height>0
        pixels+=w*height
        bpy.data.images.remove(im)
    assert pixels<=1024**2 and total<=1200000
    frames=[]
    inward=flat=0
    for i in range(12):
        p=read(3+3*i,'<u2',4)[:,:3]/65535.*h['sz']+h['lo']
        normal=read(4+3*i,'i1',4)[:,:3]/127.
        hull=read(5+3*i,'i1',4)[:,:3]/127.
        assert np.max(np.linalg.norm(p-reference[i],axis=1))<=np.linalg.norm(h['sz'])/131070+1e-9
        a,b,c=p[tri.T]
        area=np.cross(b-a,c-a)
        direction=np.sum(area*normal[tri].mean(1),axis=1)
        valid=np.linalg.norm(area,axis=1)>1e-12
        inward+=int(np.sum(valid & (direction<=0)))
        flat+=int(np.sum(~valid))
        for v in (normal,hull):
            assert np.max(abs(np.linalg.norm(v,axis=1)-1))<.01
        frames.append(p)
    error=np.linalg.norm(frames[0]-reference[0],axis=1).max()
    step=np.sqrt(np.mean(np.sum((np.roll(frames,1,axis=0)-frames)**2,axis=2),axis=1))
    ratio=step[0]/max(step[1:].max(),1e-12)
    print(f"| {path.stem} | {len(tri)} | {count} | {len(h['parts'])} | {h['seconds']:.3f} | "
          f"{tex.min():.4f}–{tex.max():.4f} | {error*1e6:.2f} | {ratio:.2f} | "
          f"{inward} | {flat} | {pixels} | {total} |",flush=True)
    return inward,flat,ratio

def export(out,job):
    name,style,f,H,W=job.split(':')
    if style not in ('new','plain','ivory') or f not in ('D','F','X','R'):
        raise ValueError('Unknown look or faction in '+job)
    look={} if style=='plain' else looks.DRAGON['ivory'] if style=='ivory' else looks.BY[name][1]['new']
    ink='#0a0710' if style=='plain' else dict(D='#0c0a10',F='#22343c',X='#000000',R='#1d3f7c')[f]
    # The gzip window and UV seam count make bytes per triangle model-specific.
    # Always retry from the original mesh to avoid compounding collapse error.
    budget=12500
    for attempt in range(6):
        obs,(a,b)=load(name)
        if not attempt:
            x,y,reflect=choose_loop([o for o in obs if "_fx" not in o.name],a,b)
            times=np.linspace(x,y,12,endpoint=False)
            if reflect: times=x+(y-x)*np.minimum(np.arange(12),12-np.arange(12))/6
            r=bpy.context.scene.render
            seconds=(y-x)*r.fps_base/r.fps
            dg=pose(x)
            cloud=np.concatenate([visible(o,dg) for o in obs])
            lo,hi=np.percentile(cloud,[.4,99.6],axis=0)
            scale=min(float(H)/(hi[2]-lo[2]),float(W)/(hi[0]-lo[0]))
            center=(lo+hi)/2
            center[2]=lo[2]
        pose(x)
        original_uv={}
        for o in obs:
            if '_fx' not in o.name:
                if look.get('regions'): hue.split(o,look['regions'])
                if look:
                    mesh=o.data
                    coords=array(mesh.uv_layers.active.data,'uv',2)
                    slot=array(mesh.polygons,'material_index',1,'i')
                    for i,m in enumerate(mesh.materials):
                        if m: original_uv[m.name]=coords[np.repeat(slot==i,3)]%1
                simplify(o,budget)
        P,N,Q,uv,idx,M,slots=geometry(obs,times,center,scale)
        parts=materials(name,look,M,slots,out,uv,idx,original_uv)
        parts,idx=combine(parts,idx)
        size=sum((out/f).stat().st_size for f in {p['tex'] for p in parts if p['tex']})
        blob=pack(name,P,N,Q,uv,idx,parts,seconds,ink)
        total=len(blob)+size
        print('TRY',name,budget,len(idx),len(uv),len(blob),size,total,flush=True)
        if total<=1200000 and len(idx)<=22000:
            path=out/(name+'.bytes')
            path.write_bytes(blob)
            inward,flat,ratio=verify(path,P,uv,idx)
            assert inward==flat==0 and ratio<1.25
            print('Saved',name,flush=True)
            return
        budget=int(budget*min(.9,21000/len(idx),(1160000-size)/len(blob)))
    raise ValueError('budget exceeded '+name)

def main(args):
    if len(args)<2:
        raise ValueError('Expected out_dir and at least one name:look:faction:H:W')
    out=Path(args[0]).resolve()
    out.mkdir(parents=True,exist_ok=True)
    print('| Monster | Triangles | Vertices | Parts | Seconds | UV range | Max µm | Wrap ratio | Inward | Collapsed | Pixels | Bytes |',flush=True)
    print('|---|'+'---:|'*11,flush=True)
    for job in args[1:]:
        with TemporaryDirectory(dir=out) as stage:
            export(Path(stage),job)
            for item in sorted(Path(stage).iterdir(),key=lambda p:p.suffix=='.bytes'):
                item.replace(out/item.name)

# The background launcher passes only a script name.
DECK="""
kindrake:plain:D:1.75:2.1 cindermaw:plain:D:1.75:2.1
ashkarion:ivory:D:3.1:3.2 macarella:plain:D:1.75:2.1
crostaceus:plain:D:1.75:2.1 torteron:new:D:3.1:3.2
chochinra:plain:F:1.75:2.1 sarakappa:plain:F:1.75:2.1
kohakura:new:F:3.1:3.2 kartouche:plain:F:1.75:2.1
behemotor:plain:F:1.75:2.1 torquebull:new:F:3.1:3.2
dawnkeel:new:F:3.1:3.4 alcyrix:plain:X:1.75:2.1
rondivane:plain:X:1.75:2.1 kondorath:new:X:3.1:3.4
skirrow:plain:X:1.75:2.1 arcwright:plain:X:1.75:2.1
bastigon:new:X:3.1:2.55 selkarth:plain:R:1.75:2.1
akridos:plain:R:1.75:2.1 khepharon:new:R:3.1:3.2
skaldvegg:plain:R:1.75:2.1 hrafnor:plain:R:1.75:2.1
drakhavn:new:R:3.1:3.2 sylvagrand:new:R:3.1:3.2
""".split()

if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['out',*DECK])
