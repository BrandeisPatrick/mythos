"""Detailed assets for the four factions. Everything here has its final colour. -- sheet F|D|X|R pct"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from world import *
from math import degrees,hypot
def C_(*a,**k): m=cel(*a,**k); m['t']=1; return m
def G_(*a): m=glow(*a); m['t']=1; return m
IKF='#0c2a33'; IKD='#1c0f12'; IKX='#060304'; IKR='#234a8c'
def emp(n='e',loc=(0,0,0),par=None): e=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(e); e.location=loc; e.parent=par; return e
def own(par,obs,w=0,ic=IKF):
    for o in (obs if isinstance(obs,(list,tuple)) else [obs]):
        if w: ink(o,w,ic)
        o.parent=par
    return obs
def many(name,parts,mat):
    """One mesh out of many boxes: parts = [(centre, size, rotation matrix or None)]."""
    v=[];f=[]
    for c,s,R in parts:
        b=len(v)
        for a in (-1,1):
            for e in (-1,1):
                for d in (-1,1): p=V((a*s[0]/2,e*s[1]/2,d*s[2]/2)); v.append(V(c)+((R@p) if R else p))
        f+=[tuple(b+i for i in q) for q in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4))]
    return mesh(name,v,f,mat,False)
RY=lambda a:Matrix.Rotation(a,3,'Y'); RZ=lambda a:Matrix.Rotation(a,3,'Z')
def around(R,n,size,a0=0,a1=360,y=0,skip=None,off=0):
    """Boxes standing round a ring in the xz plane, long side pointing outwards (z of the box)."""
    L=[]
    for i in range(n):
        a=radians(a0+(a1-a0)*(i+off)/(n if abs(a1-a0)>=359 else max(1,n-1)))
        if skip and skip(degrees(a)%360,i): continue
        L.append(((R*cos(a),y,R*sin(a)),size,RY(pi/2-a)))
    return L
def gear(name,R,r,n,t,mat,hole=None,tooth=.10):
    """A toothed wheel in the xz plane."""
    P=[]
    for i in range(n):
        for k,q in ((-.30,r),(-.16,R),(.16,R),(.30,r)): a=2*pi*(i+k)/n; P.append((q*cos(a),q*sin(a)))
    h=hole or r*.45; m=len(P); v=[];f=[]
    for y in (-t/2,t/2): v+=[(x,y,z) for x,z in P]+[(h*cos(2*pi*i/m),y,h*sin(2*pi*i/m)) for i in range(m)]
    for i in range(m): j=(i+1)%m; f+=[(i,j,m+j,m+i),(2*m+j,2*m+i,3*m+i,3*m+j),(j,i,2*m+i,2*m+j),(m+i,m+j,3*m+j,3*m+i)]
    return mesh(name,v,f,mat,False)
def text(s,size,mat,depth=.03,at=(0,0,0)):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=depth/2; cu.bevel_depth=size*.02; cu.offset=size*.018; o=bpy.data.objects.new('num',cu); bpy.context.scene.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); q=bpy.data.objects.new('num',me); bpy.context.scene.collection.objects.link(q); me.materials.clear(); me.materials.append(mat); me.transform(Matrix.Rotation(radians(90),4,'X')); q.location=at; return q
def plate(name,pts,y,t,mat,bev=.012):
    """A flat shape in the xz plane with thickness."""
    n=len(pts); o=mesh(name,[(x,y-t/2,z) for x,z in pts]+[(x,y+t/2,z) for x,z in pts],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],mat,False)
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=1; m.limit_method='ANGLE'
    return o
# =====================================================================  FREEDOM
def matF():
    return dict(w=C_('kf_w','#ffffff','#cfe1e6','#7f9fab',spec='#ffffff'),g=C_('kf_g','#e3edf0','#aac3cb','#5f7f8b'),d=C_('kf_d','#3c5763','#213a45','#0e1d25',spec='#9fe8d6'),k=C_('kf_k','#1f333d','#132129','#080f14'),m=G_('kf_m','#35efbc',1.25),ms=C_('kf_ms','#35efbc','#169f83','#0a5a50'),l=G_('kf_l','#d4ff3a',1.25),off=C_('kf_off','#5f7f8b','#3f5a66','#22363f'),st=C_('kf_s','#c9d6da','#8499a2','#43545d',spec='#ffffff'))
def clock(R=2.3,gap=17):
    """Freedom's ring: a clock built like a machine, open at the bottom. Returns parts to move."""
    M=matF(); root=emp('clock'); P=dict(root=root,seg=[],lit=[],num=[]); a0,a1=-90+gap,270-gap
    for i in range(12):   # twelve casing plates, one for each hour
        c=90-30*i; s=emp('seg',par=root); lo,hi=c-14.3,c+14.3
        if i==6:
            P['seg'].append(s); continue
        if i==5: lo=max(lo,a0)
        if i==7: lo,hi=c-14.3+0,min(hi,a1) if c>0 else -90-gap+0
        if i in(5,7): lo,hi=(a0,c+14.3) if i==5 else (c-14.3,-90-gap)
        own(s,ring('cs',R,.30,.24,lo,hi,mat=M['w'],n=300,bev=.22),.013); own(s,ring('cs2',R+.215,.10,.34,lo+1.2,hi-1.2,mat=M['d'],n=300),.010); own(s,ring('cs3',R-.03,.05,.262,lo+2,hi-2,mat=M['g'],n=300))
        mid=(lo+hi)/2
        for e in (lo+1.7,hi-1.7): a=radians(e); own(s,[many('clamp',[((R*cos(a),0,R*sin(a)),(.085,.31,.40),RY(pi/2-a))],M['d'])],.008)
        B=[]
        for e in (lo+3.4,hi-3.4):
            for r in (R-.10,R+.10): a=radians(e); q=lathe('bolt',[(0,-.02),(.026,-.02),(.026,.02),(0,.02)],0,360,M['st'],n=6); q.rotation_euler=(radians(90),0,0); q.location=(r*cos(a),-.125,r*sin(a)); own(s,q,.004)
        own(s,ring('ch',R-.185,.045,.30,lo+.6,hi-.6,mat=M['m'],n=300)); own(s,many('vent',around(R+.215,5,(.018,.36,.06),mid-3.2,mid+3.2),M['k']))
        own(s,plate('fin',[(x*cos(radians(c-90))-z*sin(radians(c-90)),x*sin(radians(c-90))+z*cos(radians(c-90))) for x,z in ((-.15,R+.26),(.15,R+.26),(.08,R+.46),(-.08,R+.46))],0,.16,M['w'] if i%3 else M['d']),.010)
        P['seg'].append(s)
    # minute marks: fine, engraved, every fifth longer
    sk=lambda d,i:abs((d-270+180)%360-180)<gap+1
    own(root,many('min',around(R+.02,60,(.014,.255,.055),0,360,skip=lambda d,i:sk(d,i) or i%5==0),M['k']))
    # the gear that turns inside
    g=emp('gearring',par=root); own(g,ring('gr',R-.315,.13,.13,a0-4,a1+4,mat=M['d'],n=260),.010); own(g,many('teeth',around(R-.405,76,(.072,.11,.085),0,360,skip=lambda d,i:abs((d-270+180)%360-180)<gap-3),M['d'])); own(g,many('tl',around(R-.315,38,(.03,.145,.05),0,360,skip=lambda d,i:abs((d-270+180)%360-180)<gap-3,off=.5),M['st'])); P['gear']=g
    # hour lamps and numbers
    for i in range(1,13):
        a=radians(90-30*i); r=R+.60; big=i in(8,12)
        if i==6: r=R+.02
        x,z=r*cos(a),r*sin(a); s=emp('hour',(x,0,z),par=root); q=.205 if big else .17
        d=lathe('hd',[(0,-.05),(q,-.05),(q+.02,-.02),(q+.02,.04),(0,.05)],0,360,M['w'],n=40); d.rotation_euler=(radians(90),0,0); own(s,d,.010); own(s,ring('hr',q-.035,.022,.03,mat=M['d'],n=50)).location=(0,-.055,0)
        o=text(str(i),.235 if big else .20,M['d'],.03,(0,-.07,0)); own(s,o)
        lit=emp('lit',par=s); hl=lathe('hl',[(0,0),(q-.03,0)],0,360,M['l'] if big else M['m'],n=40); hl.rotation_euler=(radians(90),0,0); hl.location=(0,-.064,0); own(lit,hl); o=text(str(i),.235 if big else .20,M['k'],.03,(0,-.085,0)); own(lit,o); h=ring('hh',q+.055,.022,.03,mat=M['l'] if big else M['m'],n=50); own(lit,h)
        if i!=6: own(s,many('stalk',[((-.27*cos(a),0,-.27*sin(a)),(.05,.07,.16),RY(pi/2-a))],M['d']),.006)
        P['lit'].append(lit); P['num'].append(s)
    # skeleton hand, hub and two small wheels
    h=emp('hand',par=root); L=R-.30
    own(h,plate('hf',[(-.09,.20),(-.055,L-.55),(-.13,L-.42),(0,L),(.13,L-.42),(.055,L-.55),(.09,.20)],-.20,.05,M['w']),.011); own(h,plate('hc',[(-.03,.34),(-.016,L-.62),(.016,L-.62),(.03,.34)],-.235,.03,M['m'],0)); own(h,plate('ht',[(-.06,L-.40),(0,L-.10),(.06,L-.40)],-.235,.03,M['l'],0)); own(h,plate('cw',[(-.07,-.16),(-.15,-.52),(0,-.66),(.15,-.52),(.07,-.16)],-.20,.05,M['d']),.010)
    b=lathe('hub',[(0,-.11),(.10,-.11),(.20,-.06),(.25,-.02),(.25,.05),(0,.05)],0,360,M['w'],n=40); b.rotation_euler=(radians(90),0,0); b.location=(0,-.20,0); own(h,b,.011); own(h,ring('hb2',.135,.03,.03,mat=M['m'],n=40)).location=(0,-.305,0); P['hand']=h
    W=[]
    for x,z,r,n in ((.52,-.24,.30,20),(-.46,-.34,.24,16),(.10,.02,.36,26)): w=gear('cog',r,r*.84,n,.07,M['st'] if n!=26 else M['d'],r*.5); w.location=(x,.02+.03*(n%3),z); own(root,w,.008); W.append(w)
    P['cogs']=W; return P
