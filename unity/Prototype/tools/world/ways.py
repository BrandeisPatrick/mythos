"""Everything between the cities: the ring road on its pillars, stations, woods, rocks, the causeway to the citadel, the lift to the sky.
   blender -b -P ways.py -- p5_dir ways_kit.blend nature_kit.blend out.blend ground.bytes"""
import bpy,sys,os,json,random,struct,gzip
import numpy as np
from mathutils import Vector as V,Matrix
from math import *
A=sys.argv[sys.argv.index('--')+1:]; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,A[0]]; import lay; from kit5 import *
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; R=random.Random(5)
K={}
MOUNT=os.path.join(os.path.dirname(A[2]),'MOUNTAIN.blend'); PLACES_=os.path.join(os.path.dirname(A[1]),'BETWEEN.blend')
for f in A[1:3]+[q for q in (MOUNT,PLACES_) if os.path.exists(q)]:
    with bpy.data.libraries.load(f) as (a_,b_): b_.collections=list(a_.collections)
    for c in b_.collections:
        if c: K[c.name]=c; [setattr(o,'hide_render',False) for o in c.all_objects]
HEX=dict(rock_sea='#a3aeae',leaf_a='#5d9c7c',leaf_b='#8fc59a',leaf_c='#3a6f62',olive_a='#8fa383',olive_b='#b6c3a0',olive_c='#5f7764',dry_a='#b9ad72',dry_b='#8f8a5c',nite_a='#3b3550',nite_b='#574d73',nite_c='#2a2639',sky_a='#bfe3e2',sky_b='#edf6ee',sky_c='#93c8d2',blossom='#ffe9c9',bark='#7a6250',bark_pale='#d9cfbd',bark_nite='#3a3244',rock_warm='#d3bb92',rock_grey='#76748a',rock_white='#e9ebe6',petal_white='#f4f6f0',rock_grey2='#5f5d74',rock_warm2='#bfa57a',rock_white2='#cfd6d6',grass='#86c79a',grass_dry='#c2b67c',grass_nite='#4a4560',grass_sky='#a9d8c0',sand='#ecdcb6',gold='#d9b25a',petal_blue='#7fb6ee',petal_violet='#8d74c9',petal_gold='#f0cf7a')
P_=dict(way_white=('f_clean',3.2,'#f2f4f0',dict(dirt=.12)),way_grey=('f_clean',3.2,'#c3c9c8',dict(dirt=.22)),way_dark=('f_deck',4,'#59616b',dict(dirt=.22,rough=.6)),way_line=('f_clean',3,'#f8fbf4',dict(dirt=.1)),way_mint=('panel',3,'#35d6b6',dict(dirt=.15)),way_gold=('c_gold',1.5,'#d9b25a',dict(metal=.6,rough=.4)),way_steel=('tech',1.4,'#8d9aa0',dict(dirt=.25,rough=.7)),way_rubber=('panel',2,'#20262b',dict(dirt=.2)),way_red=('panel',2,'#d8574f',dict(dirt=.2)),way_rust=('tech',1.6,'#6a5a5e',dict(dirt=.5)),
 stone=('block',3.2,'#e6d3ab',dict(dirt=.35)),stone2=('f_wall',1.6,'#cdb892',dict(dirt=.4)),iron=('tech',1.4,'#3a3340',dict(dirt=.25,rough=.7)),rail=('marble',2.4,'#f0e2c2',dict(dirt=.25)),pave=('f_pave',3.6,'#eeeae2',dict(dirt=.14)),pave_d=('f_pave',3.0,'#dcc9a2',dict(dirt=.3)),pave_x=('f_pave',3.0,'#6d6878',dict(dirt=.45)),pave_r=('marble',3.0,'#eef3f0',dict(dirt=.1)),trail=('plaster',5.,'#d9c9a0',dict(dirt=.35)))
P_.update(RUIN_brick=('brick',5,'#63596c',dict(dirt=.5)),RUIN_chalk=('plaster',6,'#8f88a0',dict(dirt=.5)),RUIN_concrete=('f_wall',9,'#686275',dict(dirt=.6)),RUIN_coral=('plaster',5,'#6e5468',dict(dirt=.5)),RUIN_dust=('f_deck',9,'#4d465a',dict(dirt=.5)),RUIN_iron=('tech',5,'#332f3d',dict(dirt=.4)),RUIN_plaster=('plaster',7,'#746d84',dict(dirt=.6)),RUIN_road=('f_deck',8,'#484353',dict(dirt=.5)),RUIN_rock=('f_wall',18,'#4a4458',dict(dirt=.6)),RUIN_sage=('plaster',5,'#586258',dict(dirt=.5)),RUIN_steel=('tech',6,'#6a6479',dict(dirt=.5)))
P_.update(stone_warm=('block',3.2,'#e0cba2',dict(dirt=.3)),stone_warm2=('block',2.6,'#c6ab7e',dict(dirt=.35)),stone_white=('plaster',3.4,'#eee9dc',dict(dirt=.25)),timber=('plank',1.8,'#8a6b52',dict(dirt=.3)),cloth_violet=('cloth',2.2,'#75659a',dict(dirt=.25)),cloth_plain=('cloth',2.2,'#d9ccb0',dict(dirt=.25)),concrete_old=('f_wall',4,'#a9a7a4',dict(dirt=.4)),way_rust=('tech',1.6,'#8a6a5c',dict(dirt=.5)),water_blue=('panel',2,'#5f9fb8',dict(dirt=.05)))
TX=dict(rock=('plaster',5.5,dict(dirt=.35)),leaf=('cloth',3.2,dict(dirt=.0)),bark=('plank',2.2,dict(dirt=.3)),grass=('leaf',5.,dict(dirt=.1)))
def dress():
    for m in list(bpy.data.materials):
        b=m.name.split('.')[0]
        if b in P_: t,s,c,kw=P_[b]; paint(m,t,s,c,**kw)
        elif b in HEX: k='rock' if b.startswith(('rock','sand')) else 'bark' if b.startswith('bark') else 'grass' if b.startswith('grass') else 'leaf'; t,s,kw=TX[k]; paint(m,t,s,HEX[b],**kw)
        elif b=='RUIN_hearth': lit_(m,'#ffb76a',2.6)
        elif b.startswith('glow'): lit_(m,dict(glow_mint='#3dffc8',glow_white='#fffdf2',glow_warm='#ffdca0',glow_red='#ff6a5c',glow_violet='#b79cff',glow_gold='#ffd27a',glow_screen='#a5efe6').get(b,'#fffdf2'),2.2)
        elif b=='water_foam': lit_(m,'#f4fbff',.9)
        elif 'glass' in b: m['u_kind']='glass'; m['u_col']='#dff4f2'; m['u_a']=.14
        elif b.startswith('sign') or b in('screen',): paint(m,'panel',2,'#2b5a63')
        else: print('OTHER',m.name)
