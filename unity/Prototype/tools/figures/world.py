import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts import *
import lib,tint
rng=np.random.default_rng(7)
OPT=[int(c) for c in os.environ.get('OPT','0000')]; OPT=dict(zip('DFXR',OPT))
def tone(f): lib.TINT[:]=[f,OPT.get(f,0)]; return tint.SKYB[f][OPT[f]] if f in OPT else None
def bring(n):
    with bpy.data.libraries.load(HERE+'/'+n+'.blend') as (a,b): b.objects=[o for o in a.objects]
    r=[o for o in b.objects if o and o.type=='MESH' and not any(m and m.name.startswith('sheer') for m in o.data.materials)]
    for o in r: bpy.context.scene.collection.objects.link(o)
    for o in r:
        for m in o.data.materials:
            if m: m['fig']=1
    unmask(n,r); return r
def unmask(n,r):
    """Masks belong to Sacred: the others show darkness, or eyes under a hood."""
    import bmesh as _b
    f=lambda m:(m.__setitem__('t',1),m)[1]
    if n in('dom','sol'):
        vd=f(cel('nf_v','#241634','#140b20','#07030d')); gl=f(glow('nf_g','#ffc95a',1.25))
        for o in r:
            k=o.name.split('.')[0]
            if k=='mask': o.data.materials[0]=vd
            elif k=='slit': o.data.materials[0]=gl
            elif k=='eye': o.hide_render=True; o.hide_viewport=True
    if n=='sac':
        import masks
        for o in r:
            if o.name.split('.')[0] in('maskL','maskR','seam','eye','tear','spike'): o.hide_render=True; o.hide_viewport=True
        g=bpy.data.objects.new('MASK',None); bpy.context.scene.collection.objects.link(g); g.location=(0,-.072,1.985); g.scale=(.27,)*3
        for h in masks.mask(0): h.parent=g
        r.append(g)
        for o in r:
            if o.name.split('.')[0] in('feather','quill'): o.visible_shadow=False
    if n=='def':
        vd=f(cel('nf_x','#2a2024','#171014','#060304')); gl=f(glow('nf_e','#ff8a2a',1.3))
        for o in r:
            k=o.name.split('.')[0]
            if k in('xa','xb','crack'): o.hide_render=True; o.hide_viewport=True
            elif k=='mask':
                fl=next((m for q in r for m in q.data.materials if m and m.name.split('.')[0]=='flare'),None); o.data.materials[0]=vd; o.data.materials.append(fl); i=len(o.data.materials)-1; P=[o.matrix_world@p.center for p in o.data.polygons]; zs=[p.z for p in P]; z0,z1=min(zs),max(zs)
                for p,c in zip(o.data.polygons,P): p.material_index=i if c.z<z0+(z1-z0)*.50-(c.x-.116)*.25 else 0
            elif k=='eye':
                o.data.materials[0]=gl; c=sum((v.co for v in o.data.vertices),V((0,0,0)))/len(o.data.vertices)
                for v in o.data.vertices: v.co=c+(v.co-c)*1.45
def box(name,c,s,mat,rot=(0,0,0),w=0,bev=0):
    x,y,z=[q/2 for q in s]; o=mesh(name,[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],mat,False); o.location=c; o.rotation_euler=[radians(r) for r in rot]
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=1
    if w: ink(o,w)
    return o
def dup(o,loc,rot=(0,0,0),s=1):
    q=o.copy(); bpy.context.scene.collection.objects.link(q); q.location=loc; q.rotation_euler=[radians(r) for r in rot]; q.scale=s if hasattr(s,'__len__') else (s,)*3; return q
def join(obs,name):
    for o in obs: fix(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); obs[0].name=name; return obs[0]
def cloud(c,s,mat,n=14,seed=0,flat=.45):
    r=np.random.default_rng(seed); bm=bmesh.new()
    for i in range(n):
        u=r.uniform(-1,1); R=.34*(1-.55*abs(u))*r.uniform(.7,1.2); m=Matrix.Translation((u*1.0,r.uniform(-.25,.25),R*.45+r.uniform(0,.18)*(1-abs(u))))@Matrix.Scale(R,4); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1,matrix=m)
    for v in bm.verts: v.co.z=max(v.co.z,0)*(flat/.45)
    me=bpy.data.meshes.new('cloud'); bm.to_mesh(me); o=bpy.data.objects.new('cloud',me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); me.shade_smooth(); o.location=c; o.scale=(s,)*3; o.visible_shadow=False; return o
def rock(c,s,mat,seed=0,down=True,w=0):
    r=np.random.default_rng(seed); bm=bmesh.new(); k=11
    L=[(1,0),(1.02,-.10),(.8,-.45),(.5,-.85),(.2,-1.25),(.03,-1.5)] if down else [(1,0),(.9,.3),(.6,.7),(.2,1.1),(.02,1.3)]
    P=[[((q*(.82+.3*r.random()))*cos(a),(q*(.82+.3*r.random()))*sin(a),z*(.85+.3*r.random()) if z else 0) for a in np.linspace(0,2*pi,k,endpoint=False)] for q,z in L]
    o=grid('rock',P,mat,closed=True,smooth=False); me=o.data; me.from_pydata if 0 else None; bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.new([bm.verts[i] for i in range(k)]); bm.to_mesh(me); o.location=c; o.scale=s if hasattr(s,'__len__') else (s,)*3
    if w: ink(o,w)
    return o
def stairs(n,w,rise,run_,mat,y0=0,z0=0,inkw=.01,grow=0):
    for i in range(n): box('step',(0,y0-(i+.5)*run_,z0-(i+.5)*rise-3),(w+grow*i,run_,rise+6),mat,w=inkw)
def column(h,r,mat,cap,w=.01,flutes=14):
    A=np.linspace(0,2*pi,flutes*4,endpoint=False); P=[[(r*q*(1-.07*abs(cos(a*flutes/2)))*cos(a),r*q*(1-.07*abs(cos(a*flutes/2)))*sin(a),z) for a in A] for z,q in ((0,1),(h*.4,.97),(h,.84))]
    return join([grid('col',P,mat,closed=True),box('c1',(0,0,h+r*.2),(r*2.5,r*2.5,r*.4),cap),box('c2',(0,0,r*.12),(r*2.7,r*2.7,r*.5),cap),lathe('c3',[(r*.86,h-r*.35),(r*1.15,h)],0,360,cap,n=24)],'column')
def streak(pts,r,mat): return tube('streak',pts,[r*.1]+[r]*(len(pts)-2)+[r*.1],mat)
def go(out,bg,w=1600,h=900,pct=1.0,samples=24):
    bpy.context.view_layer.update(); render(HERE+'/'+out,int(w*pct),int(h*pct),bg,samples)