def pad(R=4.2):
    """Landing pad: plates with seams, light strips, arrows, rail lamps."""
    M=matF(); e=emp('pad'); fl=lambda o:(setattr(o,'rotation_euler',(radians(90),0,0)),o)[1]
    own(e,lathe('p0',[(R*.55,-1.5),(R*.80,-.95),(R*.97,-.60),(R,-.46),(R,-.10),(R-.06,-.04),(0,-.04)],0,360,M['d'],n=120),.016)
    own(e,lathe('p1',[(R+.05,-.34),(R+.05,-.22)],0,360,M['m'],n=120))
    for r0,r1,n,mt,o_ in ((3.18,4.10,24,'w',0),(2.34,3.12,18,'g',5),(1.30,2.28,12,'w',0),(.0,.0,0,'w',0)):
        for i in range(n): a=360*i/n+o_; own(e,fl(ring('pp',(r0+r1)/2,r1-r0-.05,.06,a+.55*3/r0,a+360/n-.55*3/r0,mat=M[mt] if (i%6 or n!=24) else M['g'],n=240,bev=.2))).location=(0,0,-.01) if 0 else (0,0,-.005)
    own(e,lathe('pc',[(1.24,-.02),(1.24,.03),(1.18,.045),(0,.045)],0,360,M['w'],n=80),.008); own(e,fl(ring('pr',1.02,.05,.02,mat=M['m'],n=90))).location=(0,0,.05); own(e,fl(ring('pr2',.55,.10,.02,mat=M['g'],n=70))).location=(0,0,.05); own(e,fl(ring('pr3',2.31,.045,.02,mat=M['m'],n=120))).location=(0,0,.03); own(e,fl(ring('pr4',3.15,.035,.02,mat=M['k'],n=120))).location=(0,0,.03)
    for i in range(8):
        a=pi*i/4+pi/8; c,s=cos(a),sin(a); own(e,mesh('ar',[(c*r-s*w,s*r+c*w,.035) for r,w in ((1.55,-.16),(1.86,0),(1.55,.16),(1.68,0))],[(0,1,2,3)],M['l'] if i%2 else M['ms'],False))
    own(e,many('bolt',[((r*cos(a),r*sin(a),.03),(.05,.05,.02),RZ(a)) for r,n in ((4.02,48),(3.26,48),(2.42,36)) for a in [2*pi*(i+.25)/n for i in range(n)]],M['off']))
    own(e,many('hz',[((3.64*cos(a),3.64*sin(a),.03),(.50,.07,.012),RZ(a+.5)) for k in range(4) for a in [pi/2*k+radians(45-5+2.5*i) for i in range(5)]],M['l']))
    for i in range(24): a=2*pi*(i+.5)/24; q=lathe('lamp',[(.06,0),(.06,.10),(.045,.13),(0,.13)],0,360,M['m'] if i%2 else M['d'],n=12); q.location=(4.10*cos(a),4.10*sin(a),0); own(e,q,.006)
    for i in range(8):
        a=pi*i/4; own(e,many('sup',[((R*.86*cos(a),R*.86*sin(a),-.75),(.9,.22,.16),RZ(a)@Matrix.Rotation(radians(-38),3,'Y'))],M['g']),.010)
    return e