for n_,c in K.items():      # the cliffs by the sea are pale
    if n_.startswith('mt_f_') or n_.startswith('sea_'):
        for o in c.all_objects:
            if o.type=='MESH':
                for i,m in enumerate(o.data.materials):
                    if m and m.name.split('.')[0]=='rock_grey': o.data.materials[i]=bpy.data.materials.get('rock_sea') or bpy.data.materials.new('rock_sea')
for n_ in [k for k in K if k.startswith('bt_mill')]:      # the sails are a part of their own, turning round their axle
    for o in [o for o in K[n_].objects if o.name.startswith('blades_')]:
        c=bpy.data.collections.new('blades_'+n_); K[n_].objects.unlink(o); c.objects.link(o); c.instance_offset=o.location; c.use_fake_user=True; K[c.name]=c; AXLE=globals().setdefault('AXLE',{}); AXLE[n_]=tuple(o.location)
for k_,c in K.items():
    if k_.startswith(('bt_','blades_')): c.use_fake_user=True
    if k_.startswith(('bt_well','bt_crates')):      # purple cloth only hangs in the land of the citadel
        for o in c.all_objects:
            for i,m in enumerate(o.data.materials):
                if m and m.name.startswith('cloth_violet'): o.data.materials[i]=bpy.data.materials.get('cloth_plain') or bpy.data.materials.new('cloth_plain')
mt=lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n)
N={}
def put(part,x,y,z=0,a=0,s=1):
    if part not in K: print('NOPART',part) if part not in N else None; N[part]=0; return
    o=bpy.data.objects.new(part,None); o.instance_type='COLLECTION'; o.instance_collection=K[part]; o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(radians(a),4,'Z')@Matrix.Scale(s,4); S.collection.objects.link(o); N[part]=N.get(part,0)+1; return o
