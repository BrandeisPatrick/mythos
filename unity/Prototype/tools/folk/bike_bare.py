"""The light bike without a rider: blender -b -P bike_bare.py -- colours.blend target.blend   then figures.py -- out/fig hero:bike_bare:target.blend"""
import bpy,os,math,bmesh
from math import *
from mathutils import Vector as V,Matrix,Euler
import sys
source,target=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
S=bpy.context.scene
col=S.collection
with bpy.data.libraries.load(source) as (src,dst):
 dst.materials=list(src.materials)
 dst.objects=['rider_mark_f','rider_mark_r']
for o in dst.objects:col.objects.link(o)
W,P,D,B,J,M,I,A,K=[bpy.data.materials[n] for n in ('Porcelain','Pearl','Carbon','Tyre','Jade','Mint','Ice','Acid','ink#11121d')]
X,Y,Z=map(V,[(1,0,0),(0,1,0),(0,0,1)])
def lin(a,b,n):return [a+(b-a)*i/(n-1) for i in range(n)]
def ink(o,w):
 if w:
  o.data.materials.append(K);d=o.modifiers.new('Contour','SOLIDIFY'); d.thickness=-w;d.use_flip_normals=True;d.material_offset=10;d.use_rim=False
 return o
def mesh(n,v,f,m,w=0,t=0,sub=0,fix=True):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.materials.append(m)
 o=bpy.data.objects.new(n,d);col.objects.link(o)
 if fix:
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(d);bm.free()
 for p in d.polygons:p.use_smooth=True
 if sub:
  a=o.modifiers.new('Tailoring','SUBSURF');a.levels=a.render_levels=sub
 if t:
  a=o.modifiers.new('Lining','SOLIDIFY');a.thickness=t;a.offset=0
 return ink(o,w)
def grid(n,rows,m,w=0,t=0,sub=0,loop=False,cap=False):
 k=len(rows[0]);l=len(rows)
 f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(l-1) for j in range(k-1+loop)]
 if cap:f+=[tuple(reversed(range(k))),tuple(range((l-1)*k,l*k))]
 return mesh(n,sum(rows,[]),f,m,w,t,sub,cap)
def path(n,ps,r,m,w=0,k=8,sub=0,axis=None,open=False,t=0):
 ps=list(map(V,ps));rows=[]
 for i,p in enumerate(ps):
  z=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized()
  if not i:x=axis if axis is not None else z.orthogonal()
  y=z.cross(x).normalized();x=y.cross(z)
  u=r[i] if isinstance(r,list) else r
  a,b=u if isinstance(u,tuple) else (u,u)
  rows.append([p+x*(a*cos(h))+y*(b*sin(h)) for h in lin(0,2*pi,k+1)[:-1]])
 return grid(n,rows,m,w,t,sub,True,not open)
def merge(name,origin=(0,0,0),outline=.0024):
 bpy.ops.object.select_all(action='DESELECT')
 objs=[o for o in S.objects if not o.name.startswith('rider_')]
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 bpy.ops.object.join()
 o=objs[0];o.name=o.data.name=name
 o.data.transform(Matrix.Translation(-V(origin)));o.location=origin
 ink(o,outline)
 if outline:o.modifiers[-1].name='ink contour'
 return o
def tube(m,ps,r,k=8,axis=None):return path('p',ps,r,m,k=k,axis=axis)
def sp(x,e):return copysign(abs(x)**e,x)
# transverse stations y, z, half width, half depth, optional lateral centre
def fair(m,st,e=.55,k=12):
 return grid('shell',[[( (q[0] if q else 0)+w*sp(cos(a),e),y,z+h*sp(sin(a),e)) for a in lin(0,2*pi,k+1)[:-1]] for y,z,w,h,*q in st],m,loop=True,cap=True)