def skyline(y=26,seed=3,n=15,z0=-7):
    """A row of white towers far behind, pale with distance, with roads of light between them."""
    M=matF(); r=np.random.default_rng(seed); e=emp('sky'); a=C_('kf_f1','#d5ecec','#a5d0d2','#74acb1'); b=C_('kf_f2','#a9d5d6','#82bbc0','#5c9aa3'); wi=C_('kf_f3','#6fb4ba','#5aa0a8','#468a94'); gm=G_('kf_f4','#9cf5df',1.0)
    for i in range(n):
        x=-19+38*(i+.5)/n+r.uniform(-.6,.6); d=y+r.uniform(-3,9); h=r.uniform(7,17)*(1.15-.5*abs(x)/24 if i%3 else .8); w=r.uniform(.8,1.5); N=20; Q=np.linspace(0,2*pi,N,endpoint=False); T=np.linspace(0,1,20); rows=[[(x+w*(1-.75*t**1.8)*cos(q+.9*t+i),d+w*.6*(1-.75*t**1.8)*sin(q+.9*t+i),z0+h*t) for q in Q] for t in T]
        o=grid('tw',rows,a if d<y+3 else b,closed=True); o.data.materials.append(wi); o.data.materials.append(gm)
        for f in o.data.polygons: k,j=divmod(f.index,N); f.material_index=2 if j==3 else 1 if k%2 and 4<j%10<9 else 0
        own(e,o)
        if i%3==0: s=w*1.5; q=lathe('di',[(0,-s*.35),(s*.5,-.22*s),(s,0),(0,.1*s)],0,360,a,n=30); q.location=(x,d,z0+h*.62); own(e,q); q=ring('dr',s*1.02,.07,.06,mat=gm,n=40); q.rotation_euler=(radians(90),0,0); q.location=(x,d,z0+h*.62); own(e,q)
    for k,(z,am,c) in enumerate(((-2.2,1.2,a),(.6,1.6,b))): own(e,ribbon('road',[(-22+44*t,y-4+5*k,z+am*sin(t*5+k)) for t in np.linspace(0,1,9)],.42,c,up=(0,0,1))); own(e,ribbon('roadl',[(-22+44*t,y-4.5+5*k,z+.08+am*sin(t*5+k)) for t in np.linspace(0,1,9)],.06,gm,up=(0,0,1)))
    return e
BGF=[(0,'#7fd6cb'),(.30,'#bff0e0'),(.48,'#9fe3d6'),(.78,'#3aa6a6'),(1,'#176a75')]
# =====================================================================  DOMINANCE
def matD():
    return dict(i=C_('kd_i','#fff4de','#dcc4a0','#8a7060',spec='#ffffff'),i2=C_('kd_i2','#ead8b8','#bea380','#6d5849'),g=C_('kd_g','#ffd268','#c98a2c','#5f3416',spec='#fff6cf'),g2=C_('kd_g2','#d99c3c','#945c1c','#45240e'),p=C_('kd_p','#8a3bd6','#55209a','#2a0d55',spec='#d9b0ff'),pd=C_('kd_pd','#46206f','#2b1148','#14062a'),b=C_('kd_b','#3a343b','#1f1b20','#0a080b',spec='#ffb98a'),bl=C_('kd_bl','#7cc0ff','#3f86de','#1f4c9c',spec='#ffffff'),w=C_('kd_w','#ffffff','#cfe0e4','#8099a2',spec='#ffffff'),th=G_('kd_th','#9a4cff',1.15),gl=G_('kd_gl','#ffc95a',1.25),em=G_('kd_em','#ff6a1e',1.25),mt=G_('kd_mt','#35efbc',1.2),dk=C_('kd_dk','#4a3a33','#2e231f','#150f0d'))
def quarter(M,kind,R=2.05,par=None):
    """One piece of the forged ring, taken from a world. Each keeps what it was. Centre of the piece at angle 90."""
    e=emp('quarter',par=par); a0,a1=47,133
    if kind=='F':
        for k in range(3): lo=a0+k*28.7+.5; own(e,ring('q',R,.27,.20,lo,lo+27.7,mat=M['w'],n=300,bev=.25),.012,IKD); own(e,ring('q1',R-.155,.035,.22,lo+1,lo+26.7,mat=M['mt'],n=300)); own(e,many('q2',around(R,7,(.016,.212,.05),lo+4,lo+23.7),M['dk']))
        own(e,many('q3',around(R-.19,17,(.055,.10,.06),a0+3,a1-3),M['dk'])); own(e,ring('q4',R+.13,.04,.23,a0,a1,mat=M['dk'],n=300),.008,IKD)
    if kind=='X':
        own(e,ring('q',R,.29,.24,a0,a1,mat=M['b'],n=300,bev=.12),.012,IKD); own(e,ring('q1',R+.13,.05,.27,a0+2,a1-2,mat=M['dk'],n=300),.006,IKD); own(e,many('q2',around(R+.02,11,(.05,.27,.05),a0+5,a1-5),M['dk']),.005,IKD); r=np.random.default_rng(4)
        for k in range(4):
            a=a0+12+k*20; P=[((R-.13+.055*j)*cos(radians(a+r.uniform(-2.2,2.2))),-.125,(R-.13+.055*j)*sin(radians(a+r.uniform(-2.2,2.2)))) for j in range(6)]; own(e,tube('crk',P,[.006,.014,.018,.014,.010,.004],M['em']))
    if kind=='R':
        own(e,ring('q',R,.25,.20,a0,a1,mat=M['bl'],n=300,bev=.3),.012,IKD); own(e,ring('q1',R+.125,.03,.23,a0,a1,mat=M['g'],n=300),.005,IKD); own(e,ring('q2',R-.125,.03,.23,a0,a1,mat=M['g'],n=300),.005,IKD)
        for k in range(12):
            a=radians(a0+5+k*6.9); d=np.array([cos(a),0,sin(a)]); t=np.array([-sin(a),0,cos(a)]); c=d*R+np.array([0,-.112,0]); own(e,mesh('fe',[c-t*.13,c-d*.055,c+t*.10,c+d*.055],[(0,1,2,3)],M['w'],False))
    if kind=='D':
        own(e,ring('q',R,.28,.22,a0,a1,mat=M['g'],n=300,bev=.25),.012,IKD); own(e,ring('q1',R,.11,.24,a0+2,a1-2,mat=M['p'],n=300),.004,IKD); own(e,many('q2',around(R,9,(.05,.26,.05),a0+6,a1-6),M['i']),.004,IKD)
        for k in range(3): a=radians(68+22*k); q=lathe('gem',[(0,-.06),(.055,0),(0,.06)],0,360,M['p'],n=6); q.location=(R*cos(a),-.14,R*sin(a)); own(e,q,.004,IKD)
    return e