def mesh(name,v,f,mi,ms):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); [me.materials.append(mt(m)) for m in ms]; me.polygons.foreach_set('material_index',mi); me.update(); return link(bpy.data.objects.new(name,me))
def box(name,x0,x1,y0,y1,z0,z1,m): return mesh(name,[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[0]*6,[m])
X,Z,H=lay.ground(); RP,RY,RL=lay.road(H)
for _ in range(1):      # no hill reaches through the road
    d=np.full(H.shape,1e9); y_=np.zeros(H.shape)
    for (a,b),yy in zip(RP[::2],RY[::2]):
        i0,i1=(int((v+lay.HALF)/lay.STEP) for v in (a-60,a+60)); j0,j1=(int((v+lay.HALF)/lay.STEP) for v in (b-60,b+60)); s=np.s_[max(j0,0):j1,max(i0,0):i1]; q=np.hypot(X[s]-a,Z[s]-b); k=q<d[s]; d[s]=np.where(k,q,d[s]); y_[s]=np.where(k,yy,y_[s])
    H=np.minimum(H,y_-.14-1.5*lay.sm(22,40,d)*0+lay.sm(15,60,d)*40)
hg=lambda x,y: float(lay.height(H,x,y))
# ------------------------------------------------------------------ the dead city: streets, broken towers, the arena, and the rift that runs through it with water at the bottom
RUIN=os.path.join(os.path.dirname(os.path.dirname(A[1])),'ruinX','RUIN.blend')
if os.path.exists(RUIN):
    from mathutils.bvhtree import BVHTree
    with bpy.data.libraries.load(RUIN) as (a_,b_): b_.objects=[n for n in a_.objects]
    place=Matrix.Translation((431,60,.0))@Matrix.Rotation(radians(90),4,'Z'); ro=[o for o in b_.objects if o and o.type=='MESH' and not any(k in o.name.lower() for k in ('smoke','dust','moon','sea'))]; v=[];f=[]
    for o in ro: o.hide_render=False; S.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in ro:
        w=o.matrix_world.copy(); o.parent=None; o.matrix_world=place@w; o.name='ruin_'+o.name; k=len(v); v+=[place@w@q.co for q in o.data.vertices]; f+=[[k+i for i in q.vertices] for q in o.data.polygons]
    bv=BVHTree.FromPolygons(v,f); nd=0
    for j in range(int((-170+lay.HALF)/lay.STEP),int((290+lay.HALF)/lay.STEP)+1):
        for i in range(int((215+lay.HALF)/lay.STEP),int((650+lay.HALF)/lay.STEP)+1):
            x,y=i*lay.STEP-lay.HALF,j*lay.STEP-lay.HALF; z=max((h[0].z for h in (bv.ray_cast(V((x+a,y+b,3.5)),V((0,0,-1)),60) for a,b in ((0,0),(2,2),(-2,2),(2,-2),(-2,-2))) if h[0] is not None),default=None)
            if z is not None: H[j,i]=min(H[j,i],z-1.4 if z<-1 else z-.5); nd+=1
    print('RUIN parts',len(ro),'ground under it',nd)
# ------------------------------------------------------------------ the ring road
pf=json.load(open(os.path.join(os.path.dirname(A[1]),'profile.json'))); OL=pf['outline']; n=len(RP); ds=RL/n; T=np.roll(RP,-1,0)-np.roll(RP,1,0); T/=np.hypot(*T.T)[:,None]; side=np.stack([T[:,1],-T[:,0]],1); s_=np.arange(n)*ds
stop={l:int(np.argmin(np.hypot(RP[:,0]-x,RP[:,1]-z))) for l,(x,z,_) in lay.STOPS.items()}; gap=lambda i: min(min((i-j)%n,(j-i)%n) for j in stop.values())*ds
OPEN=22.; prof=[(q[0],q[1],q[2]) for q in OL]; flat=[(q[0],min(q[1],.0) if abs(q[0])>=7.4 else q[1],q[2]) for q in OL]
v=[];f=[];mi=[];ms=sorted({q[2] for q in OL})
for i in range(n):
    P=flat if gap(i)<OPEN else prof
    v+=[(RP[i,0]+side[i,0]*q[0],RP[i,1]+side[i,1]*q[0],RY[i]+q[1]) for q in P]
m=len(OL)
for i in range(n):
    j=(i+1)%n
    for k in range(m): k2=(k+1)%m; f.append((i*m+k,i*m+k2,j*m+k2,j*m+k)); mi.append(ms.index(OL[k][2]))
mesh('ringroad',v,f,mi,ms)
v=[];f=[]
def strip(a,b,off,w,z=.012):
    L=np.linspace(a,b,max(2,int((b-a)/3)+1))
    for t0,t1 in zip(L,L[1:]):
        q=[]
        for t in (t0,t1):
            i=t/ds; i0=int(floor(i))%n; i1=(i0+1)%n; u=i-floor(i); p=RP[i0]*(1-u)+RP[i1]*u; sd=side[i0]*(1-u)+side[i1]*u; y=RY[i0]*(1-u)+RY[i1]*u; q.append([(p[0]+sd[0]*(off+s*w/2),p[1]+sd[1]*(off+s*w/2),y+z) for s in (-1,1)])
        k=len(v); v.extend([q[0][0],q[0][1],q[1][1],q[1][0]]); f.append((k,k+1,k+2,k+3))
for o,w in ((-7.12,.14),(-.13,.1),(.13,.1),(7.12,.14)): strip(0,RL,o,w)
for c in np.arange(0,RL-3,6):
    for o in (-3.62,3.62): strip(c,c+3,o,.12)
mesh('ringlines',v,f,[0]*len(f),['way_line'])
ang=lambda i: degrees(atan2(T[i,1],T[i,0]))-90
i=0
while i<n:
    g=hg(*RP[i]); y=RY[i]
    if y-max(g,lay.SEA)>2.6:
        put('hw_pier_sea' if g<lay.SEA-.5 else 'hw_pier',RP[i,0],RP[i,1],y,ang(i))
        if y-max(g,lay.SEA-2)>18.4: put('hw_pier',RP[i,0],RP[i,1],y-18.4,ang(i))
    i+=8
for k,i in enumerate(range(0,n,13)):
    if gap(i)>26: s=1 if k%2 else -1; put('hw_lamp',RP[i,0]+side[i,0]*7.75*s,RP[i,1]+side[i,1]*7.75*s,RY[i]+.3,ang(i)+(0 if s>0 else 180))
for l,j in stop.items():
    for d in (-1,1): i=(j+int(d*52/ds))%n; put('hw_gantry',*RP[i],RY[i],ang(i)+(0 if d<0 else 180)); i=(j+int(d*90/ds))%n; put('hw_exit_sign',RP[i,0]+side[i,0]*7.0*-d,RP[i,1]+side[i,1]*7.0*-d,RY[i]+.9,ang(i)+(0 if d<0 else 180))
w_=lay.lands(); dom=w_.argmax(2); gi=lambda x,y:(int(np.clip((y+lay.HALF)/lay.STEP,0,lay.N-1)),int(np.clip((x+lay.HALF)/lay.STEP,0,lay.N-1))); land=lambda x,y:'FDXR'[dom[gi(x,y)]]
prev=land(*RP[-1]); GATES=[]
for i in range(n):
    l=land(*RP[i])
    if l!=prev and gap(i)>70 and (not GATES or i-GATES[-1]>60): put('hw_gate',*RP[i],RY[i],ang(i)); GATES.append(i)
    prev=l
# ------------------------------------------------------------------ the stops: a square beside the road, a station entrance, bikes, a map
PV=dict(F='pave',D='pave_d',X='pave_x',R='pave_r'); SPOTS=[]
for l,(x,z,y) in lay.STOPS.items():
    j=stop[l]; a=ang(j); M=Matrix.Translation((x,z,y))@Matrix.Rotation(radians(a),4,'Z'); sg={'F':-1,'D':-1,'X':1,'R':1}[l]      # the side of the town
    sd=side[j]; out=dict(F=(-1,0),D=(0,-1),X=(1,0),R=(0,1))[l]; sg=1 if sd[0]*out[0]+sd[1]*out[1]>0 else -1
    def w(u,t): p=M@V((u*sg,t,0)); return p.x,p.y
    q=[w(7.3,-34),w(7.3,34),w(26 if l!='F' else 15.5,34),w(26 if l!='F' else 15.5,-34)]; q=q if sg<0 else q; k=[(p[0],p[1],y+.02) for p in q]; area=sum(k[i_][0]*k[(i_+1)%4][1]-k[(i_+1)%4][0]*k[i_][1] for i_ in range(4)); k=k if area>0 else k[::-1]; lo=[(p[0],p[1],y-2.5) for p in k]; mesh('stop_'+l,k+lo,[(0,1,2,3)]+[(i_,i_+4,(i_+1)%4+4,(i_+1)%4) for i_ in range(4)],[0]*5,[PV[l]])
    if l=='F': q=[w(-7.3,-34),w(-7.3,34),w(-20,34),w(-20,-34)]; k=[(p[0],p[1],y+.02) for p in q]; area=sum(k[i_][0]*k[(i_+1)%4][1]-k[(i_+1)%4][0]*k[i_][1] for i_ in range(4)); k=k if area>0 else k[::-1]; lo=[(p[0],p[1],y-2.5) for p in k]; mesh('stop2_'+l,k+lo,[(0,1,2,3)]+[(i_,i_+4,(i_+1)%4+4,(i_+1)%4) for i_ in range(4)],[0]*5,[PV[l]])
    u0=11.5 if l=='F' else 15.5; f_=a+(90 if sg>0 else -90)      # the front looks to the road
    p=w(u0,-22); put('sub_lift',p[0],p[1],y+.02,a+(-90 if sg>0 else 90)); yw=round((180-(a+(-90 if sg>0 else 90)))%360); SPOTS.append(dict(k='sub',l=l,a=yw,p=[round(p[0],1),round(y,2),round(p[1],1)]))
    p=w(u0,-15); put('st_map',p[0],p[1],y+.02,a+(-90 if sg>0 else 90)); SPOTS.append(dict(k='map',l=l,a=yw,p=[round(p[0],1),round(y,2),round(p[1],1)]))
    for t in (14,17.4,20.8): p=w(u0-1.5,t); put('bike_stand',p[0],p[1],y+.02,a+(-90 if sg>0 else 90))
    p=w(u0-1.5,17); SPOTS.append(dict(k='bike',l=l,a=yw,p=[round(p[0],1),round(y,2),round(p[1],1)]))
    p=w(10.5,28); put('st_stop_bus',p[0],p[1],y+.02,a+(-90 if sg>0 else 90)); SPOTS.append(dict(k='bus',l=l,a=yw,p=[round(p[0],1),round(y,2),round(p[1],1)]))
    for t in (-30,-8,8,32): p=w(9.2,t); put('st_lamp',p[0],p[1],y+.02,a+(0 if sg<0 else 180))
# ------------------------------------------------------------------ the causeway from the old town to the citadel: twelve arches
y0=-280.; y1=-131.; top=-2.78; nA=12; L=(y1-y0)/nA; w=4.6; v=[];f=[];mi=[]; rise=lambda y: top+2.3*(1-((y-(y0+y1)/2)/((y1-y0)/2))**2)
for k in range(nA):
    a=y0+k*L; seg=14; r=L*.5-1.1; C=[]
    for j in range(seg+1):
        t=pi*j/seg; yy=a+L/2-cos(t)*r; zz=-6.5+sin(t)*min(r,rise(yy)+6.5-.9) ; C.append((yy,zz))
    out=[(a,-8)]+[(a+1.1,-8)]+C+[(a+L-1.1,-8),(a+L,-8)]
    for sx in (-1,1):
        b=len(v); v+=[(sx*w,yy,zz) for yy,zz in out]+[(sx*w,yy,rise(yy)) for yy,zz in out]; m_=len(out)
        for j in range(m_-1):
            q=(b+j,b+j+1,b+m_+j+1,b+m_+j); f.append(q if sx>0 else q[::-1]); mi.append(0)
    b=len(v); v+=[(-w,yy,zz) for yy,zz in out]+[(w,yy,zz) for yy,zz in out]
    for j in range(len(out)-1): f.append((b+j,b+j+1,b+len(out)+j+1,b+len(out)+j)[::-1]); mi.append(1)
NS_=40
for k in range(NS_):
    a,b_=(y0+(y1-y0)*q/NS_ for q in (k,k+1)); b=len(v); v+=[(-w,a,rise(a)),(w,a,rise(a)),(w,b_,rise(b_)),(-w,b_,rise(b_))]; f.append((b,b+1,b+2,b+3)); mi.append(2)
    for sx in (-1,1):
        for (x0,x1,h0,h1,m_) in ((w-.42,w+.06,0,.95,3),(w-.52,w+.16,.95,1.15,3)):
            xs=sorted((sx*x0,sx*x1)); b=len(v); v+=[(x,y,rise(y)+h) for h in (h0,h1) for x,y in ((xs[0],a),(xs[1],a),(xs[1],b_),(xs[0],b_))]; f+=[(b+4,b+5,b+6,b+7),(b+1,b+2,b+6,b+5),(b+3,b,b+4,b+7)]; mi+=[m_]*3
mesh('causeway',v,f,mi,['stone','stone2','pave_d','rail'])
def lantern(x,y,z):
    for (r,a,b,m_) in ((.10,0,1.5,'iron'),(.34,1.5,1.62,'way_gold'),(.26,1.62,2.32,'glow_warm'),(.38,2.32,2.44,'way_gold'),(.16,2.44,2.74,'way_gold')): box('lan',x-r,x+r,y-r,y+r,z+a,z+b,m_)
for k in range(nA+1):
    y=y0+k*L
    for sx in (-1,1): box('post',sx*w-.45,sx*w+.45,y-.45,y+.45,rise(y)-.2,rise(y)+1.9,'rail'); lantern(sx*w,y,rise(y)+1.9) if k%2==0 else None
# ------------------------------------------------------------------ the lift to the sky islands
for i,(z_,yy) in enumerate(((470,7.0),(520,22),(560,40))): put('lift_mast',0,z_,yy-4 if i else yy-2,0,1)
q=bpy.data.curves.new('rope','CURVE')
for sx in (-3.1,3.1): v=[];f=[]; P=[(sx,474,10.85),(sx,520,36),(sx,560,54),(sx,589,59.15)]; [v.extend([(x-.04,y,z),(x+.04,y,z),(x,y,z+.06)]) for x,y,z in P]; [f.extend([(k*3+a,k*3+(a+1)%3,k*3+3+(a+1)%3,k*3+3+a) for a in range(3)]) for k in range(3)]; mesh('cable',v,f,[0]*len(f),['way_steel'])
put('lift_gondola',3.1,530,35.6,90); SPOTS.append(dict(k='lift',l='R',a=180,p=[-3.1,7.1,478])); SPOTS.append(dict(k='lift',l='R',a=0,p=[0,55.4,588.5]))
box('landing',-7,7,581,590.6,53.6,55.36,'marble'); box('landing',-7.2,7.2,580.8,590.8,54.6,54.9,'way_gold'); [box('lrail',x-.06,x+.06,581,590,55.36,56.4,'rail') for x in (-6.9,6.9)]; [box('lrail2',a_,b_,581,581.12,55.36,56.4,'rail') for a_,b_ in ((-6.9,-4.6),(-1.6,1.6),(4.6,6.9))]; [(box('ltower',x-.3,x+.3,583.4,584,55.36,60.4,'marble'),) for x in (-5.4,5.4)]; box('lbeam',-5.7,5.7,583.3,584.1,60.1,60.7,'way_gold')
# ------------------------------------------------------------------ nature
AR=dict(F=(-112,112,-130,200),D=(-142,142,-50,119),X=(-152,152,-118,222),L=(-80,96,-16,232),P=(-74,76,-14,124),R=(-96,96,-18,182))
def free(x,y,pad=0):
    for l,(a,b,c,d) in AR.items():
        if l=='R': continue
        ax,_,az,t=lay.AREAS[l]; c_,s_2=cos(radians(t)),sin(radians(t)); u=(x-ax)*c_-(y-az)*s_2; v_=(x-ax)*s_2+(y-az)*c_
        if a-pad<u<b+pad and c-pad<v_<d+pad: return False
    return True
def down(x,y,r=6): gx,gy=hg(x+r,y)-hg(x-r,y),hg(x,y+r)-hg(x,y-r); n=hypot(gx,gy); return (-gx/n,-gy/n,n/(2*r)) if n>1e-6 else (0,-1,0)
PL=[]; free0=free
def free(x,y,pad=0): return free0(x,y,pad) and not any(hypot(x-a,y-b)<r+min(pad,9) for a,b,r in PL)
def road_d(x,y): return float(np.min(np.hypot(RP[:,0]-x,RP[:,1]-y)))
def slope(x,y): return hypot(hg(x+3,y)-hg(x-3,y),hg(x,y+3)-hg(x,y-3))/6
# ------------------------------------------------------------------ places on the way: villages with a mill, harbours, rings for a duel, the old station, the hall of the four
GX,GY=np.meshgrid(*[np.linspace(-lay.HALF,lay.HALF,lay.N)]*2)
def level(x,y,r,z,soft):
    global H
    d=np.hypot(GX-x,GY-y); k=1-lay.sm(r,r+soft,d); H=H*(1-k)+z*k
def rough(x,y,r): q=[hg(x+r*t*cos(a*pi/5),y+r*t*sin(a*pi/5)) for t in (.5,1) for a in range(10)]+[hg(x,y)]; return float(np.std(q)),float(np.mean(q)),min(q)
def front(dx,dy): return degrees(atan2(dx,-dy))
def spot(n,ok,score,sep=150,tries=5200,box_=(-880,940,-800,980)):
    L=[]
    for _ in range(tries):
        x,y=R.uniform(box_[0],box_[1]),R.uniform(box_[2],box_[3])
        if hg(x,y)>-7 and ok(x,y): L.append((score(x,y),x,y))
    got=[]
    for v_,x,y in sorted(L,key=lambda q:-q[0]):
        if all(hypot(x-a,y-b)>sep for a,b in got) and free(x,y,9): got.append((x,y))
        if len(got)>=n: break
    return got
def mill(k,x,y,a,s=1):
    g=min(hg(x+3*i,y+3*j) for i in (-1,0,1) for j in (-1,0,1)); put('bt_'+k,x,y,g+.3,a,s); ax=AXLE['bt_'+k]; q=Matrix.Rotation(radians(a),4,'Z')@V(ax); put('blades_bt_'+k,x+q.x*s,y+q.y*s,g+.3+ax[2]*s,a,s); PL.append((x,y,9))
def folk(x,y,z,a,n): 
    k='folk_%02d'%n; c=K.get(k) or bpy.data.collections.new(k); K[k]=c; put(k,x,y,z,a)
if 'bt_house_a' in K:
    LOG=[]; BT=lambda k,x,y,z=0,a=0,s=1,r=0: (put('bt_'+k,x,y,z,a,s),PL.append((x,y,r)) if r else None)
    # villages
    for l,num in (('D',3),('F',2),('R',2)):
        for (x,y) in spot(num,lambda x,y: land(x,y)==l and 52<road_d(x,y)<190 and free(x,y,44) and hypot(x,y)>260 and hg(x,y)>.5,lambda x,y: -rough(x,y,26)[0]*1.5-abs(hg(x,y)-12)*.12-road_d(x,y)*.01,230,2600):
            _,z,_=rough(x,y,22); level(x,y,27,z,22); dx,dy,_=down(x,y,40); a0=atan2(dy,dx); LOG.append(('village',l,round(x),round(y),round(z,1))); PL.append((x,y,33))
            hs=['house_a','house_b','house_c','house_b'] if l=='D' else ['house_b','house_c','house_b'] if l=='F' else ['house_c','house_b','house_c']
            for i,h_ in enumerate(hs): t=a0+radians((72,136,206,282)[i]); d=R.uniform(15,17.5); px,py=x+cos(t)*d,y+sin(t)*d; put('bt_'+h_,px,py,z,front(-cos(t),-sin(t))+R.uniform(-14,14))
            v=[(x+cos(2*pi*i/40)*q,y+sin(2*pi*i/40)*q,z+b) for q,b in ((1.5,.06),(7.6,.06),(7.9,-.3)) for i in range(40)]; f=[(q*40+i,(q+1)*40+i,(q+1)*40+(i+1)%40,q*40+(i+1)%40) for q in (0,1) for i in range(40)]; mesh('square_'+l,v,f,[0]*len(f),['pave_d' if l!='R' else 'pave'])
            for t in [a0+radians(q) for q in (72,136,206,282)[:len(hs)]]+[a0]:      # a path to every door and one out of the gate
                L_=[7.2+i*(4.6 if t!=a0 else 17.4)/4 for i in range(5)]; W_=1.05 if t!=a0 else 1.6; n0,n1=-sin(t),cos(t); v=[(x+cos(t)*q+n0*W_*s_3+n0*sin(q*.9)*.18,y+sin(t)*q+n1*W_*s_3+n1*sin(q*.9)*.18,z+.05) for q in L_ for s_3 in (-1,1)]; f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(4)]; mesh('path_'+l,v,f,[0]*len(f),['pave_d' if l!='R' else 'pave'])
            put('bt_well',x,y,z,degrees(a0)); t=a0+radians(28); put('bt_crates',x+cos(t)*13,y+sin(t)*13,z,front(-cos(t),-sin(t))); t=a0-radians(22); put('bt_milestone',x+cos(t)*19,y+sin(t)*19,z,front(cos(t),sin(t)))
            nx,ny=-sin(a0),cos(a0)
            for i in range(-3,4): px,py=x+cos(a0)*25+nx*i*6,y+sin(a0)*25+ny*i*6; (put('bt_gate' if i==0 else 'bt_wall',px,py,min(hg(px-nx*2,py-ny*2),hg(px,py),hg(px+nx*2,py+ny*2))+.05,degrees(a0)+90))
            for i,(t,d) in enumerate(((.5,5),(2.6,4.5),(4.4,8))): folk(x+cos(t)*d,y+sin(t)*d,z,R.uniform(0,360),(1,6,9)[i])
            for _ in range(7): t=R.uniform(0,6.28); d=R.uniform(21,26); px,py=x+cos(t)*d,y+sin(t)*d; (put(R.choice(dict(F=['tree_round_a','tree_round_b'],D=['tree_olive_a','tree_olive_b','tree_cypress_a'],R=['tree_round_a','tree_sky_b'])[l]),px,py,hg(px,py)-.1,R.uniform(0,360),R.uniform(.85,1.15)) if cos(t-a0)<.3 else None)
            best=max(((hg(x+cos(t)*d,y+sin(t)*d)-d*.05,x+cos(t)*d,y+sin(t)*d) for t in np.linspace(0,6.28,40) for d in (46,58,72,88) if road_d(x+cos(t)*d,y+sin(t)*d)>32 and free(x+cos(t)*d,y+sin(t)*d,10)),default=None)
            if best and l=='D': mill('mill_b',best[1],best[2],front(x-best[1],y-best[2])+20)
    # wind towers on the ridges of the west and north
    for (x,y) in spot(9,lambda x,y: land(x,y) in 'FR' and hg(x,y)>15 and road_d(x,y)>38 and free(x,y,18) and y>-420 and abs(x)>150 and down(x,y,5)[2]<.5,lambda x,y: hg(x,y)*.06+(1 if x<-120 else 0)-abs(hypot(x+300,y-330))*.006,44,6000): mill('mill_a',x,y,-118); LOG.append(('wind',round(x),round(y),round(hg(x,y))))
    SEA_=lambda x,y,r: sum(hg(x+cos(t)*r,y+sin(t)*r)<-7 for t in np.linspace(0,6.28,17)[:16])
    # lighthouses
    for (x,y) in spot(3,lambda x,y: .5<hg(x,y)<16 and road_d(x,y)>40 and free(x,y,26) and SEA_(x,y,46)>=6,lambda x,y: SEA_(x,y,46)+SEA_(x,y,120)+.1*hg(x,y),420,6000):
        g=hg(x,y); level(x,y,8,g,12); dx,dy,_=down(x,y,30); BT('light',x,y,g,front(-dx,-dy),1,12); LOG.append(('light',round(x),round(y),round(g,1)))
    # harbours: the quay just over the water, boats, a jetty, a house
    def shore(x,y,lo,hi): dx,dy,_=down(x,y,10); return lo<hg(x,y)<hi and hg(x+dx*16,y+dy*16)<-7.5 and hg(x-dx*18,y-dy*18)<4
    for (x,y) in spot(3,lambda x,y: road_d(x,y)>34 and free(x,y,26) and shore(x,y,-4.6,-3.2),lambda x,y: -rough(x-down(x,y,10)[0]*16,y-down(x,y,10)[1]*16,12)[0]-.004*hypot(x,y),330,9000):
        dx,dy,_=down(x,y,12); nx,ny=-dy,dx; level(x-dx*9,y-dy*9,15,-3.05,16); level(x+dx*12,y+dy*12,7,-8.5,9); a=front(dx,dy); z=-2.95; w2=lambda u,t: (x+nx*u+dx*t,y+ny*u+dy*t)
        BT('harbour',x-dx*1,y-dy*1,z,a,1,30); q=w2(18.5,1); put('bt_jetty',*q,-3.0,a+180); q=w2(-16,-11); put('bt_house_c',*q,z,a); q=w2(14,-12); put('bt_house_b',*q,z,a); q=w2(3,-13); put('bt_crates',*q,z,a); LOG.append(('harbour',round(x),round(y)))
        for u,t,b in ((15.2,4,8),(21.6,6.5,-12),(-15.5,7,80)): q=w2(u,t); put('bt_boat',*q,-3.72,a+b)
        for u,t,n_ in ((-5,-7.5,1),(6,-8.5,9),(8,-9.3,6)): q=w2(u,t); folk(*q,z,R.uniform(0,360),n_)
    # jetties alone on a shore, each with a boat
    for (x,y) in spot(9,lambda x,y: road_d(x,y)>26 and free(x,y,14) and shore(x,y,-4.1,-3.3),lambda x,y: R.random(),120,7000):
        dx,dy,_=down(x,y,10); a=front(dx,dy)+180; put('bt_jetty',x+dx*3,y+dy*3,-3.0,a); put('bt_boat',x+dx*5-dy*3.4,y+dy*5+dx*3.4,-3.72,a+6); PL.append((x,y,9))
    # rings for a duel, paved round the edge
    for (x,y) in [q for l in 'FDXR' for q in spot(1,lambda x,y: land(x,y)==l and road_d(x,y)>36 and free(x,y,26) and hg(x,y)>-.5,lambda x,y: -rough(x,y,18)[0]*1.6-abs(hypot(x,y)-(330 if l!='X' else 800))*.008,200,2600)]:
        _,z,_=rough(x,y,15); level(x,y,15,z,14); d=np.hypot(GX-x,GY-y); H=np.where(d<13.5,np.minimum(H,z-.75*(1-lay.sm(9.4,13.5,d))-.02),H); put('bt_ring',x,y,z+.02,R.uniform(0,360)); PL.append((x,y,20)); LOG.append(('ring',land(x,y),round(x),round(y),round(z,1)))
        v=[];f=[]; m_=48
        for r_,zz in ((9.45,z+.015),(14.2,z+.03),(14.5,z-.5)): v+=[(x+cos(2*pi*i/m_)*r_,y+sin(2*pi*i/m_)*r_,zz) for i in range(m_)]
        for q in (0,1): f+=[(q*m_+i,(q+1)*m_+i,(q+1)*m_+(i+1)%m_,q*m_+(i+1)%m_) for i in range(m_)]
        mesh('ringedge',v,f,[0]*len(f),['pave_d'])
        for t in (.6,2.2,3.9): folk(x+cos(t)*11.5,y+sin(t)*11.5,z+.03,degrees(t)+90,(0,2,9)[int(t)%3])
    # the hall of the four, over the lagoon
    for (x,y) in spot(1,lambda x,y: 236<hypot(x,y)<400 and y>40 and road_d(x,y)>34 and free(x,y,26) and 3<hg(x,y)<40,lambda x,y: -rough(x,y,13)[0]-hypot(x,y)*.01+hg(x,y)*.04,100,4000): _,z,_=rough(x,y,10); level(x,y,12,z,16); BT('hall',x,y,z+.1,front(-x,-y),1.25,17); LOG.append(('hall',round(x),round(y),round(z,1)))
    # the station nobody uses any more
    for (x,y) in spot(1,lambda x,y: land(x,y)=='X' and 34<road_d(x,y)<110 and free(x,y,30) and not(200<x<660 and -190<y<310) and hg(x,y)>-.5,lambda x,y: -rough(x,y,18)[0]-road_d(x,y)*.01,100,5000): _,z,_=rough(x,y,15); level(x,y,18,z,16); i=int(np.argmin(np.hypot(RP[:,0]-x,RP[:,1]-y))); BT('station',x,y,z,front(RP[i,0]-x,RP[i,1]-y),1,20); BT('shelter',x+15,y+3,z,20); LOG.append(('station',round(x),round(y)))
    # the broken bridge over a gully
    def gully(x,y,t): c,s_2=cos(t),sin(t); e=[hg(x+c*q,y+s_2*q) for q in (-17,-7,0,7,17)]; return min(e[0],e[4])-max(e[1:4]),abs(e[0]-e[4]),max(e[1:4])
    best=max(((gully(x,y,t)[0]-gully(x,y,t)[1],x,y,t) for x,y in ((R.uniform(-800,900),R.uniform(-780,960)) for _ in range(9000)) if hg(x,y)>-6 and road_d(x,y)>38 and free(x,y,24) for t in (0,.5,1.05,1.57,2.1,2.6)),default=None)
    if best: _,x,y,t=best; z=min(hg(x+cos(t)*16,y+sin(t)*16),hg(x-cos(t)*16,y-sin(t)*16))-7.0; BT('bridge_old',x,y,z,degrees(t),1,17); LOG.append(('bridge',round(x),round(y),round(best[0],1)))
    # masts on summits, platforms with a view
    for (x,y) in spot(4,lambda x,y: hg(x,y)>16 and road_d(x,y)>34 and free(x,y,14) and down(x,y,5)[2]<.45,lambda x,y: hg(x,y)+(8 if land(x,y)=='X' else 0),260,5000): BT('antenna',x,y,hg(x,y)-.1,R.uniform(0,360),1,8)
    for (x,y) in spot(7,lambda x,y: 7<hg(x,y)<40 and road_d(x,y)>24 and free(x,y,12) and down(x,y,4)[2]<.42 and hg(x+down(x,y,14)[0]*26,y+down(x,y,14)[1]*26)<hg(x,y)-7 and SEA_(x,y,110)>=3,lambda x,y: hg(x,y)*.1+SEA_(x,y,110),170,7000): dx,dy,_=down(x,y,14); g=hg(x,y); level(x,y,4,g,7); BT('lookout',x,y,g+.15,front(dx,dy)+180,1,8); LOG.append(('view',round(x),round(y),round(g)))
    print('PLACES',LOG)
