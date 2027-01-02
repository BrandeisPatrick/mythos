import bpy, math, json, os
from math import sin,cos,pi,sqrt
from mathutils import Vector
os.chdir(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
W,G,D,L,M,A,S,R,V,E,T,H,I,J,K,Q,B=range(17)
names=['way_'+s for s in 'white grey dark line mint gold steel rubber glass red rust'.split()]+['glow_'+s for s in 'mint white warm red screen'.split()]+['sign']
mats=[]
for i,h in enumerate('f2f4f0 c3c9c8 2b3a42 f8fbf4 35d6b6 d9b25a 8d9aa0 20262b b8ede0 d8574f 6a5a5e 65ffdc f9fffc ffda90 ff584b 93edee 23414b'.split()):
 m=bpy.data.materials.new(names[i])
 c=[int(h[j:j+2],16)/255 for j in (0,2,4)]
 c=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[.26 if i==V else 1]
 m.diffuse_color=c;p=m.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=c;p['Alpha'].default_value=c[3]
 if i==V:m.surface_render_method='BLENDED'
 if H<=i<=Q:p['Emission Color'].default_value=c;p['Emission Strength'].default_value=2
 mats.append(m)
both=(-1,1)
def at(a,u,v,t):
 return [(t,u,v),(v,t,u),(u,v,t)][a]
def poly(m,pts):
 global group
 faces.append((group,m,[tuple(round(k,6) for k in p) for p in pts]))
def extr(m,pts,a,lo,hi,caps=True,edges=None):
 global group
 group+=1
 assert sum(x*v-u*y for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0, (part,pts)
 l=[at(a,u,v,lo) for u,v in pts];r=[at(a,u,v,hi) for u,v in pts]
 if caps:
  poly(m,l[::-1]);poly(m,r)
  if m!=V and len(pts)>4 and all((u-x)*(b-v)-(v-y)*(a-u)>=-1e-8 for (x,y),(u,v),(a,b) in zip(pts,pts[1:]+pts[:1],pts[2:]+pts[:2])):
   # convex rounded extrusions are occluders as well
   hulls.append((group,tuple(map(min,zip(*(l+r)))),tuple(map(max,zip(*(l+r)))),a,pts))
 for i in range(len(pts)):
  j=(i+1)%len(pts);mat=m if edges is None else edges[i]
  if mat!=None:poly(mat,[l[i],l[j],r[j],r[i]])
def rect(u,v,w,h,r=0,n=3):
 r=min(r,w/2,h/2)
 if not r:return [(u+i*w/2,v+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 out=[]
 for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for b in range(n+1):
   t=(k+b/n)*pi/2;pt=(u+i*(w/2-r)+r*cos(t),v+j*(h/2-r)+r*sin(t))
   if not out or math.dist(pt,out[-1])>.00999:out.append(pt)
 if math.dist(out[0],out[-1])<.01:out.pop()
 return out
def box(m,x,y,z,w,d,h,r=0,a=2,n=3):
 p=[x,y,z]*2;s=[w,d,h]*2
 extr(m,rect(*p[a+1:a+3],*s[a+1:a+3],r,(2 if r>1 else 1) if far else n),a,p[a]-s[a]/2,p[a]+s[a]/2)
 if not r and m!=V:blocks.append((group,tuple(round(p[i]-s[i]/2,6) for i in range(3)),tuple(round(p[i]+s[i]/2,6) for i in range(3))))
def disk(m,x,y,z,r,h,a=2,n=12):
 p=[x,y,z]*2
 extr(m,[(p[a+1]+r*cos(2*pi*i/n),p[a+2]+r*sin(2*pi*i/n)) for i in range(n)],a,p[a]-h/2,p[a]+h/2)
def panel(m,a,t,u,v,w,h,side=1,r=0):
 global group
 group+=1;poly(m,[at(a,i,j,t) for i,j in rect(u,v,w,h,r,1 if far else 3)][::side])
def mark(k,*p):
 if not far:anchors.setdefault(k,[]).append([round(x,3) for x in p])
def board(x,y,z,w,h,d=.14,side=-1,a=1):
 s=[w,d,h] if a==1 else [d,w,h]
 box(D,x,y,z,*s,0 if far else .08,a)
 for b in (both if not side else [side]):
  t=[x,y][a]+b*(d/2+.004)
  signs.append(([at(a,u,v,t) for u,v in (rect(z,x,h-.14,w-.14) if a else rect(y,z,w-.14,h-.14))][::b],a,b))
  if not far:
   if a:box(H,x,t,z+h/2-.033,w-.16,.018,.022)
   else:box(H,t,y,z+h/2-.033,.018,w-.16,.022)
def bar(m,p,q,w,d,a=0):
 # depth along a, strip in perpendicular plane
 u,v=(a+1)%3,(a+2)%3
 ang=math.atan2(q[v]-p[v],q[u]-p[u])
 x=-sin(ang)*w/2;y=cos(ang)*w/2
 extr(m,[(k[u]+i*x,k[v]+i*y) for k,i in [(p,-1),(q,-1),(q,1),(p,1)]],a,p[a]-d/2,p[a]+d/2)
def bolts(x,y,z,span,count=4,a=1,r=.026):
 for i in range(count):
  t=span*(i/(count-1)-.5)
  disk(S,x+t*a,y+t*(1-a),z,r,.022,a,6)
def slots(x,y,z,w,num=5,a=1):
 for i in range(num):
  box(D,x,y,z+i*.064,w if a else .024,.024 if a else w,.032)
def paint(x,y,w,d,z=.002,m=L):panel(m,2,z,x,y,w,d)
def profile():
 # traversal in Z,X, material per outgoing edge
 p=[(-1.4,-5.8,G),(-.66,-8,W),(.9,-8,W),(.9,-7.55,W),(.72,-7.55,H),(.62,-7.55,W),(.24,-7.55,G),(0,-7.4,D),(0,7.4,G),(.24,7.55,W),(.62,7.55,H),(.72,7.55,W),(.9,7.55,W),(.9,8,W),(-.66,8,G),(-1.4,5.8,G)]
 return p
def clean(faces,blocks):
 seen=set();out=[]
 for g,m,p in faces:
  key=tuple(sorted(p))
  if key in seen:continue
  seen.add(key)
  lo=list(map(min,zip(*p)));hi=list(map(max,zip(*p)))
  normal=(Vector(p[1])-Vector(p[0])).cross(Vector(p[2])-Vector(p[1])).normalized()
  for k in range(3):
   if hi[k]==lo[k]:hi[k]+=normal[k]*.0001;lo[k]=hi[k]
  if any(i!=g and a[0]<=lo[0] and a[1]<=lo[1] and a[2]<=lo[2] and b[0]>=hi[0] and b[1]>=hi[1] and b[2]>=hi[2] for i,a,b in blocks):continue
  def covered():
   for i,a,b,axis,points in hulls:
    if i==g or a[0]>lo[0] or a[1]>lo[1] or a[2]>lo[2] or b[0]<hi[0] or b[1]<hi[1] or b[2]<hi[2]:continue
    if all((u-x)*(pt[(axis+2)%3]+normal[(axis+2)%3]*.0001-y)-(v-y)*(pt[(axis+1)%3]+normal[(axis+1)%3]*.0001-x)>=-1e-8 for (x,y),(u,v) in zip(points,points[1:]+points[:1]) for pt in p):return True
   return False
  if not covered():out.append((g,m,p))
 return out
def mesh(name,faces):
 verts=[];fs=[];lookup={};mi=[];groups=[]
 for g,m,p in faces:
  f=[]
  for pt in p:
   key=(g,pt)
   if key not in lookup:lookup[key]=len(verts);verts.append(pt)
   f.append(lookup[key])
  fs.append(f);mi.append(m);groups.append(g)
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],fs);me.update()
 obj=bpy.data.objects.new(name,me);col.objects.link(obj)
 for m in sorted(set(mi)):me.materials.append(mats[m])
 indices=sorted(set(mi))
 for face,m in zip(me.polygons,mi):face.material_index=indices.index(m)
 me.set_sharp_from_angle(angle=math.radians(47))
 for p in me.polygons:p.use_smooth=True
 att=me.attributes.new('component','INT','FACE');att.data.foreach_set('value',groups)
 ref=me.attributes.new('outward','FLOAT_VECTOR','FACE')
 for index,(_,_,pts) in enumerate(faces):
  p=Vector(pts[0])
  ref.data[index].vector=sum(((Vector(u)-p).cross(Vector(v)-p) for u,v in zip(pts[1:-1],pts[2:])),Vector()).normalized()
 return me
def limits(faces):
 return [(min(c),max(c)) for c in zip(*(pt for _,_,pts in faces for pt in pts))]
U,U2,C,P,Y,F,O,Z,N=range(17,26)
for i,(name,h) in enumerate(zip('stone_warm stone_warm2 cloth_violet stone_white water_blue timber concrete_old glow_violet glow_gold'.split(),'d3bb92 b3966c 6c4fa0 eef0ea 5fb4e6 6b5240 8d8c9a bf85ff ffd371'.split())):
 m=bpy.data.materials.new(name);mats.append(m)
 c=[((int(h[k:k+2],16)/255+.055)/1.055)**2.4 for k in (0,2,4)]+[1]
 m.diffuse_color=c;p=m.node_tree.nodes.get('Principled BSDF').inputs;p['Base Color'].default_value=c
 if i>=7:p['Emission Color'].default_value=c;p['Emission Strength'].default_value=2
def lamp(*p):mark('lamp',*p)
def ring(m,x,y,z,r,t,d,a=0,n=24):
 p=[x,y,z]*2
 for j in range(4):
  def arc(radius):
   return [(p[a+1]+radius*cos((j*n//4+i)*2*pi/n),p[a+2]+radius*sin((j*n//4+i)*2*pi/n)) for i in range(n//4+1)]
  pts=arc(r)+arc(r-t)[::-1]
  extr(m,pts,a,p[a]-d/2,p[a]+d/2,True,[m]*(n//4)+[None]+[m]*(n//4)+[None])
def arch(m,x,y,z,r,t,d,n=12):
 def arc(q):return [(y+q*cos(i*pi/n),z+q*sin(i*pi/n)) for i in range(n+1)]
 extr(m,arc(r)+arc(r-t)[::-1],0,x-d/2,x+d/2)
parts=['bt_'+k for k in 'shelter lookout well milestone wall gate boat jetty crates antenna mill_a mill_b light house_a house_b house_c harbour station hall bridge_old ring'.split()]
colors=[C,M,D,Y]
def base(w,d):box(O,0,0,-.75,w,d,1.5)
def post(m,x,y,z,h,w=.17):box(m,x,y,z+h/2,w,w,h)
def beacon(x,y,z):
 if far:
  box(J,x,y,z+.244,.271,.271,.495)
  return
 lamp(x,y,z+.207)
 disk(J,x,y,z+.207,.123,.294,n=12)
 for h,r in [(.047,.181),(.376,.166),(.443,.091)]:disk(D,x,y,z+h,r,.097,n=12)
 for b in both:post(S,x+b*.11,y,z+.067,.32,.033)
def row(x,y,z,w,n,h,d=.19,a=1,pal=(U,P,U,U2)):
 for j in range(n):
  t=(j+.5)*w/n-w/2
  box(pal[(j+int(z*13))%len(pal)],x+t*a,y+t*(1-a),z,w/n-.014 if a else d,d if a else w/n-.014,h,.046,a,2)
def slab(m,x,y,z,w,d,h):
 box(m,x,y,z,w,d,h,0 if far else .066)
def seat(x,y,z):
 box(F,x,y,z+.437,1.98,.56,.126)
 box(W,x,y+.222,z+.73,1.953,.111,.47)
 for b in both:
  box(D,x+b*.74,y,z+.19,.118,.413,.38)
  if not far:
   box(S,x+b*.902,y,z+.68,.06,.53,.079,.034,0)
   post(S,x+b*.902,y-.2,z+.49,.196,.054)
 for j in (-1,0,1):
  mark('seat',x+.62*j,y,z+.5)
  if not far:
   for k in range(3):box(M,x+j*.65,y+.16,z+.59+.14*k,.621,.053,.106,.034,1)
def crate(x,y,z):
 slab(F,x,y,z+.329,.916,.754,.658)
 if far:return
 for b in both:
  for j in range(3):
   box(U2,x,y+b*.378,z+.133+.192*j,.84,.054,.157,.033,1,1)
   box(U2,x+b*.459,y,z+.133+.192*j,.053,.643,.158,.032,0,1)
  for i in both:post(F,x+i*.418,y+b*.348,z+.02,.663,.13)
  box(S,x,y+b*.411,z+.52,.294,.041,.062,.029,1)
def small():
 if k in ('shelter','crates'):
  stop=k=='shelter'
  base(6,3.4)
  for b in both:
   for i in both:
    x=b*2.58;y=i*1.24
    post(W if stop else F,x,y,0,2.82,.142)
    if not far:
     for z in (.156,2.59):slab(D,x,y,z,.243,.247,.31)
     bar(S,(x,y,2.143),(x-.63*b,y,2.81),.081,.107,1)
     for z in (.1,.212,2.56):bolts(x,y-.129,z,.124,2,1,.021)
  if stop:
   slab(W,0,0,2.92,6.33,3.81,.24)
   box(M,0,0,2.791,6.16,3.66,.062)
   box(V,0,1.24,1.451,5.04,.069,2.39)
   seat(-.38,.49,0)
   board(-.37,1.12,1.94,2.25,.862,.194)
   slab(W,1.816,.69,1.004,1.04,.866,2.008)
   box(D,1.816,.236,1.321,.941,.071,1.22)
   slab(D,-2,.18,.723,.62,.6,1.446)
   box(M,-2,-.123,1.041,.537,.064,.643)
   if not far:
    box(Q,-2,-.162,1.159,.376,.029,.22)
    for b in both:
     disk(H,-2+b*.13,-.169,.892,.079,.048,1)
     bar(R,(-2+b*.13,-.18,.892),(-2+b*.44,-.18,.23),.044,.047,1)
     bar(R,(-2+b*.44,-.18,.23),(-2+b*.38,-.18,1.23),.044,.064,1)
     box(W,-2+b*.307,-.141,1.26,.233,.161,.116,.041,1)
    for j in range(4):
     box(I,1.81,.16,.831+j*.265,.851,.15,.032)
     for i in range(6):disk([M,A,W,C][(i+j)%4],1.487+i*.131,.144,.954+j*.265,.052,.219,n=8)
    slots(1.8,.252,.127,.801)
    box(R,1.81,.24,.537,.693,.069,.203,.05,1)
    box(H,0,-1.44,2.73,4.6,.12,.067);lamp(0,-1.44,2.69)
    disk(P,-.98,.39,.58,.084,.16)
    disk(F,-.98,.39,.662,.065,.014)
  else:
   for b in both:
    bar(C,(0,0,3.43),(0,b*1.8,2.57),.122,6.18+.012*b)
    box(F,0,b*1.24,2.732,5.62,.21,.17)
    if not far:
     for j in range(19):box(C if j%5 else U, (j-9)*.322,b*1.788,2.427,.31,.128,.37,.115,1)
   for p in [(-1.98,.43,0),(-.95,.394,0),(.132,.422,0),(1.19,.465,0),(1.99,-.469,0),(-1.65,.467,.658 if far else .682)]:crate(*p)
   beacon(.15,.41,.658)
 elif k in ('jetty','lookout'):
  jet=k=='jetty';w,d=(3,12) if jet else (6,5)
  bottom=-4 if jet else -1.5
  box(F,0,0,-.162,w,d,.324)
  for b in both:
   x=b*(w/2-.164)
   box(W if not jet else U2,x,0,-.408,.29,d-.048,.26)
   if not jet:box(W,x,0,1.034,.166,d,.127)
   for j in range(5):
    y=(j-2)*(d-.48)/4
    disk(F,x,y,(bottom+.99)/2,.146,.99-bottom,n=6 if far else 12)
    if not far:
     for z in (.79,.92,-.619):disk(S,x,y,z,.163,.076)
     if jet and (j+b)%3==0:
      for i in range(4):disk(U2,x,y,.342+i*.052,.179,.048)
   if not far:
    for j in range(24):
     y=(j-11.5)*d/24
     if not jet:post(S,x,y,.04,.989,.041)
     disk(D,b*(w/2-.39),y,.061,.03,.019,n=6)
  if not far:
   for j in range(24):box(U2 if j in (3,4,19) else F,0,(j-11.5)*d/24,.029,w-.023,d/24-.013,.058,.023,0,1)
  if jet:beacon(1.336,5.76,.99)
  else:
   box(W,0,2.26,1.03,5.6,.144,.132)
   if not far:
    for i in range(-12,13):post(S,i*.21,2.26,.042,.968,.052)
   for b in both:
    x=b*1.61
    disk(W,x,1.43,.661,.112,1.322,n=8 if far else 16)
    disk(D,x,1.48,1.391,.163,.976,1,8 if far else 16)
    if not far:
     for z,r in [(.12,.315),(.23,.19),(1.12,.164),(1.21,.171)]:disk(S,x,1.43,z,r,.122)
     for y,r in [(1.02,.172),(1.61,.19),(1.87,.218),(1.978,.21)]:disk(A,x,y,1.391,r,.084,1)
     disk(Y,x,2.024,1.391,.16,.027,1)
     disk(M,x,.92,1.391,.108,.17,1)
   beacon(-2.836,-2.26,1.098)
 elif k=='wall':
  base(6,.691)
  box(O,0,0,.664,6,.613,1.328)
  if far:box(U,0,0,1.4015,6,.788,.147)
  else:
   for b in both:
    for j,n in enumerate([9,11,8,10,12]):row(0,b*.308,.137+j*.268,6,n,.258,.124)
   row(0,0,1.38,6,13,.19,.788)
   beacon(1.38,0,1.475)
 elif k in ('gate','milestone'):
  gate=k=='gate'
  for x in ([-2.18,2.18] if gate else [0]):
   slab(O,x,0,-.75,1.274,1.11,1.5)
   h=1.85 if gate else 2.42
   box(P,x,0,h/2,1.09,.911,h,.158)
   slab(U,x,0,h+.092,1.224,1.027,.184)
   if not far:
    for z in (.174,h-.158):slab(U2,x,0,z,1.16,.983,.227)
    for b in both:
     for j in range(4):disk(S,x+b*.41,-.474,.492+j*.276,.05,.061,1,8)
  if gate:
   for j in range(4):box(F,0,0,.29+j*.34,3.42,.171,.19)
   for b in both:
    post(F,b*1.47,-.119,.129,1.321,.174)
    bar(U2,(b*1.468,.116,.23),(0,.116,1.32),.149,.117+.006*b,1)
    if not far:
     for j in range(4):
      box(S,b*1.47,-.216,.29+j*.34,.341,.035,.095)
      bolts(b*1.47,-.239,.29+j*.34,.236,3)
     for z in (.37,1.29):disk(D,b*1.622,-.17,z,.077,.296)
   if not far:
    for b in both:
     for j in range(5):
      slab(U,b*2.18,0,.429+j*.265,1.119,.945,.24)
      disk(U2,b*2.18,-.491,.429+j*.265,.067,.062,1)
     for i in both:post(F,b*.678,i*.095,.227,1.13,.111)
   beacon(-2.18,0,2.034)
  else:
   for j,m in enumerate(colors):
    z=.641+.371*j
    if m==D:box(C,0,-.457,z,.688,.061,.312,.111,1)
    box(m,0,-.47,z,.623,.091,.26,.103,1)
    if not far:
     for b in both:
      disk(A,b*.236,-.516,z,.038,.022,1,8)
      box(m,b*.547,0,z,.046,.67,.14,.053,0)
     box(m,0,.454,z,.632,.056,.246,.092,1)
   if not far:
    for z in (.079,.325,2.084,2.374):box(S,0,0,z,1.126,.957,.053,.147,n=6)
    for j in range(12):disk(U2,.349*cos(j*pi/6),.349*sin(j*pi/6),2.626,.059,.052,n=8)
    for b in both:
     for j in range(7):
      disk(A,b*.566,0,.498+j*.22,.061,.059,0,10)
      disk(S,b*.598,0,.498+j*.22,.031,.023,0,8)
    beacon(0,0,2.604)
 elif k=='well':
  disk(O,0,0,-.75,1.45,1.5,n=12 if far else 32)
  ring(U,0,0,.501,1.25,.356,1.002,2,12 if far else 32)
  disk(Y,0,0,.119,.95,.188,n=12 if far else 32)
  for b in both:
   post(F,b*1.086,0,.96,2.17,.168)
   bar(C,(0,0,3.144),(0,b*1.348,2.39),.158,3.02+.017*b)
   if not far:
    for j in range(6):box(D,0,b*(.091+j*.225),3.182-j*.126,3.06,.081,.074)
    bar(F,(b*1.086,0,1.956),(b*1.086,b*.876,2.65),.101,.118)
  disk(F,0,0,1.927,.118,2.73,0,8 if far else 16)
  if far:box(F,1.48,0,1.51,.502,.081,.087);box(S,1.34,0,1.71,.131,.09,.43)
  if not far:
   masonry(1.244,.013,4,.25,16)
   ring(P,0,0,1.029,1.347,.526,.127,2,32)
   for z in (1.27,1.43,2.17):
    for b in both:disk(S,b*1.086,0,z,.138,.061)
   for j in range(8):disk(U2,-.166+j*.044,0,1.927,.16,.041,0)
   disk(U2,0,-.14,1.314,.022,1.21,n=8)
   disk(F,0,-.14,.633,.191,.306)
   for z in (.535,.764):disk(S,0,-.14,z,.2,.046)
   disk(A,1.374,0,1.927,.177,.085,0)
   box(S,1.41,0,1.71,.073,.083,.437)
   disk(F,1.56,0,1.51,.048,.342,0)
 elif k=='boat':boat()
 else:mast()
def masonry(r,z,rows,h,n):
 for j in range(rows):
  for i in range(n):
   a=(i+j*.5)*2*pi/n
   angles=[a+(u-1)*.963*pi/n for u in range(3)]
   pts=[(q*cos(t),q*sin(t)) for q,ts in [(r+.052,angles),(r-.087,angles[::-1])] for t in ts]
   extr([U,U2,U,P,U][(j*3+i)%5],pts,2,z+j*h,z+(j+1)*h-.015)
def boat():
 base(1.43,3.28)
 box(F,0,0,.084,1.24,3.11,.168,.21)
 for b in both:
  for j in range(4):
   for side in both:
    for i in range(3):
     if far and j>0:continue
     def pt(k,l):
      return (side*(.52+.108*l)*[1,.961,.66,.06][k],b*k*(.55+.062*l),.139+l*.166+k*k*.023)
     global group
     group+=1
     t=j+1 if not far else 4
     poly(F if j!=3 else M,[pt(i,j),pt(i+1,j),pt(i+1,t),pt(i,t)][::side*b])
     if not far:
      for level in [j,t] if t==4 else [j]:
       a,c=pt(i,level),pt(i+1,level)
       def inset(p):return (p[0]-.058*side,p[1],p[2]+.008)
       group+=1;poly(U2,[a,c,inset(c),inset(a)][::side*b])
      group+=1;poly(U2,[inset(pt(i,j)),inset(pt(i+1,j)),inset(pt(i+1,t)),inset(pt(i,t))][::-side*b])
  for j in range(1 if far else 4):
   t=4 if far else j+1
   def bow(u,l):return (u*(.52+.108*l)*.06,b*3*(.55+.062*l),.346+l*.166)
   group+=1
   poly(F,[bow(-1,j),bow(1,j),bow(1,t),bow(-1,t)][::-b])
  if not far:
   box(F,0,b*1.054,.59,1.501,.283,.103,.036)
   mark('seat',0,b*1.054,.637)
   for i in range(9):
    x=b*(.069+i*.059)
    box(U2,x,0,.183,.05,2.971,.041,.018,0,1)
   for i in range(-3,4):
    y=i*.456
    box(S,b*(.916-.081*max(0,abs(i)-1)),y,.792+.009*i*i,.233,.072,.147)
   disk(F,b*.321,0,.678,.042,3.812,1)
   box(U2,b*.321,b*1.91,.681,.201,.814,.074,.091)
   for i in range(5):disk(A,b*.321,b*(.56+i*.053),.692,.059,.045,1)
 if not far:
  for i in range(6):ring(U2,0,0,.222+i*.04,.335+.002*i,.049,.04,2,16)
  for i in range(6):
   y=(i-2.5)*.477
   for b in both:
    bar(F,(b*.518,y,.151),(b*.893,y,.805),.072,.079,1)
    disk(A,b*.85,y,.727,.039,.099,0,8)
def mast():
 base(2.62,2.62)
 slab(W,0,0,.611,1.7,1.62,1.222)
 disk(S,0,0,7.42,.132,12.84,n=8 if far else 16)
 disk(K,0,0,13.901,.108,.198)
 lamp(0,0,14)
 for b in both:
  bar(S,(b*.757,0,1.19),(b*.109,0,11.76),.091,.11,1)
  box(W,b*.485,0,11.546,.914,.128,.166)
  slab(W,b*.91,0,11.73,.211,.29,2.43)
  if not far:
   for j in range(13):
    t=1.22+j*.78
    bar(D,(b*(.77-.048*j),0,t),(0,0,t+.69),.059,.077+.002*j+.001*b,1)
    disk(W if j%3 else M,0,0,t,.174,.108)
   for j in range(5):disk(D,b*.913,0,10.91+j*.391,.187,.085)
 if not far:
  for b in both:
   for j in range(9):
    disk(S,b*.856,0,.174+j*.102,.049,.069,0,8)
    box(G,b*.855,0,.174+j*.102,.056,1.15,.061,.028,0)
  slots(0,-.817,.28,1.227,9)
  box(M,0,-.831,1.049,1.42,.07,.119)
  for j in range(8):disk(A,0,0,12.19+j*.2,.153,.058)
def tower():
 light=k=='light';modern=k=='mill_a'
 if modern:
  disk(O,0,0,-.75,2.13,1.5,n=12 if far else 32)
  disk(W,0,0,9.015,.799,18.03,n=12 if far else 32)
  slab(W,0,.24,18,2.24,4.41,1.986)
  if far:beacon(0,1,18.993)
  if not far:
   for j in range(24):
    z=3.21+j*.482
    disk(S,0,.883,z,.033,.539,0,8)
    for i in both:disk(D,i*.235,.793,z,.041,.227,1,8)
   for j in range(12):
    z=.32+j*1.428
    disk(G,0,0,z,.85,.119,n=32)
    for i in range(12):disk(S,.832*cos(i*pi/6),.832*sin(i*pi/6),z+.077,.042,.061,n=6)
   for b in both:
    for j in range(11):box(S,b*1.12,.556+j*.123,18,.041,.056,.812,.024,0)
   disk(M,0,0,1.21,.848,.344,n=32)
   beacon(0,1,18.993)
   box(G,0,-.726,1.294,1.78,.316,2.588)
   door(0,-.851,0)
   for i in range(16):disk(D,1.14*cos(i*pi/8),1.14*sin(i*pi/8),.109,.139,.218,n=10)
 elif light:
  box(O,0,0,-.75,6,6,1.5,.81)
  box(W,0,0,9.07,5,5,18.14,.78,n=6)
  slab(W,0,0,18.31,7,7,.422)
  disk(V,0,0,20.31,2.077,3.6,n=12 if far else 32)
  disk(D,0,0,22.257,2.482,.33,n=12 if far else 32)
  disk(W,0,0,22.65,1.791,.46,n=12 if far else 32)
  disk(A,0,0,23.411,.182,1.178)
  disk(J,0,0,20.337,.862,2.71,n=12 if far else 32)
  disk(M,0,0,18.772,2.146,.526,n=12 if far else 32)
  lamp(0,0,20.4)
  for b in both:
   for a in range(2):
    x=3.28*b*a;y=3.28*b*(1-a)
    box(S,x,y,19.628+a*.011,.086 if a else 6.65,6.65 if a else .086,.092)
    for j in range(3 if far else 17):
     t=-3+j*(3 if far else .375)
     post(W,x+t*(1-a),y+t*a,18.515,1.11,.083)
    if not far:
     box(S,x,y,19.087+a*.011,.071 if a else 6.62,6.62 if a else .071,.06)
     for j in range(6):
      z=3.5+j*2.397
      box(D,b*2.5*a,b*2.5*(1-a),z,.166 if a else .761,.761 if a else .166,1.401,.134,a^1)
      box(J if j==4 else V,b*2.586*a,b*2.586*(1-a),z,.055 if a else .584,.584 if a else .055,1.224,.098,a^1)
      box(S,b*2.633*a,b*2.633*(1-a),z,.058 if a else .61,.61 if a else .058,.085)
  if not far:
   for b in both:
    for i in range(15):
     t=(i-7)*.431
     for a in range(2):
      x,y=(t,b*3.29) if a else (b*3.29,t)
      disk(D,x,y,18.581,.097,.133,n=10)
      disk(A,x,y,18.669,.057,.059,n=8)
   door(0,-2.5,0)
   for j in range(16):post(W,2.051*cos(j*pi/8),2.051*sin(j*pi/8),18.99,3.14,.102)
   for j in range(7):disk(N,0,0,19.316+j*.336,.906,.095,n=32)
   for z in (.264,2.439,15.743,16.281,17.841):box(M if z>15 else G,0,0,z,5.136,5.136,.24,.84,n=6)
 else:
  disk(O,0,0,-.75,3.42,1.5,n=16 if far else 48)
  disk(U,0,0,5.14,3,10.28,n=16 if far else 48)
  for j in range(8):disk(C,0,0,10.4675+j*.435,3.464-.413*j,.455,n=12 if far else 40)
  disk(A,0,0,13.827,.251,.346)
  if not far:
   masonry(3,0,20,.513,24)
   door(0,-3.027,0)
   for j in range(8):
    x=3.067*cos(j*pi/4);y=3.067*sin(j*pi/4)
    disk(D,x,y,5.81,.277,1.279)
    disk(U2,x,y,5.14,.332,.143)
 if not light:rotor(modern)
def rotor(modern):
 global hub,split
 h=18 if modern else 8;y=-2.68 if modern else -4.19
 hub=(0,y,h)
 disk(S,0,y/2,h,.376,-y+.14,1)
 split=group
 disk(W if modern else F,0,y,h,.768,.788,1,12 if far else 32)
 disk(M if modern else A,0,y-.415,h,.455,.129,1)
 for i in range(3 if modern else 4):
  t=i*2*pi/(3 if modern else 4)
  def p(r,w):return (h+r*cos(t)-w*sin(t),r*sin(t)+w*cos(t))
  def blade(m,pts,d,a=0):extr(m,[p(*pt) for pt in pts],1,y+a-d/2,y+a+d/2)
  if modern:
   blade(W,[(.5,-.21),(2,-.58),(7.82,-.07),(8,.086),(2.42,.491),(.5,.217)],.294)
   if not far:
    blade(M,[(6.46,-.18),(7.21,-.109),(7.21,.122),(6.46,.183)],.032,-.151)
    for j in range(3):blade(S,[(1+j*.18,-.23),(1.09+j*.18,-.23),(1.09+j*.18,.25),(1+j*.18,.25)],.056,-.144)
  else:
   blade(F,[(.46,-.13),(5.96,-.13),(5.96,.13),(.46,.13)],.212)
   blade(U2 if i==2 else U,[(1.26,.1),(5.83,.1),(5.83,1.231),(1.26,1.231)],.069)
   if not far:
    for j in range(11):
     r=1.237+j*.448
     blade(F,[(r,.06),(r+.084,.06),(r+.084,1.32),(r,1.32)],.095,-.069)
    blade(F,[(1.22,1.16),(5.871,1.16),(5.871,1.26),(1.22,1.26)],.144)
 if not far:
  for j in range(12):disk(S,.612*sin(j*pi/6),y-.405,h+.612*cos(j*pi/6),.059,.056,1,8)
def door(x,y,z):
 mark('door',x,y,z)
 box(F,x,y-.04,z+1.14,1.298,.193,2.28,.087,1)
 if far:return
 for b in both:box(U2,x+b*.737,y-.069,z+1.18,.206,.234,2.36)
 box(P,x,y-.071,z+2.351,1.89,.306,.221,.048)
 for j in range(7):box(U2,x+(j-3)*.173,y-.143,z+1.112,.154,.046,2.131)
 for h in (.332,1.76):box(S,x,y-.169,z+h,1.16,.043,.084)
 disk(A,x+.402,y-.201,z+1.098,.082,.084,1)
 beacon(x-.639,y-.12,z+2.46)
def cottage():
 shed=k=='harbour'
 w,d,h,x,y,dx,m={'house_a':(8,5.6,3.41,0,0,-1.36,C),'house_b':(6.61,6.45,5.91,0,0,.91,U2),'house_c':(10,4.84,3.07,0,0,1.68,T),'harbour':(5,3.68,2.96,-7,1.69,0,F)}[k]
 side=-1 if k=='house_c' else 1
 if not shed:
  base(w,d)
  box(O,side*(w/2+1.16),.33,-.75,2.32,d-.74,1.5)
 front=y-d/2
 box(U if k!='house_b' else P,x,y,h/2,w,d,h)
 rise=1.28 if shed else 2.28 if k=='house_b' else 1.691
 extr(P,[(front,h),(y+d/2,h),(y,h+rise)],0,x-w/2,x+w/2)
 def slope(b,t):return (x,y+b*t,h+rise+.062-t*rise*2/d)
 for b in both:
  bar(m,slope(b,0),slope(b,d/2+.43),.192,w+.81+b*.012)
  if not far:
   for i in both:bar(F,(x+i*(w/2+.22),*slope(b,.097)[1:]),(x+i*(w/2+.22),*slope(b,d/2+.428)[1:]),.261,.171+b*.017)
   for j in range(10):
    _,u,v=slope(b,(j+.58)*(d/2+.42)/10)
    box(m,x,u,v+.091,w+.846,.129,.097,.044,0)
   for j in range(6 if shed else 10):
    row(x+b*w/2,y,.208+j*.394,d,7,.379,.126,0)
 door(x+dx,front,0)
 if not shed:
  slab(U2,-side*w*.324,.72,h+1.29,.898,.883,2.58)
  slab(P,-side*w*.324,.72,h+2.659,1.062,1.041,.158)
  u=side*(w/2+2.396)
  bar(m,(side*w/2,.33,2.926),(u,.33,2.267),.186,d-.464,1)
  for b in both:post(F,u-side*.213,.33+b*(d/2-.553),0,2.34,.177)
  if not far:
   crate(u-side*.88,.23,0)
   if k=='house_c':crate(u-side*.79,1.105,0)
   if k=='house_a':beacon(u-side*.89,.23,.658)
   if k=='house_b':box(M,u-side*.213,.33,1.012,.14,d-.98,.087)
   for i in range(3):row(-side*w*.324,.278,h+1.91+i*.205,.87,3,.187,.09)
 if not far:
  for b in both:
   for j in range(5):
    row(x,y+b*d/2,.173+.337*j,w,int(w*1.22),.326,.103)
   for j in range(7):
    for i in both:slab(P,x+i*(w/2-.114),y+b*(d/2-.107),.224+j*.434,.48 if j%2 else .409,.418,.416)
  windows={'house_a':[(-3,1.78),(.76,1.71),(2.83,1.71)],'house_b':[(-1.76,1.69),(-1.76,4.37),(.098,4.37),(1.96,4.37)],'house_c':[(-3.71,1.46),(-1.22,1.67),(3.75,1.56)],'harbour':[(-1.558,1.55),(1.558,1.55)]}
  for xx,z in windows[k]:
   u=x+xx
   box(F,u,front-.089,z,1.084,.192,1.367)
   box(J if k=='house_b' and z>4 and xx<0 else D,u,front-.196,z,.924,.044,1.224)
   box(P,u,front-.19,z-.728,1.24,.344,.126)
   box(U,u,front-.232,z,.064,.056,1.23)
   box(U,u,front-.237,z,.92,.055,.058)
   for b in both:
    box(M if k=='house_a' else F,u+b*.749,front-.064,z,.336,.139,1.317)
    for j in range(9):box(S if shed else U2,u+b*.749,front-.15,z-.534+.133*j,.316,.079,.084,.027,1,1)
 if far:
  for xx,z in {'house_a':[(-3,1.78),(.76,1.71),(2.83,1.71)],'house_b':[(-1.76,1.69),(-1.76,4.37),(.098,4.37),(1.96,4.37)],'house_c':[(-3.71,1.46),(-1.22,1.67),(3.75,1.56)],'harbour':[(-1.558,1.55),(1.558,1.55)]}[k]:
   box(J if k=='house_b' and z>4 and xx<0 else D,x+xx,front-.089,z,1.084,.192,1.367)
   for b in both:box(M if k=='house_a' else F,x+xx+b*.749,front-.064,z,.336,.139,1.317)
def harbour():
 box(O,0,1,-.75,24,6,1.5)
 for b in both:box(G,b*7,-3,-.75,10,2,1.5)
 for j in range(8):
  h=1.5-j*.18
  box(P,0,-2.125-j*.25,h/2-1.5,4,.25,h)
 cottage()
 for x in (-11,-5,4,10):
  disk(D,x,-3.423,.31,.193,.62,n=8 if far else 16)
  disk(A,x,-3.423,.617,.312,.126,n=8 if far else 16)
  if not far:
   disk(S,x,-3.423,.083,.39,.166)
   for j in range(6):disk(D,x+.285*sin(j*pi/3),-3.423+.285*cos(j*pi/3),.17,.046,.066,n=6)
 disk(S,7,0,.283,1.24,.566,n=12 if far else 32)
 post(W,7,0,.566,4.891,.72)
 bar(A,(7,0,4.87),(7,-5.83,6.14),.426,.53)
 bar(S,(7,0,2.66),(7,-3.31,5.56),.169,.201)
 disk(D,7,-5.71,4.69,.042,2.891,n=8)
 disk(A,7,-5.71,3.3,.183,.22,0)
 if not far:
  for j in range(7):row(0,4,-1.391+j*.21,24,19,.201,.11)
  for b in both:
   for j in range(4):row(b*7,-3.988,-1.318+j*.37,10,9,.354,.141)
  for x in (1,2.074,3.149):crate(x,.37,0)
  beacon(3.15,.37,.658)
def station():
 base(20,10)
 box(P,0,0,2.362,19.2,9.22,4.724)
 arch(W,0,0,4.615,4.99,.268,19.99,12 if far else 32)
 for b in both:
  extr(V,[(4.71*cos(j*pi/20),4.615+4.71*sin(j*pi/20)) for j in range(21)],0,b*9.589-.09,b*9.589+.09)
  for i in range(7):
   x=(i-3)*2.843
   box(W,x,b*4.739,2.31,.28,.348,4.62)
   if not far:
    arch(G,x,0,4.61,5,.249,.202,32) if b==1 else None
    box(S,x,b*4.813,.321,.439,.344,.642,.041)
    box(H,x,b*4.911,2.48,.131,.048,3.24)
  for i in range(6):
   x=(i-2.5)*2.843
   box(D,x,b*4.642,2.46,2.43,.129,3.03)
   if not far:
    for j in range(4):
     box(V,x-.876+j*.584,b*4.724,2.443,.519,.047,2.832)
     box(S,x,b*4.759,1.37+j*.713,2.35,.074,.057)
    box(U,x,b*4.723,.928,2.54,.259,.159)
 if not far:
  for b in both:
   door(b*1.421,-4.756,0)
   for j in range(8):row(b*9.618,0,.259+j*.496,9,9,.47,.124,0)
  for j in range(7):
   bar(T,(-9+j*.46,-4.836,4.56-j*.36),(-8.54+j*.46,-4.836,4.2-j*.36),.063,.368+.003*j,1)
   x=-9.31+j*.58
   bar(F,(x,-4.839,0),(x+.34,-4.839,3.1+.22*j),.118,.313+j*.004,1)
   for i in range(14):
    box(M if (i+j)%4 else D,x+.19+.191*sin(i*4+j),-4.919,.24+i*(.206+.012*j),.401,.131+i*.003+j*.004,.249,.121,1,2)
 board(0,-4.81,3.311,5.17,1.017,.313)
 disk(D,0,-4.399,5.117,1.251,.78,1,16 if far else 48)
 disk(U,0,-4.809,5.117,1.098,.081,1,16 if far else 48)
 if not far:
  for j in range(12):disk(A,.928*sin(j*pi/6),-4.868,5.117+.928*cos(j*pi/6),.067,.063,1,8)
  for x,z in [(.721,5.442),(-.162,5.89)]:bar(D,(0,-4.921,5.117),(x,-4.921,z),.09,.156 if x>0 else .17,1)
  lamp(0,-4.99,3.79)
def ruin():
 duel=k=='ring';z=-.57 if duel else 0
 disk(O,0,0,(-1.5+z)/2,8,1.5+z,n=(12 if far else 48) if duel else (16 if far else 64))
 if duel:
  for j in range(3):ring(P if j!=1 else U,0,0,-.94+j*.095,8.51+j*.51,.51,1.12+j*.19,2,12 if far else 48)
 if not far:
  if duel:
   for j in range(48):
    t=j*pi/24
    x=8.256*cos(t);y=8.256*sin(t)
    disk(U2,x,y,-.374,.152,.047,n=10)
    disk(colors[j//12],x,y,-.341,.092,.026,n=8)
  for j in range(6):
   ring(P if j%2==0 else U,0,0,z+.017,7.91-j*1.22,1.192,.034,2,48)
  disk(P,0,0,z+.019,.59,.038,n=48)
  for r in (1.83,5.481,7.811):ring(A,0,0,z+.042,r,.068,.022,2,48)
 count=4 if duel else 8
 for j in range(count):
  a=j*2*pi/count
  x=6.51*cos(a);y=6.51*sin(a)
  h=[1.19,3.76,2.35,1.84][j] if duel else (6 if j<=4 else [2,3.4,1.69][j-5])
  slab(U,x,y,z+.209,1.611,1.611,.418)
  disk(P,x,y,z+.209+h/2,.539,h-.414,n=8 if far else 20)
  if not far:
   for i in range(int(h/.47)):
    disk(U2,x,y,z+.43+i*.47,.556,.046,n=20)
   for i in range(12):disk(U,x+.518*cos(i*pi/6),y+.518*sin(i*pi/6),z+h*.5+.1,.055,h-.77,n=6)
   disk(A,x,y,z+.523,.638,.142,n=20)
  if h==6:slab(U,x,y,5.89,1.521,1.511,.456)
  if j==0:beacon(x,y,z+h+.118 if not duel else z+h)
 if not duel:
  for i in range(4):
   t=i*pi/2;x=2.7*cos(t);y=2.7*sin(t)
   slab(P,x,y,.325,1.207,1.21,.65)
   slab(colors[i],x+.51*cos(t),y+.51*sin(t),1.141,.257 if i%2==0 else 1.208,1.208 if i%2==0 else .257,1.068)
   mark('seat',x,y,.65)
  if not far:
   for i in range(9):
    a=pi*(1.128+i*.087)
    r=5.082+.421*cos(3*i)
    x=r*cos(a);y=r*sin(a)
    pts=[(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in [(-.487,-.433),(.252,-.591),(.612,-.103),(.464,.474),(-.288,.562),(-.51,.149)]]
    extr(P if i%3 else U,pts,2,z+.024,.28+.191*(i%3))
  global group
  n=10 if far else 32;v=4 if far else 12
  for j in range(n):
   group+=1
   def pt(i,l,r):
    a=i*pi/n;t=l*1.482/v
    return (r*cos(a)*cos(t),r*sin(a)*cos(t),6.045+r*sin(t))
   top=v if far or 2<j<n-3 else v-2-j%3
   for l in range(top):
    for r in (6.31,6.739):poly(P if l%4 else U,[pt(j,l,r),pt(j+1,l,r),pt(j+1,l+1,r),pt(j,l+1,r)][::1 if r>6.5 else -1])
    for i in (j,j+1):
     if i in (0,n) or (not far and l>=v-4 and (i<4 or i>n-4)):poly(U,[pt(i,l,6.31),pt(i,l,6.739),pt(i,l+1,6.739),pt(i,l+1,6.31)][::1 if i==0 else -1])
   for l in (0,top):poly(U,[pt(j,l,6.31),pt(j+1,l,6.31),pt(j+1,l,6.739),pt(j,l,6.739)][::1 if l==0 else -1])
def bridge():
 for x in (-14,-5,5,14):
  box(O,x,0,.44,2,4.4,3.88)
  slab(U,x,0,2.37,1.977,4.71,.32)
  if not far:
   for b in both:
    for j in range(8):row(x,b*2.194,-1.266+j*.449,1.986,3,.431,.156)
 for x in (-9.5,9.5):
  n=8 if far else 32
  pts=[(2.486+3.53*sin(j*pi/n),x-3.53*cos(j*pi/n)) for j in range(n+1)]+[(6.971,x+5.47),(6.971,x-5.47)]
  extr(G,pts[::-1],1,-2,2)
  box(P,x,0,7.04,10.99,4.27,.166)
  for b in both:
   box(U,x,b*1.944,7.434,10.96,.306,.639)
   if not far:
    for j in range(23):
     q=[(2.481+r*sin(t*pi/23),x+r*cos(t*pi/23)) for r,t in [(3.51,j+.018),(3.51,j+.982),(4.182,j+.982),(4.182,j+.018)]]
     extr(U if j%3 else P,q,1,b*2.026-.146,b*2.026+.146)
    row(x,b*1.944,7.812,10.981,13,.154,.476)
    for j in range(8):box(U2,x-4.763+j*1.36,b*2.036,6.872,1.35,.104,.166)
 beacon(-4.5,-1.94,7.751 if far else 7.89)
def make():
 if k in ('mill_a','mill_b','light'):tower()
 elif k.startswith('house'):cottage()
 elif k=='station':station()
 elif k=='harbour':harbour()
 elif k in ('ring','hall'):ruin()
 elif k=='bridge_old':bridge()
 else:small()
for part in parts:
 k=part[3:]
 for far in (False,True):
  name=part+('_far' if far else '')
  col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col)
  group=0;split=10**7;faces=[];hulls=[];blocks=[];anchors={};signs=[]
  make()
  faces=clean(faces,blocks)
  if k=='wall' and not far:
   faces=[(g,m,[(math.copysign(3,x) if abs(x)>2.992 and g>102 else x,y,z) for x,y,z in ps]) for g,m,ps in faces]
  # shared world envelope including fittings
  src=limits(faces)
  if not far:
   dst=src[:]
   if k=='bridge_old':dst[0]=(-15,15)
   if k=='station':dst[:2]=[(-10,10),(-5,5)]
  def fit(p):
   return tuple(round(lo+(v-a)*(hi-lo)/(b-a),6) for v,(lo,hi),(a,b) in zip(p,dst,src))
  faces=[(g,m,[fit(p) for p in pts]) for g,m,pts in faces]
  anchors={tag:[fit(pt) for pt in ps] for tag,ps in anchors.items()}
  if split<10**7:hub=fit(hub)
  me=mesh(name,[f for f in faces if f[0]<=split])
  if split<10**7:
   blade='blades_'+name
   mesh(blade,[(g,m,[tuple(Vector(p)-Vector(hub)) for p in ps]) for g,m,ps in faces if g>split])
   bpy.data.objects[blade].location=hub
  for j,(pts,a,b) in enumerate(signs):
   pts=[tuple(fit([v-(.004*b if i==a else 0) for i,v in enumerate(p)])[q]+(.004*b if q==a else 0) for q in range(3)) for p in pts]
   sg=mesh('sign_%s_%02d'%(name,j+1),[(0,B,pts)])
   uv=sg.uv_layers.new()
   for i,p in enumerate(pts):
    u=[q[1-a]*(-b if a else b) for q in pts];v=[q[2] for q in pts]
    uv.data[i].uv=((u[i]-min(u))/(max(u)-min(u)),(v[i]-min(v))/(max(v)-min(v)))
  col['anchors']=json.dumps(anchors)
  if far:
   for m in bpy.data.objects[part].data.materials:
    if m.name not in me.materials:me.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('BETWEEN.blend'),compress=True)