def jaw(M,par=None,R=2.05):
    """The gold clamp that holds two pieces together. Sits at angle 90."""
    e=emp('jaw',par=par); own(e,many('j',[((0,0,R),(.20,.34,.42),None)],M['g']),.012,IKD); own(e,many('j1',[((0,-.18,R),(.10,.03,.30),None),((0,.18,R),(.10,.03,.30),None)],M['p']),.004,IKD)
    for k in (-1,1):
        own(e,plate('cl',[(k*.08,R+.19),(k*.30,R+.20),(k*.36,R+.11),(k*.28,R+.13),(k*.10,R+.10)],0,.30,M['g']),.009,IKD); own(e,plate('cl2',[(k*.08,R-.19),(k*.28,R-.20),(k*.34,R-.11),(k*.26,R-.13),(k*.10,R-.10)],0,.30,M['g']),.009,IKD)
        for y in (-.18,): q=lathe('rv',[(0,-.02),(.03,-.02),(.022,.02),(0,.02)],0,360,M['i'],n=10); q.rotation_euler=(radians(90),0,0); q.location=(k*.065,-.19,R+.17*k); own(e,q,.003,IKD)
    own(e,plate('sp',[(-.07,R+.20),(0,R+.52),(.07,R+.20)],0,.12,M['g']),.008,IKD); return e
def heart(M):
    """What the ace is before it has a body: a crystal in a gold cage."""
    e=emp('heart'); c=lathe('hc',[(0,-.44),(.16,-.20),(.25,.02),(.17,.20),(0,.42)],0,360,M['p'],n=7); c.data.shade_flat(); own(e,c,.012,IKD); q=lathe('hc2',[(0,-.28),(.12,0),(0,.28)],0,360,M['gl'],n=6); own(e,q); q.scale=(1.02,2.2,.5) if 0 else (.8,.8,.8)
    for k in range(6): a=2*pi*k/6; own(e,tube('rib',[(.05*cos(a),.05*sin(a),-.56),(.30*cos(a),.30*sin(a),-.34),(.42*cos(a),.42*sin(a),0),(.30*cos(a),.30*sin(a),.34),(.05*cos(a),.05*sin(a),.56)],[.012,.022,.030,.022,.012],M['g']),.007,IKD)
    for z,r in ((0,.43),(.27,.34),(-.27,.34)): q=ring('hb',r,.045,.05,mat=M['g'],n=60); q.rotation_euler=(radians(90),0,0); q.location=(0,0,z); own(e,q,.006,IKD)
    for z,s in ((.56,1),(-.56,-1)): q=lathe('tip',[(0,-.02),(.07,0),(.04,.06),(0,.24)],0,360,M['g'],n=8); q.location=(0,0,z); q.scale=(1,1,s); own(e,q,.006,IKD)
    g=emp('orbit',par=e)
    for k,(rx,ry) in enumerate(((68,0),(68,60),(68,120))): q=ring('ho',.66,.018,.02,mat=M['gl'] if k==0 else M['g'],n=80); q.rotation_euler=(radians(rx),0,radians(ry)); own(g,q)
    return e,g
def dais(M,R=4.3):
    """Ivory marble with gold inlay, a purple ring of carpet, four sockets for the ring."""
    e=emp('dais'); fl=lambda o:(setattr(o,'rotation_euler',(radians(90),0,0)),o)[1]
    for i,(r,z) in enumerate(((R,-.02),(R+.55,-.34),(R+1.15,-.66))): own(e,lathe('d',[(r,z-.32),(r,z-.07),(r+.06,z-.07),(r+.06,z),(0,z)],0,360,M['i'] if i!=1 else M['i2'],n=120),.014,IKD); own(e,lathe('dg',[(r+.065,z-.06),(r+.065,z-.02)],0,360,M['g'],n=120))
    for i in range(24): a=15*i; own(e,fl(ring('tl',3.55,1.20,.03,a+.45,a+14.55,mat=M['i'] if i%2 else M['i2'],n=240,bev=.3)))
    own(e,fl(ring('cp',2.62,.52,.035,mat=M['p'],n=140))); [own(e,fl(ring('cg',r,.045,.05,mat=M['g'],n=140))) for r in (2.90,2.34,1.72,4.17)]
    own(e,many('ck',[((2.62*cos(a),2.62*sin(a),.022),(.16,.05,.01),RZ(a)) for a in [2*pi*i/36 for i in range(36)]],M['g']))
    for i in range(16):
        a=2*pi*i/16; r0,r1,w=(.55,1.66,.12) if i%2==0 else (.55,1.30,.075); c,s=cos(a),sin(a); own(e,mesh('ray',[(c*r-s*q,s*r+c*q,.022) for r,q in ((r0,-w),(r1,0),(r0,w),(.40,0))],[(0,1,2,3)],M['g'] if i%2==0 else M['p'],False))
    own(e,fl(ring('c0',.42,.06,.05,mat=M['g'],n=60)))
    for i in range(4): a=pi/2*i+pi/4; own(e,many('sk',[((2.05*cos(a),2.05*sin(a),.03),(.42,.34,.06),RZ(a))],M['g']),.008,IKD)
    return e