KINDS=dict(F=[('tree_plane_a',3),('tree_plane_b',3),('tree_plane_c',3),('tree_round_a',2),('tree_round_b',2)],D=[('tree_cypress_a',4),('tree_cypress_b',3),('tree_olive_a',4),('tree_olive_b',4),('tree_pine_a',1),('tree_pine_b',1),('tree_pine_c',1)],X=[('tree_dead_a',4),('tree_dead_b',4),('tree_dead_c',4),('tree_nite_a',2),('tree_nite_b',2)],R=[('tree_sky_a',2),('tree_sky_b',2),('tree_sky_c',1),('tree_round_a',3),('tree_round_b',3),('tree_plane_b',2),('tree_gold',1)])
BUSH=dict(F=['bush_d_a','bush_d_b','bush_d_c'],D=['bush_d_a','bush_d_b','bush_d_c'],X=['bush_x_a','bush_x_b','bush_x_c'],R=['bush_r_a','bush_r_b','bush_d_a']); ROCK=dict(F='rock_r',D='rock_d',X='rock_x',R='rock_r')
rocks=lambda l: [k for k in K if k.startswith(ROCK[l]) and not k.endswith('_far')] or [k for k in K if k.startswith('rock_') and not k.endswith('_far')]
TREES=[]; nt=0
for _ in range(34000):
    x,y=R.uniform(-900,900),R.uniform(-820,980); g=hg(x,y)
    if g<-1.6 or not free(x,y,7): continue
    l=land(x,y); dn=float(lay.fbm(x,y,.012,3,31)); sl=slope(x,y); rd=road_d(x,y)
    if rd<15 or sl>.62: continue
    lim=dict(F=.52,D=.56,X=.64,R=.50)[l]
    if dn<lim-.02 and R.random()>.035: continue
    if 222<x<640 and -172<y<292 and R.random()>.12: continue
    if any(hypot(x-a,y-b)<(3.6 if l=='D' else 5.2) for a,b in TREES[-900:]): continue
    ks=KINDS[l]; k=R.choices([q[0] for q in ks],[q[1] for q in ks])[0]; put(k,x,y,g-.12,R.uniform(0,360),R.uniform(.82,1.28)); TREES.append((x,y)); nt+=1
    if R.random()<.35: a=R.uniform(0,6.28); put(R.choice(BUSH[l]),x+cos(a)*2.6,y+sin(a)*2.6,hg(x+cos(a)*2.6,y+sin(a)*2.6)-.06,R.uniform(0,360),R.uniform(.8,1.3))
    if nt>2300: break
