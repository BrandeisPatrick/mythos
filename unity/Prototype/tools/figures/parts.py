from lib import *
def pc(x,ys): # smooth interpolation through [(x,y)...]
    a=np.array(ys,float); t=np.interp(x,a[:,0],range(len(a))); i=np.clip(np.floor(t).astype(int),0,len(a)-2); f=t-i; g=f*f*(3-2*f)*.5+f*.5; return a[i,1]*(1-g)+a[i+1,1]*g
class Mask:
    """A blank face plate over the head of a Body. at(u,v): u -1..1 across, v 0 chin .. 1 brow."""
    def __init__(s,b,off=.012,wide=1.0,long=0.0,ridge=.012,brow=.006):
        dz=.88*(1.14-1) if not hasattr(b,'legs') else .88*(b.legs-1)
        s.z0=(1.455 if b.kind=='m' else 1.416)+dz-.008-long; s.z1=(1.645 if b.kind=='m' else 1.603)+dz; s.off=off; s.w=wide*(1.08 if b.kind=='m' else 1.0); s.ridge=ridge; s.brow=brow; s.yc=-.05
    def at(s,u,v,lift=0):
        u=np.asarray(u,float); v=np.asarray(v,float); w=pc(v,[(0,.016),(.08,.034),(.25,.056),(.5,.073),(.75,.079),(1,.068)])*s.w; D=pc(v,[(0,.083),(.12,.094),(.3,.099),(.5,.104),(.68,.103),(.85,.098),(1,.078)])
        a=u*radians(84); x=(w+s.off+lift)*np.sin(a)/sin(radians(84)); y=s.yc-(D+s.off+lift)*np.cos(a)*1.0
        r=s.ridge*np.exp(-(u/.16)**2)*pc(v,[(0,0),(.25,.2),(.42,1.35),(.7,.7),(.95,.2),(1,0)]); y=y-r-s.brow*np.exp(-((v-.72)/.05)**2)*(1-abs(u))
        return np.stack([x,y,s.z0+(s.z1-s.z0)*v],-1)
    def plate(s,name,mat,u0=-1,u1=1,v0=0,v1=1,nu=49,nv=41,thick=.006,cut=None,back=None):
        U,Vv=np.meshgrid(np.linspace(u0,u1,nu),np.linspace(v0,v1,nv)); P=s.at(U,Vv); f=[]
        for i in range(nv-1):
            for j in range(nu-1):
                if cut and not cut((U[i,j]+U[i,j+1])/2,(Vv[i,j]+Vv[i+1,j])/2): continue
                f.append((i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j))
        o=mesh(name,P.reshape(-1,3),f,mat); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
        if back: o.data.materials.append(back)
        m=o.modifiers.new('t','SOLIDIFY'); m.thickness=thick; m.offset=-1; return o
    def decal(s,name,line,w,mat,lift=.0035,n=40):
        """A painted stroke along [(u,v)...]; w half width in uv, number or list."""
        L=np.array(line,float); t=np.linspace(0,len(L)-1,n); q=np.stack([np.interp(t,range(len(L)),L[:,k]) for k in (0,1)],1); W=np.interp(t,range(len(L)),w) if hasattr(w,'__len__') else np.full(n,w); T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([-T[:,1],T[:,0]],1)
        G=np.stack([s.at((q+N*W[:,None]*k)[:,0],(q+N*W[:,None]*k)[:,1],lift) for k in np.linspace(-1,1,7)],1); return grid(name,G,mat)
def lathe(name,prof,a0,a1,mat,n=72,sx=1,sy=1,cy=0,ztilt=None):
    """prof: [(r,z)...] bottom to top; angle 0 = front (-y), goes round."""
    A=np.radians(np.linspace(a0,a1,n)); P=[[(r*sx*sin(a),cy-r*sy*cos(a),z+(ztilt(a,i/(len(prof)-1)) if ztilt else 0)) for a in A] for i,(r,z) in enumerate(prof)]; return grid(name,P,mat)
def dens(pts,n):
    P=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],n); return [tuple(np.interp(x,d,P[:,k]) for k in range(P.shape[1])) for x in t]
def place(o,loc,rot=(0,0,0),s=1):
    o.location=loc; o.rotation_euler=[radians(r) for r in rot]; o.scale=(s,)*3; return o
def fix(o):
    bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world=Matrix(); return o

def border(o,test,slot):
    """Give faces another material slot: test(centre, index)."""
    for f in o.data.polygons:
        if test(f.center,f.index): f.material_index=slot
def finish(rules,INK,skip=()):
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.name in skip or o.get('done'): continue
        k=o.name.split('.')[0]; th,sub,w=rules.get(k,(0,0,.0032)); polish(o,th,sub,w,INK); o['done']=1
def clump(name,keys,mat,root=None,flat=.45,n=10):
    """One lock of hair: keys [(x,y,z,width)...] tapered, flattened."""
    P=np.array(keys,float); m=len(P); t=np.linspace(0,m-1,(m-1)*7+1); Q=[]
    for x in t:
        i=min(int(x),m-2); u=x-i; a,b,c,d=[P[max(0,min(m-1,j))] for j in (i-1,i,i+1,i+2)]; Q.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    Q=np.array(Q); W=np.maximum(Q[:,3],0); C=Q[:,:3]; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; up=C-np.array(root if root is not None else (0,0,0)); S=np.cross(T,up); S/=np.linalg.norm(S,axis=1)[:,None]+1e-9; N=np.cross(S,T)
    A=np.linspace(0,2*pi,n,endpoint=False); G=C[:,None]+S[:,None]*(W[:,None]*np.cos(A))[...,None]+N[:,None]*(W[:,None]*flat*np.maximum(np.sin(A),-.3))[...,None]; return grid(name,G,mat,closed=True)
def shoe(b,side,mat,sole=None,grow=.012,top=.10,heel=0):
    """A clean shoe: the hull of the foot, grown, on a flat sole."""
    k=1 if side=='L' else -1; P=[p for p in b.v if p[0]*k>.05 and p[2]<top and p[2]>-.02]; bm=bmesh.new(); [bm.verts.new(p) for p in P]; r=bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True); [bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True) for _ in range(5)]; bm.normal_update()
    for v in bm.verts: v.co+=v.normal*(grow+.006); v.co.z=max(v.co.z,.004)
    me=bpy.data.meshes.new('shoe'); bm.to_mesh(me); o=bpy.data.objects.new('shoe',me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); me.shade_smooth(); b.attach(o,'foot.'+side)
    if sole:
        bm2=bmesh.new(); bm2.from_mesh(me); q=[v.co.copy() for v in bm2.verts if v.co.z<.03]; c=sum(q,V())/len(q); bm3=bmesh.new()
        for z in (-.012,.022): [bm3.verts.new((c.x+(p.x-c.x)*1.06,c.y+(p.y-c.y)*1.04,z)) for p in q]
        bmesh.ops.convex_hull(bm3,input=bm3.verts); bmesh.ops.delete(bm3,geom=[v for v in bm3.verts if not v.link_faces],context='VERTS'); m2=bpy.data.meshes.new('sole'); bm3.to_mesh(m2); s=bpy.data.objects.new('sole',m2); bpy.context.scene.collection.objects.link(s); m2.materials.append(sole); b.attach(s,'foot.'+side)
    return o