def hall(M,y=7.5):
    """The throne hall behind: columns, arches, tall light, small purple banners."""
    e=emp('hall'); f1=C_('kd_f1','#a68d6d','#7d674f','#4d3e34'); f2=C_('kd_f2','#87705a','#665341','#3f332b'); f3=C_('kd_f3','#4a3b31','#3c3028','#2b221d'); gg=C_('kd_fg','#c4933e','#8a6024','#553a1c'); lt=G_('kd_lt','#f3c877',.92); pp=C_('kd_fp','#5f2f94','#42206c','#281246')
    for x in (-10.4,-6.9,-3.5,3.5,6.9,10.4):
        for r,z0,z1,m in ((.78,-1.2,-.5,f1),(.62,-.5,-.2,gg),(.52,-.2,7.4,f1),(.64,7.4,7.7,gg),(.85,7.7,8.3,f1)): q=lathe('co',[(r,z0),(r,z1),(0,z1)],0,360,m,n=20); q.location=(x,y,0); own(e,q,.016,IKD)
        own(e,many('fl',[((x+.52*cos(a),y+.52*sin(a),3.6),(.05,.05,7.4),RZ(a)) for a in [pi+pi*i/7 for i in range(1,7)]],f2)); own(e,many('bn',[((x,y-.62,5.0),(.52,.04,2.6),None)],pp),.010,IKD); own(e,plate('bn2',[(x-.26,3.7),(x+.26,3.7),(x,3.35)],y-.62,.04,pp),.010,IKD); q=ring('bnr',.15,.04,.03,mat=gg,n=30); q.location=(x,y-.66,5.1); own(e,q); own(e,many('bng',[((x,y-.65,6.25),(.60,.06,.09),None)],gg),.006,IKD)
    for x0,x1 in ((-10.4,-6.9),(-6.9,-3.5),(-3.5,3.5),(3.5,6.9),(6.9,10.4)):
        c=(x0+x1)/2; r=(x1-x0)/2; q=ring('ar',r,.34,.7,0,180,mat=f1,n=90); q.location=(c,y+.1,8.0 if r<2 else 7.4); q.scale=(1,1,.85); own(e,q,.016,IKD); q=ring('ar2',r-.22,.07,.72,0,180,mat=gg,n=90); q.location=(c,y+.1,8.0 if r<2 else 7.4); q.scale=(1,1,.85); own(e,q)
    own(e,box('bk',(0,y+5,3),(40,.3,16),f3)); 
    for x in (-8.7,-5.2,0,5.2,8.7):
        w=.55 if x else 1.5; own(e,plate('wn',[(x-w,-.4),(x+w,-.4),(x+w,5.4),(x+w*.6,6.6),(x,7.2),(x-w*.6,6.6),(x-w,5.4)],y+4.8,.05,lt,0)); own(e,many('wb',[((x,y+4.7,3),(.06,.05,7.4),None)]+[((x,y+4.7,z),(2*w,.05,.05),None) for z in (.8,2.2,3.6,5.0)],f3))
    for s in (-1,1):
        for i in range(5): q=lathe('cn',[(.10,-1),(.05,-.9),(.045,.6),(.13,.7),(.10,.8),(0,.8)],0,360,gg,n=10); own(e,q); q.location=(s*(4.6+.95*i),y-2.2-.5*(i%2),.2); q=lathe('fl',[(0,0),(.07,.10),(0,.34)],0,360,lt,n=8); q.location=(s*(4.6+.95*i),y-2.2-.5*(i%2),1.02); own(e,q)
    return e
BGD=[(0,'#3a2e26'),(.4,'#54443a'),(.7,'#3f332b'),(1,'#221b17')]
# =====================================================================  DEFIANCE
def matX():
    return dict(k=C_('kx_k','#4b434d','#29242b','#0e0b0f',spec='#ffb98a'),k2=C_('kx_k2','#6a5c60','#3c3236','#171114'),a=C_('kx_a','#3d3439','#241d21','#0e0a0c'),a2=C_('kx_a2','#54494c','#332a2e','#151013'),e=G_('kx_e','#ff6a1e',1.3),h=G_('kx_h','#ffb057',1.3),r=C_('kx_r','#b0552a','#6f2f18','#331410'),i=C_('kd_i','#fff4de','#dcc4a0','#8a7060',spec='#ffffff'),g=C_('kd_g','#ffd268','#c98a2c','#5f3416',spec='#fff6cf'),p=C_('kd_p','#8a3bd6','#55209a','#2a0d55',spec='#d9b0ff'),s=C_('kx_s','#55494e','#3a3136','#221b20'),w=G_('kx_w','#ffb03a',1.1))
def link(M,hot=False,L=.36,W=.21,r=.055):
    """A real chain link: a long oval with a weld."""
    N=28; P=[]
    for i in range(N): a=2*pi*i/N; x=W*cos(a); z=(L-W)*(1 if sin(a)>0 else -1)*min(1,abs(sin(a))*3)+W*sin(a); P.append((x,0,z))
    A=np.linspace(0,2*pi,8,endpoint=False); P=np.array(P); T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.array([0,1,0]); S_=np.cross(T,U); G=[[P[i]+r*(cos(a)*S_[i]+sin(a)*U) for a in A] for i in range(N)]; G.append(G[0])
    o=grid('link',G,M['k'],closed=True); o.data.materials.append(M['e']); o.data.materials.append(M['k2']) if 0 else None
    for f in o.data.polygons:
        i=f.index//8
        if hot and (i%7==3): f.material_index=1
    e=emp('lk'); own(e,o,.012,IKX); own(e,many('weld',[((W,0,0),(r*2.5,r*2.5,.09),None)],M['k2']),.008,IKX); return e