nr=0
for _ in range(5000):
    x,y=R.uniform(-900,960),R.uniform(-820,1000); g=hg(x,y)
    if not -5.6<g or not free(x,y,8) or road_d(x,y)<14: continue
    l=land(x,y); shore=abs(g+3.6)<1.6; sl=slope(x,y)
    if not(shore and R.random()<.5 or sl>.55 and R.random()<.45 or R.random()<.015): continue
    q=R.uniform(.7,1.9) if not shore else R.uniform(.6,1.5); put(R.choice(rocks(l)),x,y,g-.25-min(sl,1.1)*1.7*q,R.uniform(0,360),q); nr+=1
    if nr>620: break
nc=0
# rock on the steep sides: walls that look downhill, as high as the slope, with fallen stones at the foot; broken summits; islets in the sea
CL=[]; KM=lambda l: dict(F='f',D='d',X='x',R='r')[l]
CAND=[]
for _ in range(26000):
    x,y=R.uniform(-900,960),R.uniform(-820,1000); dx,dy,sl=down(x,y)
    if sl>.78: CAND.append((-sl*R.uniform(.8,1.2),x,y,dx,dy))
for _,x,y,dx,dy in sorted(CAND):
    l=land(x,y); rise=hg(x-dx*10,y-dy*10)-hg(x+dx*6,y+dy*6); s=min(1.3,max(.42,rise/15))*R.uniform(.88,1.1); rd=road_d(x,y); fx,fy=x+dx*5*s,y+dy*5*s
    if hg(fx,fy)<-7 or rd<20+13*s or not free(x,y,16) or any(hypot(x-a,y-b)<13.5*max(s,t)+4 for a,b,t in CL): continue
    put('mt_%s_wall_%s'%(KM(l),R.choice('ab')),x,y,hg(fx,fy)-1.2,degrees(atan2(dx,-dy))+R.uniform(-9,9),s); CL.append((x,y,s)); nc+=1
    if R.random()<.5: q=7.5*s; put('mt_%s_scree'%KM(l),x+dx*q,y+dy*q,hg(x+dx*q,y+dy*q)-.5-.5*s,degrees(atan2(dx,-dy))+R.uniform(-20,20),R.uniform(.6,1)*s)
    if nc>=300: break
