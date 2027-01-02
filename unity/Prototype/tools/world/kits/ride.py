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
parts='rt_plain rt_sea rt_hall rt_gallery rt_works rt_crest_D rt_crest_F rt_crest_X rt_crest_R rt_mouth su_pass su_sea su_cave su_cross su_old li_ring li_buoy'.split()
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
def roof(m,y,d,o,t,leg=False):
 def line(k):
  q=[(6+(3+k)*sin(i*pi/10),6+(3+k)*cos(i*pi/10)) for i in range(6)]
  if leg:q=[(0,9+k)]+q
  return q+[(z,-x) for z,x in q[::-1]]
 extr(m,line(o)+line(o+t)[::-1],1,y-d/2,y+d/2,d<24)
def road():
 p=profile();extr(W,[(z,x) for z,x,m in p],1,-12,12,False,[m for z,x,m in p])
 for b in both:
  paint(b*7.12,0,.14,24);paint(b*.13,0,.1,24)
  for y in (-9,-3,3,9):paint(b*3.62,y,.12,3)
  box(G,b*8.62,0,-.23,1.24,24,.46)
def bike():
 sea=part=='rt_sea';hall=part=='rt_hall';gal=part=='rt_gallery';mouth=part=='rt_mouth'
 style=part[-1] if 'crest' in part else ''
 mat=V if sea else O if style=='X' else P if style=='R' else U if style=='D' else G
 if stage==0:
  road()
  roof(mat,0,24,0,.24)
  for b in both:
   if b==1 and (hall or gal):
    for i in both:box(W,9.12,i*11.5,3,.24,1,6)
   else:box(mat,b*9.12,0,3,.24,24,6)
   box(H,b*4,0,8.94,.19,24,.12)
   for y in (-9,-3,3,9):lamp(b*4,y,8.84)
  if mouth:roof(W,11.3,1.38,-.44,.45,True)
  elif far:
   for y in (-9,-3,3,9):roof(U2 if style=='D' else W,y,.24,-.21,.22,True)
 if stage==1:
  for y in (-9,-3,3,9):
   roof(U2 if style=='D' else W,y,.32,-.22,.23,True)
   roof(A if style in ('D','R') else S,y,.085,-.245,.032,True)
   for b in both:
    x=b*8.79
    box(D,x,y,.45,.39,.65,.9,.08)
    box(M,x,y,.86,.42,.67,.09,.08)
    box(W,x,y,3.42,.31,.46,4.93,.065)
    box(H,x-b*.16,y,3.7,.046,.189,3.92,.075,0)
    for z in (1.26,5.82):box(S,x,y,z,.36,.53,.133,.054)
    for k in range(3):
     box(D,b*(4.49+k*.48),y,8.759,.344,.29,.104,.044)
     box(I,b*(4.49+k*.48),y,8.697,.248,.17,.035,.054)
  for b in both:
   box(S,b*8.27,0,.137,.401,23.98,.274)
   for j in range(12):
    y=-11+j*2
    box(D,b*8.258,y,.28,.31,1.93,.026)
    box(J,b*8.258,y,.302,.127,.61,.026)
    if not (b==1 and (gal or hall)) and not sea:
     box(W,b*8.981,y,1.156,.054,1.972,1.84,.064,0)
 if stage==2:
  for b in both:
   for y in (-9,-3,3,9):
    for z in (.29,.63,1.25,5.82):
     bolts(b*(8.59 if z<1 else 8.609),y,z,.28,3,0,.038)
   for j in range(12):
    y=-11+j*2
    box(S,b*7.548,y,.46,.032,.4,.108)
    box(I,b*7.522,y,.46,.025,.21,.058)
 if hall:concourse()
 if gal:
  for y in (-8.25,-2.75,2.75,8.25):
   if stage==0:
    arch(W,9,y,3.28,2.75,.42,.48,6 if far else 16)
    for i in both:box(W,9,y+2.54*i,1.64,.48,.42,3.28)
    n=6 if far else 16
    pts=[(y-2.75*cos(pi*j/n),3.28+2.75*sin(pi*j/n)) for j in range(n+1)]
    extr(G,pts+[(y+2.75,6.07),(y-2.75,6.07)],0,8.95,9.21)
   if stage==1:
    arch(M,8.75,y,3.28,2.61,.084,.052,16)
    for j in range(9):box(S,9,y-2+j*.5,1.06,.068,.064,.94)
    box(W,9,y,1.52,.21,5.5,.105);box(G,9,y,.32,.22,5.5,.64)
 if sea and stage==1:
  for b in both:
   for z in (1.12,5.69):box(W,b*8.977,0,z,.099,23.98,.104)
   for y in (-6,0,6):roof(W,y,.114,-.073,.09,True)
 if mouth and stage==1:
  roof(H,11.91,.111,-.53,.104,True)
  for b in both:
   for j in range(11):
    box(S,b*8.53,11.28,.36+j*.519,.13,1.18,.33,.087,0)
    box(I,b*8.448,11.28,.36+j*.519,.05,.69,.096)
 if part=='rt_works':works()
 if style:crest(style)