def street(M,R=4.6,seed=5):
    """Torn street: cracked slabs at different heights, glowing gaps, rubble, bent iron."""
    e=emp('street'); r=np.random.default_rng(seed); own(e,lathe('ba',[(R*.7,-1.6),(R*.95,-.9),(R,-.30),(0,-.30)],0,360,M['a'],n=40),.016,IKX); own(e,lathe('gl',[(R*.97,-.12),(0,-.12)],0,360,M['e'],n=40)); n=0
    for ri,(r0,r1,m) in enumerate(((0,1.1,5),(1.1,2.3,10),(2.3,3.5,15),(3.5,4.75,19))):
        off=r.uniform(0,1)
        for j in range(m):
            b0,b1=[2*pi*(j+off+q)/m for q in (0,1)]; g=.035; J=lambda q,a:(q*cos(a),q*sin(a)); pts=[J(r0+g,b0+g/max(r0,.5)),J(r1-g,b0+g/r1),J(r1-g+.10*r.uniform(-1,1),(b0+b1)/2),J(r1-g,b1-g/r1),J(r0+g,b1-g/max(r0,.5))]; cx=sum(p[0] for p in pts)/5; cy=sum(p[1] for p in pts)/5; h=r.uniform(-.05,.05)-.02*ri+(.0 if ri<3 else r.uniform(-.1,.06)); k=len(pts)
            o=mesh('slab',[(x-cx,y-cy,0) for x,y in pts]+[((x-cx)*1.0,(y-cy)*1.0,-.30) for x,y in pts],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,k+i,k+(i+1)%k,(i+1)%k) for i in range(k)],M['a2'] if r.uniform()<.35 else M['a'],False); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); o.location=(cx,cy,h); o.rotation_euler=(r.uniform(-.05,.05)*(ri*.6),r.uniform(-.05,.05)*(ri*.6),0); own(e,o,.012,IKX); n+=1
    for i in range(46):
        a,q=r.uniform(0,2*pi),r.uniform(2.6,4.9); s=r.uniform(.06,.22); o=rock((q*cos(a),q*sin(a),s*.2+.02),(s,s,s*.8),M['k2'] if i%3 else M['a2'],i,False); own(e,o,.010/s if 0 else .008,IKX)
    for i in range(9): a=r.uniform(0,2*pi); q=r.uniform(3.3,4.6); x,y=q*cos(a),q*sin(a); own(e,tube('bar',[(x,y,-.1),(x+.05,y,.35),(x+r.uniform(-.25,.25),y+r.uniform(-.2,.2),.62),(x+r.uniform(-.4,.4),y,.72)],.022,M['r']),.006,IKX)
    own(e,many('line',[((-1.9+.95*i,-3.1,.045),(.55,.10,.01),RZ(.06)) for i in range(5)],M['k2'])); return e
def quarterX(M,y=9,seed=8):
    """The burning quarter behind: crooked houses, lit windows, wires, fire, lances of the centre."""
    e=emp('qx'); r=np.random.default_rng(seed); f1=C_('kx_f1','#4a2a22','#341c18','#1f100e'); f2=C_('kx_f2','#63372a','#45251d','#2a1512'); em=G_('kx_ef','#ff8a3a',1.0)
    for row,(d,m,n) in enumerate(((y+7,f2,13),(y,f1,12))):
        for i in range(n):
            x=-16+32*(i+.5)/n+r.uniform(-.5,.5); w=r.uniform(1.8,3.0); h=r.uniform(2.2,5.5)*(1.15 if row==0 else .78)*(.55+.45*min(1,abs(x)/6)); t=r.uniform(-4,4); own(e,box('h',(x,d,h/2-1),(w,1.6,h+1),m,(0,t,0)),.02,IKX); own(e,box('rf',(x+r.uniform(-.1,.1),d-.1,h-.45),(w*1.16,1.9,.16),f1 if row==0 else M['a'],(0,t+r.uniform(-7,7),0)),.016,IKX)
            for z in np.arange(.4,h-1,.85):
                for q in (-.28,.05,.34):
                    if r.uniform()<.42: own(e,box('wi',(x+q*w,d-.82,z),(.26,.03,.36),em if r.uniform()<.75 else M['e'],(0,t,0)))
            if r.uniform()<.4: own(e,tube('ant',[(x,d,h-.4),(x+.05,d,h+.7)],.03,f1)); own(e,many('an2',[((x+.05,d,h+.3),(.5,.03,.03),None),((x+.05,d,h+.5),(.34,.03,.03),None)],f1))
    for i in range(4): x=-13+8*i; own(e,tube('wire',[(x,y-.5,3.6),(x+3,y-.5,2.9),(x+6,y-.5,2.8),(x+9,y-.5,3.7)],.022,M['a']))
    for x,t,h in ((-8.2,-12,8.5),(7.4,10,9.5),(11.5,14,7.5)):
        o=lathe('la',[(0,-1),(.22,1),(.34,h*.5),(.2,h*.85),(0,h)],0,360,M['i'],n=7); o.data.shade_flat(); place(o,(x,y+2.5,0),(0,t,0)); own(e,o,.018,IKX); q=ring('lr',.62,.14,.14,mat=M['g'],n=40); place(q,(x+sin(radians(t))*h*.55,y+2.5,cos(radians(t))*h*.55),(80,t,0)); own(e,q,.012,IKX); o=plate('lf',[(0,0),(1.0,.12),(.7,.42),(1.0,.72),(0,.72)],0,.03,M['p']); place(o,(x+sin(radians(t))*h*.66,y+2.3,cos(radians(t))*h*.66),(0,t,0)); own(e,o,.012,IKX)
    return e