np_=0
for i in range(2,H.shape[0]-2,3):
    for j in range(2,H.shape[1]-2,3):
        h=H[i,j]; x,y=j*lay.STEP-lay.HALF,i*lay.STEP-lay.HALF; r=max(2,int(26/lay.STEP)); W_=H[max(0,i-r):i+r+1,max(0,j-r):j+r+1]
        if h>34 and h>=W_.max()-.4 and road_d(x,y)>46 and free(x,y,24) and not any(hypot(x-a,y-b)<34 for a,b,t in CL): s=R.uniform(.55,1.0); put('mt_%s_peak'%KM(land(x,y)),x,y,h-6.5*s,R.uniform(0,360),s); CL.append((x,y,s*1.3)); np_+=1
ni=0
for _ in range(4000):
    x,y=R.uniform(-980,1020),R.uniform(-880,620)
    if hg(x,y)>-9 or road_d(x,y)<60 or not free(x,y,70) or any(hypot(x-a,y-b)<70 for a,b,t in CL): continue
    s=R.uniform(.35,.95); k='mt_%s_peak'%KM(land(x,y)); put(k,x,y,-4-7*s,R.uniform(0,360),s); CL.append((x,y,1)); ni+=1
    for _ in range(R.randint(1,3)): t=R.uniform(0,6.28); put(R.choice(rocks(land(x,y))),x+cos(t)*19*s,y+sin(t)*19*s,-5.2,R.uniform(0,360),R.uniform(1,2.4))
    if ni>=22: break