def concourse():
 if stage==0:
  box(G,12,0,-.23,6,22,.46)
  box(W,12,0,6.18,6,22,.36)
  box(G,14.87,0,3,.26,22,6)
  for i in both:box(W,12,i*10.88,3,6,.24,6)
  box(W,13.28,0,4.15,3.2,22,.33)
  box(V,11.72,0,4.89,.08,22,1.17)
  for y in (-8,-2,5,9):box(W,13.99,y,3,.55,.55,6,.09 if not far else 0)
  for z,h,m in [(1.03,1.08,W),(1.65,.18,M),(2.4,1.32,V),(3.21,.3,W)]:
   box(m,11,-1,z,2.54,11,h,.275 if not far else 0)
  for i in both:
   for b in both:disk(R,11+i*1.073,-1+b*3.61,.5,.5,.39,0,8 if far else 20)
 if stage==1:
  box(G,11,-1,3.44,1.55,6.8,.16,.076)
  for i in both:
   box(S,11+i*.64,-1,3.61,.083,6.25,.18)
   box(D,11,-1+i*5.38,2.898,1.72,.25,.34,.086,1)
   box(Q,11,-1+i*5.51,2.898,1.53,.046,.21,.055,1)
  for j in range(7):box(S,11,-4+j,3.53,1.41,.094,.104)
  box(D,11,-1,.488,1.96,10.44,.37)
  box(H,11.69,0,4.112,.08,21,.087)
  box(S,11.72,0,5.5,.16,22,.11)
  for j in range(12):
   y=-6.19+j*.944
   box(D,9.716,y,2.4,.083,.077,1.326)
   box(S,11.72,-9.9+j*1.8,4.9,.124,.09,1.18)
   box(M,10.25,y,1.982,.38,.16,.49,.06,1)
   box(D,10.25,y,1.54,.15,.13,.52)
  for b in both:
   disk(S,9.72,-1+b*3.61,.5,.28,.077,0)
   box(I,11+b*.69,-6.51,1,.47,.05,.16,.068,1)
  for y in (-8,-2,5,9):
   box(J,12.37,y,3.95,1.27,.24,.09)
   lamp(12.37,y,3.9)
def works():
 if stage==0:
  disk(D,8.84,0,3.43,3.15,.36,0,16 if far else 48)
  ring(S,8.59,0,3.43,3.15,.29,.28,0,16 if far else 48)
  disk(M,8.54,0,3.43,.64,.45,0)
  for j in range(8):
   t=j*pi/4
   extr(G,[(r*cos(t+a),3.43+r*sin(t+a)) for r,a in ((.46,0),(2.81,.22),(2.76,.62),(.46,.4))],0,8.52,8.68)
  for j in range(3):disk([S,T,M][j],-8.62,0,3+j*.642,.245,23.4,1,6 if far else 16)
  box(D,8.83,7,1.46,.36,2,2.92)
 if stage==1:
  box(S,8.61,7,1.39,.13,1.74,2.78)
  box(J,8.58,7,2.96,.22,1.7,.14);lamp(8.42,7,2.9)
  box(R,8.52,7,1.87,.08,1.22,.61,.1,0)
  box(A,8.46,6.39,1.1,.21,.36,.09)
  box(S,-8.68,0,5.12,.62,23,.11)
  for j in range(3):disk(R,-8.87+.174*j,0,5.25,.082,23,1,8)
  for j in range(10):
   y=j*2.48-11.16
   box(S,-8.767,y,4,.51,.14,2.64)
   for k in range(3):disk(D,-8.62,y,3+k*.642,.295,.126,1,12)
  for j in range(16):
   t=j*pi/8;disk(A,8.429,3*cos(t),3.43+3*sin(t),.082,.062,0,8)