for suffix,y,width in [('f',-.86,.101),('r',.86,.12)]:
 def polar(a,x,r):return (x,y+r*sin(a),.39+r*cos(a))
 half=[(1,.313),(1,.347),(.91,.367),(.68,.381),(.38,.388),(0,.39)]
 prof=[(-x,r) for x,r in half[:-1]]+half[::-1]
 rows=[]
 for i in range(24):
  for t,d in [(0,0),(.045,.008),(.20,.008),(.25,0),(.625,0)]:
   rows.append([polar((i+t+.68*abs(x)**1.45)*pi/12,width*x,r-d*(r>.35)) for x,r in prof])
 def lathe(rows,m):
  n,k=len(rows),len(rows[0])
  return mesh('rim',sum(rows,[]),[(i*k+j,i*k+(j+1)%k,(i+1)%n*k+(j+1)%k,(i+1)%n*k+j) for i in range(n) for j in range(k)],m)
 tyre=lathe(rows,B);tyre.data.materials.append(D)
 for i,p in enumerate(tyre.data.polygons):
  if i//11%5<3 and 0<i%11<9:p.use_smooth=False;p.material_index=int(i//11%5==1)
 for shape,m in [([(-.094,.254),(-.094,.322),(.094,.322),(.094,.254)],D),
                 ([(-.088,.246),(-.088,.255),(.088,.255),(.088,.246)],B)]:
  lathe([[polar(a,x,r) for x,r in shape] for a in lin(0,2*pi,65)[:-1]],m)
 for s in [-1,1]:
  lathe([[polar(a,x*s,r) for x,r in [(.093,.29),(.104,.296),(.105,.308),(.093,.312)]] for a in lin(0,2*pi,65)[:-1]],M)
 wheel=merge('rider_wheel_'+suffix,(0,y,.39),.0014)
# Keep the evaluated outline inside the rolling envelope as well.
 vg=wheel.vertex_groups.new(name='rim ink')
 vg.add([v.index for v in wheel.data.vertices if hypot(v.co.y,v.co.z)<.327 and abs(v.co.x)<.115],1,'REPLACE')
 wheel.modifiers[0].vertex_group=vg.name
# monocoque, keel, tank and seat
fair(D,[(-.65,.59,.086,.084),(-.42,.474,.14,.236),(-.23,.441,.157,.28),(.22,.43,.138,.26),(.45,.54,.11,.175),(.593,.68,.08,.04)])
fair(W,[(-.57,.638,.102,.071),(-.37,.505,.164,.229),(-.22,.454,.171,.259),(.16,.451,.158,.239),(.43,.58,.134,.118),(.498,.651,.09,.017)])
fair(J,[(-.42,.335,.125,.015),(-.22,.251,.172,.05),(.19,.246,.16,.043),(.422,.454,.11,.018)])
fair(W,[(-.71,.757,.094,.05),(-.48,.745,.17,.119),(-.28,.73,.18,.154),(-.14,.722,.162,.153),(.06,.71,.125,.11),(.415,.681,.127,.061),(.475,.721,.117,.024)],.82,18)
fair(B,[(-.031,.726,.102,.027),(.112,.715,.136,.035),(.33,.725,.146,.049),(.453,.773,.136,.048),(.492,.795,.123,.026)])
for s in [-1,1]:
 def rail(m,ps,r,k=8,axis=None):return tube(m,[(x*s,y,z) for x,y,z in ps],r,k,axis)
 def blade(m,ps,e=.55):return fair(m,[(y,z,w,h,s*x) for x,y,z,w,h in ps],e)
 # cantilever tail
 blade(W,[(.091,.272,.67,.056,.047),(.117,.437,.718,.055,.059),(.179,.553,.786,.047,.045),(.246,.675,.828,.036,.032),(.29,.754,.887,.029,.041),(.307,.797,.924,.022,.022)])
 rail(M,[(.14,.29,.675),(.168,.442,.73),(.224,.55,.794),(.28,.675,.836),(.316,.754,.893),(.326,.794,.929)],.008)
 # suspension and ribbon emitter
 blade(W,[(.118,.244,.391,.025,.054),(.137,.357,.404,.041,.077),(.152,.583,.443,.035,.056),(.158,.724,.525,.031,.046),(.149,.89,.64,.025,.025)])
 rail(J,[(.175,.335,.39),(.186,.574,.428),(.187,.724,.51),(.173,.886,.635)],[.012,.016,.013,.004])
 rail(M,[(.174,.83,.605),(.17,.89,.637),(.146,.909,.64)],.015)
 for m,a,b,h in [(D,.248,.42,.072),(W,.303,.469,.065),(B,.46,.486,.054),(M,.481,.494,.038),(I,.493,.497,.014)]:
  blade(m,[(.265,a,.32,.9*h,h),(.319,b,.337,1.24*h,.8*h)],.59)
 rail(D,[(.11,.22,.27),(.285,.22,.27)],.016)
 # grips
 rail(D,[(.08,-.56,.731),(.209,-.545,.85),(.37,-.545,.85)],.021)
 # front carrier
 blade(W,[(.123,-.908,.643,.019,.014),(.139,-.69,.534,.029,.052),(.145,-.473,.447,.033,.067),(.131,-.328,.451,.029,.044)])
 rail(M,[(.159,-.717,.55),(.177,-.47,.461),(.176,-.297,.467),(.171,.148,.49),(.162,.399,.608),(.157,.458,.731)],.008)