print('ROCK walls',nc,'summits',np_,'islets',ni)
# islands in the sky round the great one, and clouds
for k,x,y,z,a,s in (('isle_l',-190,690,62,20,1),('isle_m',176,640,50,130,1.1),('isle_m',-120,560,38,250,.9),('isle_l',230,820,84,200,1.05),('isle_m',-260,850,96,75,1.3),('isle_s',96,548,44,10,1),('isle_s',-60,505,30,160,.9),('isle_s',60,905,70,90,1.3),('isle_m',0,955,92,310,1.2),('isle_s',330,700,66,45,1.2),('isle_s',-340,720,58,200,1.2),('isle_s',140,500,26,60,.8)):
    put(k,x,y,z,a,s)
    for j in range({'isle_l':13,'isle_m':7,'isle_s':3}[k]):
        r={'isle_l':27,'isle_m':15,'isle_s':6.2}[k]*s*sqrt(R.random())*.82; t=R.uniform(0,6.28); put(R.choice(['tree_sky_a','tree_sky_b','tree_sky_c','tree_gold','tree_round_a']),x+cos(t)*r,y+sin(t)*r,z-.05,R.uniform(0,360),R.uniform(.8,1.3)); t+=.5; put(R.choice(BUSH['R']),x+cos(t)*r,y+sin(t)*r,z-.03,R.uniform(0,360),1.1)