def crest(s):
 for b in both:
  if s=='R' and stage==0:
   box(Y,b*8.692,0,.359,.584,23.88,.718)
   box(P,b*8.37,0,.385,.112,23.88,.77)
  for j,y in enumerate((-8,-.8,7.2)):
   x=b*8.58
   if s=='D':
    if stage==0:
     arch(U2,x,y,3,3.28,.48,.55,8 if far else 24)
     for i in both:box(U,x,y+i*3.04,1.5,.55,.48,3)
     # pleated valance with a hanging centre
     n=4 if far else 16
     for k in range(n):
      def end(l):
       a=l/n
       return (b*(8.481+.1*(-1)**l),y+4.4*a-2.2,3.37+.98*(2*a-1)**2)
      u,v=end(k),end(k+1)
      global group
      group+=1;poly(C,[u,v,(*v[:2],5.35),(*u[:2],5.35)][::-b])
     box(A,x,y,5.33,.57,4.57,.097)
    if stage==1:
     for i in both:
      box(U2,x,y+i*3.04,.32,.73,.81,.64)
      box(U,x,y+i*3.04,2.89,.69,.7,.23)
     disk(Z,b*8.258,y,5.95,.172,.107,0);lamp(b*8.19,y,5.95)
   if s=='F':
    if stage==0:
     box(D,b*8.85,y,3.68,.32,4.55,2.69)
     box(Q,b*8.66,y,3.68,.087,4.24,2.38)
     lamp(b*8.56,y,3.68)
    if stage==1:
     for k in range(5):
      box(M,b*8.607,y-1.68+k*.54,3.41,.034,.34,.34+.24*((j+k)%4))
     for i in both:box(H,b*8.63,y+2.21*i,3.68,.131,.082,2.34)
   if s=='X':
    if stage==0:
     bar(F,(x,y-2,.1),(x,y+.77,5.72),.374,.47)
     box(S,x,y,5.72,.55,6.5,.28)
     box(F,x,y-2,2.82,.35,.33,5.64)
     box(J,x,y+2,4.77,.45,.47,.761)
     box(R,x,y+2,5.365,.09,.09,.45)
     lamp(x-b*.34,y+2,4.77)
    if stage==1:
     for z in (4.37,5.17):box(D,x,y+2,z,.56,.57,.11,.054)
     for k in range(6):
      t=y-2.71+k
      extr(G,[(t,1.4),(t+.93,1.76),(t+.89,3.4+k%3),(t+.15,3.72+k%2)],0,*sorted([b*9.03,b*(8.72+.09*(k%3))]))
     box(S,x,y-2,.23,.64,.71,.46)
   if s=='R':
    if stage==0:
     ring(N,b*8.82,y,3.99,1.53,.19,.39,0,12 if far else 36)
     lamp(b*8.47,y,3.99)
    if stage==1:
     ring(A,b*8.746,y,3.99,1.69,.16,.29,0,32)
     for k in range(8):paint(b*(8.59+.13*(k%2)),y-2.92+k*.86,.124,.38,.72,I)
  if s=='F' and stage==1:
   for j in range(15):
    for k in range(3):box(W,b*8.96,-11.2+j*1.6,1.51+k*1.62,.121,1.573,1.577,.084,0)