def flames(M,at,w,h,n=3,seed=0,par=None):
    """A tongue of fire in three colours; returns the parts to flicker."""
    r=np.random.default_rng(seed); L=[]
    for j in range(n):
        x=(j-(n-1)/2)*w*.7; hh=h*r.uniform(.6,1.0)*(1.2 if j==n//2 else .8)
        for s,m,y in ((1,M['e'],0),(.58,M['h'],-.04)):
            q=w*.5*s; k=hh*(s**1.2); P=[(-q*.75,0),(-q,k*.25),(-q*.55,k*.50),(-q*.62,k*.72),(-q*.05,k*.62),(q*.10,k),(q*.38,k*.58),(q*.72,k*.66),(q*.9,k*.28),(q*.7,0)]; o=mesh('fire',[(a,0,b) for a,b in P],[tuple(range(len(P)))],m,False); o.location=(at[0]+x,at[1]+y,at[2]); o.visible_shadow=False; o.parent=par; L.append(o)
    return L
def post(M):
    """What holds them: an ivory pillar of the centre, banded in gold. Returns blocks that can burst."""
    B=[]; r=np.random.default_rng(4)
    for iz in range(5):
        for ix in (-1,1):
            for iy in (-1,1):
                w=.44-.03*iz; e=emp('blk'); o=box('po',(0,0,0),(w-.012,w-.012,.40),M['i'] if iz%2==0 else M['p'],bev=.02); own(e,o,.012,IKX)
                if iz%2==0: own(e,many('in',[((0,iy*(w/2),0),(w*.16,.03,.26),None),((ix*w/2,0,0),(.03,w*.16,.26),None)],M['p']),.004,IKX); own(e,many('in2',[((0,iy*(w/2),q),(w*.72,.03,.035),None) for q in (-.15,.15)]+[((ix*w/2,0,q),(.03,w*.72,.035),None) for q in (-.15,.15)],M['g']),.003,IKX)
                else: own(e,many('in',[((0,iy*(w/2),0),(w*.9,.03,.06),None),((ix*w/2,0,0),(.03,w*.9,.06),None)],M['g']),.004,IKX)
                B.append((e,V((ix*w*.5,iy*w*.5-.3,.20+.405*iz)),(ix,iy,iz)))
    return B
BGX=[(0,'#1d0e0b'),(.22,'#6a2412'),(.38,'#c4521c'),(.52,'#7a2a14'),(.8,'#2a1411'),(1,'#120a0a')]
# =====================================================================  SACRED
def matR():
    return dict(w=C_('kr_w','#ffffff','#d6e8fd','#8fb2e4',spec='#ffffff'),b=C_('kr_b','#c4e5ff','#82bbf4','#4179c8'),b2=C_('kr_b2','#7db9f6','#4486dc','#2352a4',spec='#e0f4ff'),d=C_('kr_d','#3f78cc','#28529e','#173468'),g=C_('kr_g','#ffdc84','#d79c3a','#7a5226',spec='#fffbe0'),l=G_('kr_l','#fff0b4',1.2),c=C_('kr_c','#ffffff','#e2f0ff','#b4d4f8'),a=G_('kr_a','#a6e8ff',1.15))
def feather(L,w,mat,M,thick=.02):
    """A feather with a split vane and a gold quill, root at the origin, pointing up."""
    T=np.linspace(0,1,12); W=[w*(.20+1.0*sin(pi*min(1,t*.92+.04))**.75) for t in T]; W[-1]=.0; rows=[[(-a,.03*sin(t*3),L*t),(-a*.5,-.012+.03*sin(t*3),L*t),(0,-.02+.03*sin(t*3),L*t),(a*.5,-.012+.03*sin(t*3),L*t),(a,.03*sin(t*3),L*t)] for t,a in zip(T,W)]
    o=grid('feather',rows,mat,thick=thick); q=tube('quill',[(0,-.03,-.10),(0,-.045,L*.4),(0,-.02,L*.93)],[.020,.014,.004],M['g']); return o,q
def wings(R=2.2,n=10):
    """Two half rings that part, each with three layers of feathers. Returns halves and feathers in order."""
    M=matR(); root=emp('wings'); H=[];FT=[]
    for s in (-1,1):
        h=emp('half',par=root); lo,hi=(92,268) if s<0 else (-88,88); H.append(h)
        own(h,ring('b0',R,.26,.18,lo,hi,mat=M['w'],n=300,bev=.3),.012,IKR); own(h,ring('b1',R+.155,.05,.23,lo,hi,mat=M['g'],n=300),.007,IKR); own(h,ring('b2',R-.155,.05,.23,lo,hi,mat=M['g'],n=300),.007,IKR); own(h,ring('b3',R-.24,.03,.10,lo+4,hi-4,mat=M['a'],n=300))
        for k in range(15): a=radians(lo+6+(hi-lo-12)*k/14); d=np.array([cos(a),0,sin(a)]); t=np.array([-sin(a),0,cos(a)]); c=d*R+np.array([0,-.10,0]); own(h,mesh('dia',[c-t*.13,c-d*.06,c+t*.13,c+d*.06],[(0,1,2,3)],M['b2'] if k%2 else M['g'],False))
        for a in (lo,hi): q=lathe('jn',[(0,-.20),(.13,-.14),(.17,0),(.13,.14),(0,.20)],0,360,M['g'],n=14); q.location=(R*cos(radians(a)),0,R*sin(radians(a))); own(h,q,.008,IKR); q=lathe('jg',[(0,-.10),(.07,0),(0,.10)],0,360,M['a'],n=6); q.location=(R*cos(radians(a)),-.17,R*sin(radians(a))); own(h,q)
        F=[]
        for layer,(k,L0,w,m,y) in enumerate(((n,1.75,.17,'b2',.10),(n+2,1.10,.15,'b',.03),(n+4,.58,.12,'w',-.05))):
            for j in range(k):
                u=j/(k-1); a=radians(104+u*146) if s<0 else radians(76-u*146); L=L0*(1.10-.52*u); o,q=feather(L,w*(1-.25*u),M[m],M); e=emp('fe',par=h); own(e,o,.009,IKR); own(e,q); e.location=((R+.17)*cos(a),y,(R+.17)*sin(a)); tilt=(-1 if s<0 else 1)*radians(9); e.rotation_euler=(0,pi/2-a+tilt,0); F.append((u,layer,e))
        FT.append([e for u,l,e in sorted(F,key=lambda t:(round(t[0]*8),t[1]))])
    return dict(root=root,half=H,fe=FT,M=M)
def temple(M,R=4.3):
    """Round temple floor: mosaic in blue, white and gold on steps, over clouds."""
    e=emp('temple'); fl=lambda o:(setattr(o,'rotation_euler',(radians(90),0,0)),o)[1]
    for i,(r,z) in enumerate(((R,-.02),(R+.5,-.30),(R+1.05,-.58))): own(e,lathe('d',[(r,z-.28),(r,z-.07),(r+.06,z-.07),(r+.06,z),(0,z)],0,360,M['w'] if i!=1 else M['b'],n=120),.014,IKR); own(e,lathe('dg',[(r+.065,z-.06),(r+.065,z-.03)],0,360,M['g'],n=120))
    r_=np.random.default_rng(2)
    for r0,r1,n,A in ((3.62,4.22,60,('b','b2','b','w')),(2.92,3.52,36,('w','b')),(1.55,2.82,24,('b2','w','b')),):
        for i in range(n): a=360*i/n; own(e,fl(ring('ts',(r0+r1)/2,r1-r0-.03,.03,a+.5*3.5/r1,a+360/n-.5*3.5/r1,mat=M[A[i%len(A)]],n=360,bev=.3)))
    for r in (3.57,2.87,1.50,.62): own(e,fl(ring('tg',r,.05,.05,mat=M['g'],n=140)))
    for i in range(12):
        a=2*pi*i/12; c,s=cos(a),sin(a); w=.16; own(e,mesh('ray',[(c*r-s*q,s*r+c*q,.022) for r,q in ((.70,-w),(1.44,0),(.70,w),(.64,0))],[(0,1,2,3)],M['g'] if i%2==0 else M['b2'],False))
    own(e,lathe('eye',[(.56,0),(.50,.05),(0,.05)],0,360,M['d'],n=50),.006,IKR); q=fl(ring('ey2',.28,.07,.03,mat=M['a'],n=50)); q.location=(0,0,.06); own(e,q)
    for i in range(8):
        a=2*pi*(i+.5)/8; x,y=4.55*cos(a),4.55*sin(a)
        if y<-1.5: continue
        q=lathe('lan',[(.17,-.3),(.12,-.16),(.06,.3),(.06,.9),(.18,1.0),(.20,1.06),(0,1.06)],0,360,M['w'],n=16); q.location=(x,y,0); own(e,q,.010,IKR); q=lathe('fl',[(0,1.06),(.10,1.22),(0,1.62)],0,360,M['l'],n=10); q.location=(x,y,0); own(e,q)
    return e
def heaven(M,y=8):
    """Colonnade, arches, clouds and floating steps behind."""
    e=emp('heaven'); f1=C_('kr_f1','#eef7ff','#c6dffa','#93b8e6'); f2=C_('kr_f2','#cfe5fb','#a5c9f2','#7ba6dc'); gg=C_('kr_fg','#ffe2a0','#e0b25a','#b08a50'); CL=[]
    for s in (-1,1):
        for i,(x,d,h) in enumerate(((4.9,0,5.4),(6.9,1.4,6.4),(9.1,3.0,7.4),(11.6,4.8,8.4))):
            X=s*x; Y=y+d
            for r,z0,z1,m in ((.50,-1.5,-.6,f1),(.40,-.6,-.45,gg),(.30,-.45,h,f1),(.42,h,h+.18,gg),(.56,h+.18,h+.5,f1)): q=lathe('co',[(r*1.06,z0),(r*.94,z1),(0,z1)],0,360,m,n=18); q.location=(X,Y,0); own(e,q,.012,IKR)
            own(e,many('flu',[((X+.30*cos(a),Y+.30*sin(a),h/2),(.03,.03,h),RZ(a)) for a in [pi+pi*k/6 for k in range(1,6)]],f2))
            if i<3: x2,d2,h2=((6.9,1.4,6.4),(9.1,3.0,7.4),(11.6,4.8,8.4))[i]; own(e,ribbon('ent',[(X,Y,h+.7),(s*x2,y+d2,h2+.7)],.38,f1,up=(0,0,1),thick=.35),.012,IKR)
            q=lathe('urn',[(0,0),(.20,.05),(.34,.30),(.16,.55),(.22,.66),(0,.66)],0,360,gg,n=14); q.location=(X,Y,h+.9); own(e,q,.010,IKR)
    mc=C_('kr_cl','#ffffff','#e4f1ff','#b9d7f9'); mc2=C_('kr_cl2','#f0f8ff','#d3e7fd','#a9ccf5')
    for i in range(13): x=-14+28*i/12; o=cloud((x,y-3.2+1.5*(i%2),-2.0+.5*sin(i*2)),1.5+.6*(i%3),mc,n=16,seed=i,flat=.5); own(e,o,.014,'#9cc2ee'); CL.append(o)
    for i in range(9): x=-16+32*i/8; o=cloud((x,y+8,.8+1.1*sin(i*1.7)),2.2+.7*(i%2),mc2,n=16,seed=30+i,flat=.4); own(e,o); CL.append(o)
    return e,CL
BGR=[(0,'#e9f5ff'),(.25,'#cfe8ff'),(.5,'#8cc4f8'),(.8,'#4a92e4'),(1,'#2a6ccc')]
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:]; k=A[1]; pct=float(A[2]); fresh()
    if k=='F':
        P=clock(); P['root'].location=(0,1.3,2.95); P['hand'].rotation_euler=(0,radians(240),0)
        for i,l in enumerate(P['lit']): l.hide_render=False; [setattr(o,'hide_render',i>=8) for o in l.children]
        pad(); skyline(); sun((.50,.62,-.78),3.3,.8); camera((-2.2,-12.4,3.2),(.0,0,2.25),40); go('kit_F.png',BGF,1440,810,pct)
    if k=='D':
        M=matD(); dais(M); hall(M); root=emp('fr'); root.location=(0,.3,3.1); root.rotation_euler=(radians(0),0,0)
        for i,q in enumerate('FXRD'): e=quarter(M,q,par=root); e.rotation_euler=(0,radians(-45+90*i),0); j=jaw(M,par=root); j.rotation_euler=(0,radians(90*i),0)
        h,g=heart(M); h.location=(0,-.1,3.1); h.scale=(1.5,)*3; sun((.45,.72,-.75),3.3,.8); camera((-2.0,-12.6,3.3),(0,0,2.5),40); go('kit_D.png',BGD,1440,810,pct)
    if k=='X':
        M=matX(); street(M); quarterX(M); 
        for e,p,_ in post(M): e.location=p
        q=ring('pc',.40,.13,.14,mat=M['g'],n=60); ink(q,.012,IKX); q.rotation_euler=(radians(90),0,0); q.location=(0,-.3,2.1)
        for d in (-1,1):
            for i in range(9): t=(i+.5)/9; e=link(M,i%3==1); p=V((d*.35,-.35,1.5)).lerp(V((d*3.6,-.9,1.3)),t); p.z-=.5*4*t*(1-t); e.location=p; e.rotation_euler=(radians(90*(i%2)),radians(90-d*18*(1-2*t)),0)
        for i,(x,y) in enumerate(((-3.6,2.6),(3.4,2.2),(-1.9,3.2),(4.2,.6),(-4.4,.4))): flames(M,(x,y,0),.5,1.4,3,i)
        sun((.55,.65,-.70),3.3,.8); camera((-1.6,-12.6,2.5),(0,0,1.7),42); go('kit_X.png',BGX,1440,810,pct)
    if k=='R':
        P=wings(); P['root'].location=(0,1.2,2.95); [setattr(h,'location',(s*.45,0,0)) for h,s in zip(P['half'],(-1,1))]; M=P['M']; temple(M); heaven(M); sun((.40,.65,-.75),3.3,.8); camera((-1.6,-13.2,3.3),(0,0,2.6),38); go('kit_R.png',BGR,1440,810,pct)