dress(); print('PUT',sum(N.values()),{k:v for k,v in sorted(N.items())}); print('SPOTS',len(SPOTS),'gates',len(GATES),'trees',nt,'rocks',nr,'cliffs',nc)
bpy.ops.wm.save_as_mainfile(filepath=A[3])
# ------------------------------------------------------------------ the ground for Unity: heights and how much of each land
side_=lay.N; h=np.clip(np.round((H+20)*200),0,65535).astype('<u2'); ww=np.round(w_*255).astype('u1'); J=json.dumps(dict(n=side_,step=lay.STEP,half=lay.HALF,sea=lay.SEA,areas=lay.AREAS,spots=SPOTS,stops=lay.STOPS,ring=[[round(float(a),2) for a in (p[0],y,p[1])] for p,y in zip(RP[::2],RY[::2])],ringstep=2*ds,gates=[int(i//2) for i in GATES])).encode(); J+=b' '*((-len(J))%4)
open(A[4],'wb').write(gzip.compress(struct.pack('<4sI',b'MYG1',len(J))+J+h.tobytes()+(b'\0'*((-h.nbytes)%4))+ww.tobytes(),6)); print('GROUND',os.path.getsize(A[4])//1000,'kB, highest',round(float(H.max())),'road',round(float(RY.min()),1),'..',round(float(RY.max()),1))