def subway():
 sea=part=='su_sea';old=part=='su_old';cave=part=='su_cave';cross=part=='su_cross'
 # flared lining from the original spring line
 if stage==0:
  box(D,0,0,-1.18,4.8,12,.4)
  for b in both:
   box(S,b*.75,0,-.86,.14,12,.24)
  global group
  group+=1
  def section(y,r):
   return [(r,y,-.98)]+[(r*cos(j*pi/24),y,2.1+2.2*sin(j*pi/24)) for j in range(25)]+[(-r,y,-.98)]
  wide=6.84 if cross else 4.085 if old else 4.075 if not sea and not cave else 4.07
  for y in (-6,6):
   outer=[(2.4,y,-.98)]+[(2.4*cos(j*pi/24),y,2.1+2.4*sin(j*pi/24)) for j in range(25)]+[(-2.4,y,-.98)]
   group+=1
   poly(G,(section(y,2.2)+outer[::-1])[::1 if y>0 else -1])
  group+=1
  for y,t,r,w in [(-6,-5,2.2,wide),(-5,5,wide,wide),(5,6,wide,2.2)]:
   group+=1
   p,q=section(y,r),section(t,w)
   for j in range(26):
    poly((V if sea else O if cave else U2 if old else W) if j in (0,25) or cave else G,[p[j],p[j+1],q[j+1],q[j]])
   for b in both:
    if t==5:
     box(G,b*(2.4+wide)/2,0,-1.18,wide-2.4,10,.4)
    else:
     pts=[(b*2.4,5*(1 if t==6 else -1)),(b*wide,5*(1 if t==6 else -1)),(b*2.4,(5+(wide-2.4)/(wide-2.2))*(1 if t==6 else -1))]
     extr(G,pts[::b*(1 if t==6 else -1)],2,-1.38,-.98)
  for b in both:
   box(I,b*2.22,0,3.444,.144,10,.16)
   if far:box(S,b*2.22,0,3.87,.12,.12,.83)
   for i in both:box(H,b*2.14,i*5.84,1.86,.12,.32,.096)
   for y in (-3,0,3):lamp(b*2.22,y,3.35)
   if sea:
    box(Y,b*4.39,0,.48,.26,9.94,2.92)
    for y in (-4.91,0,4.91):box(W,b*4.183,y,.54,.37,.14,3.04)
   if old or part=='su_pass':
    box(G,b*3.07,0,-.48,2,10,1)
    box(A,b*2.16,0,.033,.18,10,.026)
   if old:
    arch(U,b*3.96,0,1.05,2.06,.31,.24)
    disk(D,b*3.79,0,1.96,.65,.59 if far else .19,0,12 if far else 32)
   if cross:
    for i in both:box(S,b*4.83+i*.75,0,-.86,.14,10,.24)
    for z,h,m in [(-.13,1.62,W),(.72,.08,M),(1.346,1.172,J),(2.06,.256,W)]:
     box(m,b*4.83,0,z,2.25,9.74,h)
    for j in range(7):box(D,b*3.7,-4.5+j*1.5,1.34,.078,.176,1.201)
 if stage==1:
  for j in range(15):
   y=-5.6+j*.8
   box(R,0,y,-.93,2.72,.263,.102)
   for b in both:
    box(S,b*.75,y,-.885,.316,.191,.069)
    if cross and abs(y)<5:box(R,b*4.83,y,-.929,2.71,.24,.102)
  for b in both:
   for y in (-4.81,-2.41,0,2.41,4.81):
    box(S,b*2.22,y,3.701,.091,.123,.488 if not cross else 1)
    if not cave:
     box(S,b*(6.73 if cross else 3.962),y,.561,.21,.113,3.082)
    if sea:
     for k in range(4):
      box(M,b*4.215,y*.9+.039*k,-.213+k*.48,.12,.56,.071)
    if part=='su_pass':
     box(W,b*3.47,y,1.534,.317,.32,3.036,.05)
     box(H,b*3.301,y,1.58,.068,.151,2.21)
   if part=='su_pass':
    for j in range(10):
     for k in range(3):box(P,b*3.952,j-4.5,.52+k,.246,.976,.972,.047,0)
   if cross:
    for j in range(6):
     y=j*1.5-3.75
     box(D,b*3.68,y,1.786,.093,1.38,.093)
     box(M,b*3.68,y,.308,.087,1.41,.227)
     disk(R,b*3.74,y,-.64,.337,.208,0,12)
   if old:
    for k in range(8):
     for j in range(9):
      box(U if (j+k)%5 else T,b*4.022,(j-4)*.97+.185*(k%2),.184+k*.319,.126,.949,.3)
    for i in both:box(U,b*3.92,i*1.9,.532,.31,.324,1.064)
    for k in range(12):
     a=k*pi/6
     disk(A,b*3.688,.532*sin(a),1.96+.532*cos(a),.041,.024,0,6)
    for a,r in ((.51,.42),(-1.7,.31)):bar(S,(b*3.677,0,1.96),(b*3.677,r*sin(a),1.96+r*cos(a)),.052,.047)
 if cave and stage==0:
  for b in both:
   if not far:
    for j in range(7):
     y=-4.14+1.38*j
     base=[(b*3.88,y+dy,z) for dy,z in [(-.68,-.88),(.69,-.88),(.69,1.86),(.21,2.39),(-.64,1.89)]]
     apex=(b*(3.04+.22*sin(j*2+b)),y+.36*sin(j),.74+.51*cos(j+b))
     group+=1
     for k in range(5):poly([O,T,G,O,O][(k+j)%5],[base[k],base[(k+1)%5],apex][::-b])
   for j in range(7):
    y=-4.14+1.38*j
    top=2.21+.54*sin(j*7+b)
    extr(O if j%3 else T,[(y-.85,-.98),(y+.85,-.98),(y+.62,top-.31),(y-.19,top),(y-.78,1.19)],0,*sorted((b*4.1,b*(3.54+.34*sin(j*4+b)))))
 if stage==2:
  for b in both:
   for j in range(15):
    y=-5.6+j*.8
    for i in both:disk(T,b*.75+i*.116,y,-.831,.033,.045,n=6)
   if cave or sea:
    for j in range(11):
     y=j*.91-4.55
     x=b*(3.18 if cave else 3.85)
     box(S,x,y,-.4,.121,.12,1.16)
     disk(J,x,y,.24,.143,.273,n=10)
     disk(D,x,y,.391,.174,.075,n=10)
 if stage==2:
  for b in both:
   for j in range(10):
    y=-4.5+j
    box(D,b*2.22,y,3.44,.197,.093,.198,.035,1)
    box(H,b*2.22,y,3.326,.131,.082,.042)
    if cave or cross or old:
     box(S,b*1.29,y,-.884,.182,.152,.192,.025)
     disk(A,b*1.29,y,-.77,.055,.045,n=8)
    if cross or cave:
     for i in both:
      disk(S,b*2.309,y+i*.11,3.456,.047,.21,1,10)
      disk(A,b*2.309,y+i*.204,3.456,.066,.047,1,10)