# wraparound transverse lamp
for m,y,r in [(D,.814,.033),(M,.838,.025),(I,.855,.009)]:
 tube(m,[(x,y-.032*(x/.322)**2,.924+.023*(x/.322)**2) for x in lin(-.322,.322,13)],r,10)
# fender
def cowl(u,a,r=0):
 d=.467-.053*u*u+r
 return (.156*u,-.86+d*sin(a)-.078*max(0,-a/1.36)**5*(1-u*u*.54),.39+d*cos(a))
angles=lin(-1.36,.967,25)
rows=[[cowl(u,a,r) for r,us in [(0,lin(-1,1,11)),(-.015,lin(1,-1,11))] for u in us] for a in angles]
grid('cowl',rows,W,loop=True,cap=True)
for s in [-1,1]:
 for m,u,r in [(D,.77,.009),(M,.7,.006)]:
  tube(m,[cowl(s*u,a,.002) for a in angles],r,6)
def wind(u,t):return (.135*u*(1-.22*t),-.964+.244*t*t+.12*u*u,.842+.128*t-.075*u*u)
grid('screen',[[wind(u,t) for u in lin(-1,1,15)] for t in (0,.35,.65,.84,1)],D)
tube(M,[wind(u,1) for u in lin(-1,1,15)],.005)
for s in [-1,1]:
 # fairing vents and lower frame
 for j in range(4):
  y=-.31+.052*j
  tube(D,[(s*.17,y,.39),(s*.171,y+.066,.31)],[(.008,.015),(.006,.005)],6,X)
 tube(P,[(s*.162,-.397,.495),(s*.181,-.24,.512),(s*.176,.136,.527),(s*.147,.403,.623)],.012)
 tube(D,[(s*.161,-.437,.424),(s*.176,-.247,.44),(s*.17,.19,.46)],.006)
 tube(M,[(s*.145,-.905,.647),(s*.162,-.714,.553)],.007)
 tube(D,[(s*.136,-.559,.746),(s*.207,-.577,.837),(s*.337,-.605,.841),(s*.372,-.589,.846)],.008)

# Bearing carriages, boot brackets, fairing pinlines
for s in [-1,1]:
 def line(m,ps,r,k=6):tube(m,[(s*x,y,z) for x,y,z in ps],r,k)
 for y,z in [(.863,.654),(-.879,.651)]:
  line(D,[(.089,y,z),(.147,y,z)],.042,12)
  line(J,[(.127,y,z),(.159,y,z)],.038,12)
  line(M,[(.16,y,z),(.164,y,z)],.017,10)
 line(D,[(.135,.201,.304),(.22,.234,.25),(.273,.293,.302)],.027)
 line(P,[(.148,.166,.278),(.218,.222,.246),(.273,.25,.282)],.014)
 line(D,[(.139,.42,.39),(.212,.391,.376),(.288,.372,.344)],.029)
 line(J,[(.294,.386,.383),(.314,.454,.392),(.32,.47,.388)],.008)
 line(D,[(.132,.269,.639),(.168,.445,.696),(.221,.56,.762),(.276,.675,.802),(.317,.761,.865)],[.008,.011,.01,.008,.004])
 line(D,[(.163,-.44,.586),(.174,-.291,.544),(.171,-.142,.539)],.006)
 for a in [-.87,-.82]:
  tube(D if a==-.87 else J,[cowl(u*s,a+.17*u,.004) for u in lin(0,.99,11)],.004,5)
 for a in [-.46,.22,.68]:
  tube(D,[cowl(s*.884,a,r) for r in (0,.008)],.009,8)
for m,a,r in [(D,-1.191,.022),(I,-1.193,.012)]:
 tube(m,[cowl(u,a+.124*abs(u),.014 if m==D else .035) for u in lin(-.72,.72,17)],[r*(1-.8*abs(u)**2) for u in lin(-1,1,17)],7)
# lip at the leading edge
tube(D,[cowl(u,-1.36,.001) for u in lin(-1,1,17)],.006,6)

body=merge('rider_body')
for o in S.objects:print(o.name,len(o.data.loop_triangles),tuple(o.dimensions))
print('TOTAL',sum(len(o.data.loop_triangles) for o in S.objects))
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=target)