def sky():
 if part=='li_ring':
  if stage==0:
   ring(W,0,0,8,8,.531,.72,1,28 if far else 80)
   ring(A,0,0,8,7.659,.255,1.107 if far else .88,1,28 if far else 80)
  if stage==1:
   ring(N,0,0,8,7.432,.092,.39,1,72)
   for j in range(16):
    t=j*pi/8
    x=7.667*sin(t);z=8+7.667*cos(t)
    for i in both:
     disk(D,x,i*.426,z,.207,.154,1,12)
     disk(I,x,i*.52,z,.133,.067,1,12)
    if j%4==0:lamp(7.22*sin(t),0,8+7.22*cos(t))
 else:
  for z,r,h,m in [(.4,.37,.8,S),(.92,.86,.24,W),(1.13,.74,.18,A),(1.7,.46,.96,H),(2.29,.63,.22,W),(2.56,.185,.32,A)]:
   if stage==0:disk(m,0,0,z,r,h,n=8 if far else 24)
  if stage==1:
   lamp(0,0,1.7)
   for j in range(12):
    a=j*pi/6
    disk(D,.5*cos(a),.5*sin(a),1.7,.047,1,n=8)
    disk(I,.684*cos(a),.684*sin(a),1.224,.048,.034,n=8)
   for z in (.14,.28,.42,.56,.7,1.33,1.49,1.91,2.08):disk(A,0,0,z,.4 if z<1 else .498,.091,n=20)
data={}
for stage in range(3):
 for part in parts:
  for far in ([False,True] if stage==0 else [False]):
   name=part+('_far' if far else '')
   group,faces,blocks,hulls,anchors=data.get(name,(0,[],[],[],{}))
   (bike if part.startswith('rt') else subway if part.startswith('su') else sky)()
   data[name]=group,faces,blocks,hulls,anchors
for name,(_,faces,blocks,hulls,anchors) in data.items():
 col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col)
 me=mesh(name,clean(faces,blocks))
 col['anchors']=json.dumps(anchors)
 if name.endswith('_far'):
  for m in bpy.data.objects[name[:-4]].data.materials:
   if m.name not in me.materials:me.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('RIDE.blend'),compress=True)
