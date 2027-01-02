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
def highway():
 if stage==0:
  p=profile()
  extr(W,[(z,x) for z,x,m in p],1,-12,12,False,[m for z,x,m in p])
  for b in both:
   paint(b*7.12,0,.14,24);paint(b*.13,0,.1,24)
   for y in (-9,-3,3,9):paint(b*3.62,y,.12,3)
  if wall:
   box(V,7.78,0,2.3,.1,24,2.8);box(W,7.78,0,3.76,.36,24,.12)
 if stage==1:
  for b in both:
   for y in range(-11,12,2):
    box(S,b*7.988,y,-.29,.024,1.96,.13)
    box(D,b*7.545,y,.43,.02,.32,.105)
    box(J,b*7.531,y,.43,.016,.23,.055)
    if wall and b==1:
     box(W,7.78,y,2.3,.26,.12,2.8,.035)
     box(S,7.78,y,1.05,.35,.24,.3,.04)
   for y in range(-10,12,4):
    box(D,b*7.988,y,-.49,.024,.66,.09)
 if stage==2:
  for b in both:
   for y in range(-11,12,2):
    for i in both:paint(b*7.32,y+i*.09,.12,.052,.003,R)
    if wall:bolts(b*7.55,y,.32,.4,3,0)
def street():
 if stage==0:
  box(D,0,0,-.12,12,12,.24)
  for b in both:
   if cross:
    for i in both:
     box(G,b*4.75,i*4.75,.075,2.5,2.5,.15)
    for j in range(-5,6):
     paint(j*.6,b*4.55,.31,1.55);paint(b*4.55,j*.6,1.55,.31)
   else:
    box(G,b*4.75,0,.075,2.5,12,.15)
    paint(b*3.27,0,.1,12)
  if not cross:
   for y in (-4,0,4):paint(0,y,.12,2)
 if stage==1:
  for b in both:
   for i in both:
    for j in range(5 if cross else 12):
     t=i*(3.75+j*.5 if cross else .25+j*.5)
     box(W,b*3.6,t,.081,.2,.5 if abs(t)>5.7 else .483,.162,.018,n=1)
     if cross:box(W,t,b*3.6,.081,.5 if abs(t)>5.7 else .483,.2,.162,.018,n=1)
    for j in range(3 if cross else 6):
     t=i*(3.85+j*.85 if cross else .5+j)
     paint(b*4.85,t,2.3,.016,.152,S)
     if cross:paint(t,b*4.85,.016,2.3,.152,S)
 if stage==2:
  for b in both:
   for i in both:
    t=i*5.44
    paint(b*3.39,t,.19,.69,.003,S)
    for j in range(9):paint(b*3.39,t-.28+j*.07,.145,.036,.005,R)
    if cross:
     for j in range(6):
      for k in range(4):
       disk(A,b*(3.82+.095*k),i*(4.22+j*.12),.157,.035,.014,2,8)
def pier():
 if stage==0:
  box(G,0,0,-11.5,2.6,2.4,17, .22)
  extr(W,[(-3,-2),(-2,-5.8),(-1.4,-5.8),(-1.4,5.8),(-2,5.8),(-3,2)],1,-1.55,1.55)
  for b in both:
   box(D,b*.32,-1.41,-10.1 if sea else -11.5,.065,.08,14.2 if sea else 17)
   if far:panel(S,1,-1.41,-10.1 if sea else -11.5,0,14.2 if sea else 17,.61);break
  if far:box(D,.32,-1.41,-10.1 if sea else -11.5,.065,.08,14.2 if sea else 17)
  if sea:
   box(R,0,0,-18.6,4.6,4.4,2.8,.58)
   box(A,0,0,-17.65,4.64,4.44,.23,.58)
 if stage==1:
  for j in range(47):
   z=-19.8+j*.36
   if not sea or z>-17.2:box(S,0,-1.41,z,.6,.056,.046,.018,0,1)
  for b in both:
   for j in range(8):
    z=-4-j*1.8
    box(S,b*.32,-1.29,z,.09,.2,.085)
   box(W,b*1.298,0,-10.5,.04,1,15)
   box(M,b*1.32,0,-6,.02,.19,6)
   if sea:
    for j in range(-4,5):
     box(D,b*2.3,j*.39,-18.91,.18,.24,1.92,.085,0)
     box(D,j*.39,b*2.2,-18.91,.24,.18,1.92,.085,1)
 if stage==2:
  for b in both:
   for j in range(7):box(S,b*1.327,0,-9.3-j*.37,.024,.44 if j%3==0 else .22,.052)
   if sea:
    for j in range(-3,4):
     bolts(j*.45,b*2.23,-17.64,.22,2)

def lamp():
 h=9 if hw else 4.8;l=3.6 if hw else 1.64
 if stage==0:
  extr(W,[(0,-.12),(h-.84,-.12),(h-.22,-.94),(h-.22,-l),(h,-l),(h,-.86),(h-.74,.12),(0,.12)],1,-.13,.13)
  box(D,0,0,.44,.43,.44,.88,.07)
  box(I,-l+.65,0,h-.26,1.28,.24,.08)
  mark('lamp',-l+.65,0,h-.3)
 if stage==1:
  for b in both:
   box(M,0,b*.13,(h-.85)/2,.055,.024,h-.85)
   bar(M,(0,b*.13,h-.8),(-.89,b*.13,h-.11),.055,.024,1)
   box(S,-l+.72,b*.155,h-.123,1.44,.05,.24,.085,1)
  box(G,0,0,.072,.52,.52,.144,.07)
  box(H,0,0,.85,.45,.46,.06,.08)
  box(S,0,-.22,.452,.31,.03,.5,.055,1)
  slots(0,-.24,.46,.215,3)
 if stage==2:
  for z in (.27,.64):bolts(0,-.24,z,.2,2,r=.017)
  for j in range(9):box(D,-l+1.33+j*.052 if hw else -1.43+j*.071,0,h-.249,.033,.261,.066)
  for b in both:
   for j in range(4):disk(S,-l+.19+j*.35,b*.181,h-.12,.036,.024,1,8)
def portal():
 gate=part=='hw_gate';end=part=='hw_end';ex=part=='hw_exit_sign'
 h=9 if gate else 1.14 if end else 4 if ex else 7.6
 w=2.6 if ex else 16;d=.96 if gate else .56
 if stage==0:
  if ex:box(W,0,0,1.5,.24,.28,3)
  else:
   for b in both:box(W,b*7.78,0,h/2-.22,.44,d,h-.44)
   if far:
    for b in both:box(D,b*7.78,0,.29,.52,d+.15,.58)
   box(W,0,0,h-.22,w,d,.44)
  if end:box(M,0,0,.51,15.12,.34,.38)
  elif ex:board(0,-.21,3.37,2.6,1.26)
  else:
   for x in ([0] if gate else [-4.9,0,4.9]):board(x,0,h-1.39,12 if gate else 4.64,1.9,.36,0 if gate else -1)
   for b in both:box(M,b*7.78,0,2.6,.48,d+.04,4)
 if stage==1:
  if ex:
   box(D,0,0,.5,.4,.42,1,.08)
   box(H,0,0,.89,.42,.44,.09,.08)
   for b in both:box(S,b*.59,-.11,3.4,.14,.1,1.02)
  for b in both:
   x=b*7.78
   if not ex:
    box(D,x,0,.29,.52,d+.12,.58,.06)
    for i in both:
     box(H,x,i*(d/2+.026),h/2,.085,.06,h-.18)
     box(M,0,i*(d/2+.01),h-.22,15.14,.04,.22)
     for j in range(8):
      box(H,b*(.48+j*.94),i*(d/2+.04),h-.22,.85,.035,.052)
     if gate:
      bar(W,(b*7.57,i*.26,6.25),(b*6.02,i*.26,8.56),.25,.17,1)
    if not end:
     for j in range(4):box(S,x,0,4.8+j*.4,.48,d+.05,.07)
    else:
     for j in range(14):bar(L,(b*(.1+j*.53),-.18,.33),(b*(.34+j*.53),-.18,.69),.155,.03,1)
 if stage==2:
  if ex:
   for b in both:
    for j in range(7):disk(S,b*1.25,-.285,2.87+j*.16,.025,.02,1,8)
   slots(0,-.215,.32,.27)
  else:
   for b in both:
    for i in both:
     for z in (.1,.48):bolts(b*7.78,i*(d/2+.06),z,.34,3)
def bench(x,y,z,side=False):
 def add(m,u,v,t,w,d,h,r=0):
  if side:box(m,x-side*v,y+u,z+t,d,w,h,r,1)
  else:box(m,x+u,y+v,z+t,w,d,h,r,0)
 if stage==0:
  add(M,0,0,.43,2.16,.56,.12)
  add(G,0,.235,.73,2.16,.09,.48)
  for b in both:add(D,.82*b,0,.185,.13,.44,.37)
  for i in (-1,0,1):mark('seat',x if side else x+.7*i,y+.7*i if side else y,z+.49)
 if stage==1:
  for i in (-1,0,1):
   for j in range(3):add(W,.71*i,.173,.58+.136*j,.685,.04,.112,.032)
  for b in both:
   add(S,b,0,.68,.077,.52,.08,.035);add(S,b,-.19,.57,.076,.076,.17)
def machine(x,y,z):
 if stage==0:
  mark("lamp",x-.09,y-.49,z+1.48)
  box(W,x,y,z+1,.98,.8,2,.1,1)
  box(D,x,y-.409,z+1.31,.86,.04,1.1)
  box(M,x,y-.411,z+.45,.82,.04,.32)
 if stage==1:
  for j in range(3):
   t=z+.85+j*.315
   box(I,x-.09,y-.45,t,.62,.082,.035)
   for i in range(5):
    u=x-.337+i*.12
    disk([M,A,W,Q,G][(i+j)%5],u,y-.467,t+.128,.049,.21,2,8)
    disk(S,u,y-.467,t+.24,.045,.018,2,8)
  box(Q,x+.32,y-.442,z+1.44,.145,.04,.32)
  slots(x+.32,y-.439,z+.9,.123,4)
  box(R,x,y-.44,z+.45,.68,.03,.2,.05,1)
 if stage==2:
  slots(x,y-.405,z+.12,.66,2)
  disk(J,x+.32,y-.442,z+1.17,.052,.036,1)
def shelter():
 rest=part=='hw_rest';mp=part=='st_map'
 if rest:
  bench(2.22,0,0,-1);machine(2.31,-4,0)
 elif not mp:bench(-.62,.32,0)
 if stage==0:
  if rest:
   box(G,0,0,-.7,6,24,1.4)
   box(W,2.8,0,.45,.4,24,.9)
   for y in (-4,4):box(W,2.42,y+.66,1.55,.33,.3,3.1)
   box(W,1,.66,3.22,3.6,9,.24,.16)
   box(H,-.55,.66,3.08,.14,8,.04)
   box(D,.2,3, .79,.63,.6,1.58,.09,1)
   box(M,.2,2.69,1.14,.56,.04,.65)
   mark('lamp',-.55,.66,3.06)
  else:
   for b in both:box(W,b*(.97 if mp else 2.34),0 if mp else .85,1.22,.19,.23,2.44)
   if not mp:
    box(S,-.62,.681,.413,1.91,.308,.076)
    box(V,0,.85,1.29,4.5,.065,2.25)
    box(W,0,0,2.57,5.14,2.26,.26,.15)
    box(H,0,-.9,2.41,4.6,.1,.06);mark('lamp',0,-.9,2.38)
   board(0 if mp else 1.51,0 if mp else .741,1.48,1.8 if mp else 1.38,1.74,.16,0 if mp else -1)
   if mp:box(M,0,0,2.48,2.2,.36,.16,.065,1)
 if stage==1:
  if rest:
   for j in range(12):
    paint(0,j*2-11,5.98,.023,.002,S)
    box(H,2.598,j*2-11,.71,.02,1.91,.06)
   box(Q,.2,2.66,1.23,.413,.04,.27)
   for b in both:
    disk(S,.2+b*.15,2.65,.94,.092,.056,1)
    disk(R,.2+b*.15,2.615,.94,.061,.04,1)
    bar(R,(.2+b*.15,2.61,.94),(.2+b*.41,2.61,.32),.051,.06,1)
    bar(R,(.2+b*.41,2.61,.32),(.2+b*.53,2.61,1.11),.051,.06,1)
    box(W,.2+b*.44,2.68,1.13,.3,.22,.15,.055,1)
   for j in range(9):box(S,1,j-3.34,3.077,3.14,.076,.055)
  else:
   for b in both:
    x=b*(.97 if mp else 2.34);y=0 if mp else .85
    box(D,x,y,.23,.31,.38,.46,.05)
    box(H,x,y,.418,.33,.4,.05,.05)
    box(S,x,y-.116,1.46,.12,.022,1.66,.05,1)
    if not mp:
     box(V,x,.16,1.3,.05,1.18,2.2)
     box(W,x,-.46,1.32,.09,.08,2.24)
     for j in range(6):box(M,b*(.2+j*.355),.85,1.24,.255,.085,.08)
   if mp:
    for b in both:box(I,0,b*.13,2.38,1.8,.074,.055)
    box(G,0,0,.39,1.76,.13,.25)
 if stage==2:
  if rest:slots(.2,2.69,.18,.36)
  else:
   for b in both:
    x=b*(.97 if mp else 2.34);y=0 if mp else .85
    for z in [.09,.32]:bolts(x,y-.19,z,.18,2)
    for j in range(8):disk(A,x,y-.13,.79+j*.19,.026,.022,1,8)

def path():
 bridge=part=='st_bridge';rail=part=='st_rail';entry=part=='sub_entry'
 n=6 if far else 24
 def arch(y):return .84*(1-(y/9)**2)
 if bridge:
  pts=[(-9+18*i/n,arch(-9+18*i/n)) for i in range(n+1)]
  if stage==0:extr(W,[(y,z-.31) for y,z in pts]+pts[::-1],0,-1.5,1.5)
 elif not rail:
  s=-1 if entry else 1;y0=-4.5 if entry else -2.5;length=6 if entry else 5
  if stage==0:
   top=[(y0,0)] if entry else []
   for j in range(18):
    z=s*(j+1)/6
    top.extend([(y0+j*length/18,z),(y0+(j+1)*length/18,z)])
   if entry:top.append((4.5,-3))
   # first riser on front of solid
   bottom=[(-4.5,-3.26),(4.5,-3.26)] if entry else [(-2.5,0),(-1.9,0),(2.5,2.64)]
   if entry:top=top[1:]
   if far and not entry:top=[top[0],top[-1]]
   extr(G,bottom+top[::-1],0,-2 if entry else -1.5,2 if entry else 1.5)
  if stage==1:
   for j in range(18):
    y=y0+j*length/18
    box(W,0,y+.046,s*(j+1)/6+.008,3.99 if entry else 2.99,.092,.016)
    for b in both:box(H,b*(1.73 if entry else 1.25),y+.048,s*(j+1)/6+.018,.29,.046,.02)
 if entry:
  if stage==0:
   for b in both:
    box(W,b*2.25,0,-1.18,.5,9,4.16)
    box(V,b*2.25,0,1.83,.085,9,1.86)
   box(V,0,0,2.82,5,9,.12)
   box(W,0,4.34,-1.05,4,.32,4.42)
   box(D,0,4.12,-1.74,2.8,.12,2.52)
   for b in both:box(S,b*.62,4.04,-1.87,1.225,.06,2.26)
   box(I,0,4.012,-.63,2.48,.106,.11)
   mark("lamp",0,3.959,-.63)
   board(0,-4.34,2.51,4.52,.6,.26)
   mark('door',0,4,-3)
  if stage==1:
   for j in range(6):
    y=-4.32+j*1.728
    box(W,0,y,2.91,5,.18,.14)
    for b in both:
     box(W,b*2.25,y,1.85,.24,.18,1.94)
     box(J,b*1.99,y,.49,.03,.11,.55)
   for b in both:
    box(H,b*1.92,0,2.745,.12,9,.05)
    box(W,b*2.34,0,2.7,.32,9,.12)
    box(V,b*.62,3.99,-1.53,.91,.06,.76,.085,1)
    mark('lamp',b*1.92,0,2.72)
  if stage==2:
   for b in both:
    slots(b*1.67,4.17,-2.73,.42,8)
    for j in range(12):disk(S,b*1.995,-4+j*.71,.23,.05,.03,0)
 if rail and stage==0:box(D,0,0,.155,2,.16,.13)
 for b in ([1] if rail else both):
  x=b*(1.87 if entry else 1.407)
  count=2 if rail else 12 if bridge else 6
  def pos(t,h):
   if rail:return (2*t-1,0,h)
   if bridge:return (x,18*t-9,h+arch(18*t-9))
   return (x,y0+length*t,h+s*3*t+(.16 if not entry else 0))
  if stage==0:
   if bridge:
    for j in range(n):bar(M,pos(j/n,1),pos((j+1)/n,1),.092,.12)
   else:bar(M,pos(0,1),pos(1,1),.095,.12,int(rail))
   for j in range(count+1):
    if far and j not in (0,count,count//2):continue
    t=.041+.918*j/count
    px,py,pz=pos(t,0)
    low= -3*((int(t*18)+1)/18) if entry else (int(t*18)+1)/6 if not rail and not bridge else pz
    if far and bridge:low-=.036
    box(W,px,py,(low+pz+1)/2,.1,.1,pz+1-low)
  if stage==1:
   for j in range(count):
    u=.041+.918*j/count;v=u+.918/count
    for h in (.23,.85):
     bar(D if h<.3 else H,pos(u,h),pos(v,h),.048,.064,int(rail))
    for k in range(1,5):
     bar(S,pos(u+(v-u)*k/5,.23),pos(u+(v-u)*k/5,.85),.037,.041,int(rail))
    if rail or bridge:
     px,py,pz=pos(u,0)
     box(D,px,py,pz+.1,.15,.16,.19,.035)
  if stage==2:
   for j in range(count+1):
    px,py,pz=pos(.041+.918*j/count,0)
    for i in both:
     for h in (.23,.85):
      disk(A,px if rail else px+i*.05,py+i*.05 if rail else py,pz+h,.039,.025,int(rail),10)
def post():
 if stage==0:
  disk(D,0,0,.32,.226,.64,n=6 if far else 16)
  disk(W,0,0,1.95,.11,2.7,n=6 if far else 16)
  disk(H,0,0,3.31,.14,.14,n=6 if far else 16)
 for a in range(2):
  z=2.56+a*.42
  for b in both:
   if stage==0:
    board(.75*b*a,.75*b*(1-a),z,1.32,.36,.15,0,a)
    pts=[(z-.18,1.405*b),(z+.18,1.405*b),(z,1.65*b)][::b]
    extr(M,pts if a else [(v,u) for u,v in pts[::-1]],a,-.075,.075)
   if stage==1:
    disk(S,0,0,z+b*.19,.155,.04,n=16)
    for i in both:disk(A,b*1.48 if a else i*.08,i*.08 if a else b*1.48,z,.049,.02,a)
 if stage==2:
  for j in range(5):disk(M if j!=3 else A,0,0,.68+j*.078,.125,.035)
  for j in range(8):disk(S,.17*cos(j*pi/4),.17*sin(j*pi/4),.65,.026,.02,n=6)
def station():
 tunnel=part=='sub_tunnel';end=part=='sub_platform_end'
 # single centred track. Continuous 5m platforms
 if stage==0:
  box(D,0,0,-1.18,14 if not tunnel else 4.8,12,.4)
  for b in both:
   box(S,b*.75,0,-.86,.14,12,.24)
   if far:box(R,b*.75,0,-.934,.24,12,.094)
   if not tunnel:
    box(G,b*4.5,0,-.49,5,12,.98)
    box(W,b*4.4,0,.012,4.8,12,.024)
    box(A,b*2.1,0,.012,.2,12,.024)
    box(H,b*2,0,-.19,.045,12,.083)
 def vault(r,z,m,y,d,n,th):
  arc=[(z+r*sin(pi*j/n),r*cos(pi*j/n)) for j in range(n+1)]
  # strip with real thickness
  outer=[(z+(r+th)*sin(pi*j/n),(r+th)*cos(pi*j/n)) for j in range(n+1)]
  extr(m,arc+outer[::-1],1,y-d/2,y+d/2)
 r=2.2 if tunnel else 6.8;z=2.1 if tunnel else 2.68
 if stage==0:
  for b in both:
   box(G,b*(r+.1),0,(z-.98)/2,.2,12,z+.98)
   box(H,b*(r-.06),0,z-.24,.12,12,.096)
  vault(r,z,G if tunnel else W,0,12,24,.2)
  if end:
   for b in both:box(W,b*4.5,5.76,1.05,5,.48,2.1)
   # infill from tunnel arch to station vault
   pts=[(2.68,-6.8),(2.1,-6.8),(2.1,-2.2)]+[(2.1+2.2*sin(pi*j/24),-2.2*cos(pi*j/24)) for j in range(1,25)]+[(2.1,6.8),(2.68,6.8)]+[(2.68+6.8*sin(pi*j/24),6.8*cos(pi*j/24)) for j in range(1,24)]
   extr(G,pts[::-1],1,5.52,6)
   vault(2.2,2.1,H,5.48,.12,24,.14)
  elif not tunnel:
   for b in both:board(b*6.69,-1,1.77,3.4,.79,.22,-b,0)
 if not tunnel and not end:
  for b in both:
   bench(b*5.64,-1,.024,-b)
   machine(b*5.86,3.88,.024)
 if stage==1:
  for j in range(16):
   y=-5.625+.75*j
   box(R,0,y,-.927,2.58,.27,.106)
   for b in both:
    box(S,b*.75,y,-.859,.29,.19,.053)
    if not tunnel:
     for k in range(4):box(G,b*4.53,y-.28+k*.18,.028,4.42,.019,.013)
  for j in range(4):
   y=-4.5+j*3
   vault(r-.1,z,S if tunnel else G,y,.16,24,.105)
   for b in both:
    box(W,b*(r-.06),y,(z-.98)/2,.12,.16,z+.98)
    if not tunnel:
     box(D,b*4.01,y,3.24,.57,2.64,.15,.064)
     box(I,b*4.01,y,3.153,.43,2.48,.04)
     for i in both:box(S,b*4.01,y+i,5.8,.045,.045,5.1)
    else:
     box(I,b*2.06,y,1.59,.18,.87,.24,.09,0)
    mark('lamp',b*(2 if tunnel else 4.01),y,1.59 if tunnel else 3.13)
  if tunnel:
   for b in both:
    for j in range(5):disk([R,M,D,R,A][j],b*2.115,0,.15+j*.17,.066,12,1,10)
    for j in range(8):box(S,b*2.1,j*1.5-5.25,.48,.21,.086,.998)
  elif end:
   for b in both:
    box(D,b*3.1,5.48,1.36,1.6,.13,2.42)
    slots(b*3.1,5.405,.36,1.38,31)
    box(H,b*2.24,5.49,1.05,.092,.11,2.1)
 if stage==2:
  for b in both:
   for j in range(16):
    y=-5.625+.75*j
    for i in both:disk(T,b*.75+i*.109,y,-.821,.033,.03,n=6)
    if not tunnel:
     for k in range(6):box(L,b*2.1,y-.31+k*.124,.03,.145,.046,.016)

def chair(x,y,z,orient=0):
 def put(m,u,v,t,w,d,h,r=0):
  if orient:box(m,x+orient*v,y+u,z+t,d,w,h,r,0)
  else:box(m,x+u,y+v,z+t,w,d,h,r,1)
 if stage==1:
  mark('seat',x,y,z+.47)
  put(D,0,.04,.19,.21,.25,.38)
  put(M,0,0,.42,.509,.518,.105,.04)
  put(G,0,.24,.714,.51,.098,.65,.087)
  put(M,0,.181,.77,.449,.044,.46,.06)
 if stage==2:
  put(A,0,.18,.947,.37,.06,.033)
def coach():
 bus=part=='bus';boat=part=='tram_boat';driver=part!='sub_car';train=not(bus or boat)
 w=1.28 if bus else 2.24 if boat else 1.88
 l=5.5 if bus else 7
 f=.76 if bus else .58 if boat else .764
 h=f+2.42;u=w-.24 if boat else w;v=l-1.2 if boat else l
 if stage==0:
  if boat:
   box(W,0,0,.29,2*w,14,.58,.98,n=6)
   box(D,0,0,.362,2*w+.06,14,.115,1,n=6)
  else:
   box(G,0,0,f-.121,2*w,2*l,.242,.29)
   box(D,0,0,.38,2*w-.86,2*l-.8,.32,.1)
  box(W,0,0,h+.12,2*u,2*v,.24,.34,n=5)
  box(G,0,0,h+.33,1.62,v*1.3,.18,.088,0)
  for b in both:
   # side panels 
   box(W,b*(u-.069),0,f+.39,.138,2*v-.6,.78)
   box(M,b*(u-.063),0,f+.765,.146,2*v-.6,.16)
   box(V,b*(u-.065),0,f+1.61,.095,2*v-.6,1.53)
   box(D,b*(u-.068),0,h-.054,.136,2*v-.6,.108)
   box(W,0,b*(v-.084),f+.439,2*u-.56,.168,.878)
   box(V,0,b*(v-.069),f+1.649,2*u-.56,.11,1.542)
   for i in both:
    box(W,b*(u-.16),i*(v-.16),f+1.21,.32,.32,2.42,.09)
   if not boat:
    for i in both:
     y=i*(l-1.94)
     for dy in ([0] if bus else [-.64,.64]):
      disk(R if bus else D,b*(w-.21 if bus else .75),y+dy,.509 if bus else .34,.509 if bus else .34,.38 if bus else .16,0,8 if far else 24)
   if bus:box(S,b*.65,0,h+.507,.067,6,.176)
  if driver:box(D,0,-v+.17,f+2.23,2*u-.53,.32,.38,.06,1)
 if far:
  for b in both:
   panel(M,1,b*v+b*.002,f+.76,0,.12,2*u-.61,b)
   panel(I,1,-v-.002,f+.46,b*(u-.61),.14,.48,-1)
   panel(E,1,v+.002,f+.5,b*(u-.55),.16,.36)
  if driver:board(0,-v+.015,f+2.22,1.76,.37,.084)
 if stage==1:
  for b in both:
   if bus:
    for j in range(7):box(S,0,j-3,h+.456,1.48,.08,.077)
   for j in range(8):
    box(S,b*.813,-v*.5+j*v/7,h+.33,.035,.45,.06)
   for j in range(1,10):
    y=(v-.32)*(j/5-1)
    if min(abs(y-t) for t in [-v+.99,v-.99])<.78:continue
    box(D,b*(u-.07),y,f+1.616,.15,.088,1.564)
   for i in both:
    y=i*(v-1.07)
    if not boat and (not bus or b==1):
     mark('door',b*u,y,f)
     for k in both:
      t=y+k*.35
      box(D,b*(u-.019),t,f+.43,.057,.699,.86)
      for edge in both:box(D,b*(u-.029),t+edge*.324,f+1.565,.089,.051,1.43)
      box(D,b*(u-.019),t,f+2.207,.059,.69,.146)
      box(W,b*(u+.014),t,f+.458,.023,.641,.838,.066,0)
      for edge in both:box(W,b*(u+.014),t+edge*.284,f+1.536,.023,.056,1.37)
      box(W,b*(u+.014),t,f+2.182,.023,.641,.116,.048,0)
      box(S,b*(u+.029),t,f+.89,.021,.552,.043)
      box(S,b*(u+.029),t,f+2.115,.021,.552,.043)
      box(M,b*(u+.035),t,f+.765,.023,.64,.16)
      box(H,b*(u+.032),t,f+.151,.022,.45,.04)
     box(H,b*(u+.009),y,f+2.329,.034,1.14,.052)
    if boat:
     disk(S,b*2.12,i*5.98,.877,.044,.594)
     disk(S,b*2.12,i*4.2,.877,.044,.594)
     box(W,b*2.12,i*5.09,1.16,.075,1.85,.072)
     disk(A,b*1.38,i*6.45,.721,.09,.282)
     disk(D,b*1.38,i*6.45,.88,.157,.065)
    else:
     for dy in ([0] if bus else [-.64,.64]):
      t=i*(l-1.94)+dy;x=w-.016 if bus else .83;z=.509 if bus else .34
      disk(S,b*x,t,z,.321 if bus else .214,.052,0,16)
      disk(D,b*(x+.03),t,z,.245 if bus else .16,.041,0)
      disk(M,b*(x+.057),t,z,.134 if bus else .1,.025,0)
      if train:disk(S,0,t,z,.11,1.53,0,8)
   for j in range(3):
    y=(j-1)*(v-1.91)
    disk(A,b*(u-.86),y,f+1.21,.029,2.42,n=8)
   disk(S,b*(u-.86),0,h-.33,.034,2*v-3.48,1,8)
   box(I,b*.54,0,h-.026,.126,2*v-.45,.052)
   mark('lamp',b*.54,0,h-.052)
   box(D,b*(u-.61),-v+.002,f+.467,.597,.047,.268,.108,1)
   box(I,b*(u-.61),-v-.018,f+.468,.476,.03,.136,.064,1)
   box(E,b*(u-.55),v,f+.51,.364,.045,.19,.065,1)
   box(K,b*(u-.55),v+.026,f+.51,.294,.02,.1,.04,1)
   box(M,0,b*v,f+.76,2*u-.61,.032,.12)
   if boat:mark('door',b*w,0,f)
  if driver:
   board(0,-v+.015,f+2.22,1.76,.37,.084)
   box(G,-.48,-v+.41,f+.44,1.16,.48,.88,.088)
   box(Q,-.48,-v+.41,f+.903,.53,.24,.052)
  else:
   for b in both:box(D,0,b*(v-.184),f+1.06,.94,.072,2.12)
  for b in both:
   box(D,0,b*(v-1.89),h-.211,1.137,.136,.422,.076,1)
   box(Q,0,b*(v-1.97),h-.21,1.009,.042,.31,.05,1)
 if not far:
  if driver:chair(-.49,-v+1.09,f)
  for b in both:
   for j in range(5 if boat or bus else 8):
    y=(j-(2 if boat or bus else 3.5))*(1.26 if boat else 1.08)
    chair(b*(u-.46),y,f,b if train else 0)
    if boat:chair(b*(u-1.02),y,f)
 if stage==2:
  for b in both:
   if train:
    for j in range(9):
     y=(j-4)*.91;x=b*(u-.86)
     box(G,x,y,h-.426,.037,.048,.2)
     for i in both:bar(A,(x,y,h-.52),(x,y+i*.108,h-.69),.029,.036)
     disk(D,x,y,h-.69,.025,.234,1,8)
   elif bus:
    for i in both:
     for j in range(8):
      disk(S,b*(w+.044),i*(l-1.94)+.19*cos(j*pi/4),.509+.19*sin(j*pi/4),.029,.028,0,6)
   else:
    for j in range(7):disk(R,b*2.282,(j-3)*1.69,.355,.239,.134,0,16)
   for j in range(8):box(S,b*(u-.066),j*.22-.77,f+.322,.158,.146,.031)
  slots(0,v+.004,f+.244,.741,5)
def lift():
 gon=part=='lift_gondola';w=1.5;h=2.81 if gon else 3.52;r=1.44 if gon else .21
 if stage==0:
  for z in (.17,h-.17):
   box(W,0,0,z,2.986,2.986,.34,r,n=10)
   box(A if gon else M,0,0,z,3,3,.134,r,n=10)
  box(V,0,0,h/2,2.94,2.94,h-.68,r-.03,n=10)
  for b in both:
   box(D,b*(1.4 if gon else 1.32),0,h/2,.16,.21,h-.68)
  if gon:
   disk(D,0,0,h+.1,.78,.2,n=8 if far else 32)
   box(W,0,0,h+.56,.28,.39,.74)
   disk(S,0,0,h+.94,.236,.64,1,8 if far else 20)
  else:board(0,-1.49,3.285,2.22,.441)
  mark('door',0,-1.45,.34)
 if stage==1:
  for b in both:
   box(D,b*.57,-1.331,h/2,.078,.27,h-.58)
   box(M,b*.02,-1.476,h/2,.035,.033,h-.68)
   box(S,b*.12,-1.479,h/2,.037,.042,.56)
   for z in (.36,h-.36):
    box(H,0,0,z,2.956,2.956,.05,r-.024,n=10)
   if gon:
    box(M,0,.824,.744,1.52,.48,.144,.092)
    box(S,b*.56,.83,.51,.12,.31,.34)
    mark('seat',b*.37,.824,.82)
    disk(A,0,b*.319,h+.94,.169,.048,1,16)
   else:
    box(S,b*1.34,-1.26,h/2,.216,.21,h-.64)
    box(S,b*1.34,1.26,h/2,.216,.21,h-.64)
    box(D,b*.95,-1.47,1.42,.327,.117,.73,.076,1)
    box(Q,b*.95,-1.539,1.54,.27,.034,.27)
    disk(J,b*.95,-1.537,1.24,.082,.034,1)
  box(I,0,0,h-.366,1.41,.33,.064,.133)
  mark('lamp',0,0,h-.4)
 if stage==2:
  for j in range(16):
   a=2*pi*j/16
   for z in (h-.24,):
    if gon:disk(S,1.36*cos(a),1.36*sin(a),h+.012 if z>1 else .012,.041,.026,n=8)
  if not gon:
   for b in both:
    for j in range(14):box(M,b*.48+j*.057*b,-1.469,1.9,.035,.023,.122)

def access():
 mast=part=='lift_mast';bike=part=='bike_stand'
 if mast:
  if stage==0:
   box(W,0,0,8.5,1.02,1.04,17,.14)
   box(D,0,0,.61,1.74,1.72,1.22,.15)
   box(M,0,0,17.21,7.6,.99,.42,.15,1)
   for b in both:disk(S,b*3,0,17.53,.47,.43,0,8 if far else 24)
  if stage==1:
   for b in both:
    bar(G,(0,0,13.81),(b*2.73,0,17),.28,.45,1)
    box(H,0,b*.52,8.914,.098,.029,15.4)
    for i in both:
     disk(D,b*3+i*.21,0,17.53,.35,.071,0,16)
     disk(A,b*3+i*.25,0,17.53,.176,.053,0,12)
    for j in range(11):box(S,b*.51,0,1.61+1.29*j,.048,.63,.091)
   box(G,0,0,.093,1.9,1.9,.186,.12)
  if stage==2:
   for b in both:
    for z in (.29,1.06):bolts(0,b*.867,z,1.2,8,r=.048)
    slots(0,b*.867,.411,.87,8)
 elif bike:
  if stage==0:
   box(D,0,0,.084,2.54,1.17,.168,.13)
   for b in both:
    box(W,b*.64,.329,.591,.62,.441,.86,.143,1)
    box(M,b*.64,.119,.813,.47,.109,.313,.057,1)
    for i in both:box(S,b*.64+i*.179,-.212,.247,.075,.664,.158)
  if stage==1:
   for b in both:
    disk(D,b*.64,.049,.807,.122,.076,1,16)
    disk(H,b*.64,.008,.807,.082,.023,1,16)
    for i in both:
     x=b*.64+i*.19
     bar(G,(x,-.54,.26),(x,.115,.64),.065,.074)
     for j in range(6):box(R,x,-.45+j*.086,.328,.09,.046,.041)
    slots(b*.64,.103,.375,.321,4)
  if stage==2:
   for b in both:
    for i in both:
     for j in range(4):disk(S,b*1.116,i*(.461-j*.112),.176,.038,.018,n=8)
 else:
  for j in range(4):
   x=(j-1.5)*1.14
   if stage==0:
    box(W,x,0,.54,.342,1.48,1.08,.146)
    box(D,x,0,1.114,.342,1.48,.068,.146)
    if j<3:box(V,x+.57,0,.52,.805,.051,.821,.084,1)
   if stage==1:
    box(D,x,0,.09,.369,1.5,.18,.141)
    box(H,x,0,1.062,.356,1.491,.039,.143)
    box(Q,x,-.46,1.162,.228,.294,.036,.049)
    for b in both:
     box(M,x,b*.741,.733,.116,.033,.469,.052,1)
     disk(I,x,b*.761,.868,.046,.027,1)
    if j<3:
     box(M,x+.57,0,.874,.798,.069,.078)
     mark('door',x+.57,0,0)
   if stage==2:
    slots(x,-.744,.243,.124,4)
    for i in both:bolts(x,i*.738,.459,.104,2,r=.018)
parts='hw_straight hw_straight_wall hw_lamp hw_gantry hw_pier hw_pier_sea hw_exit_sign hw_rest hw_gate hw_end st_road st_cross st_stop_bus st_bridge st_stairs st_rail st_lamp st_signpost st_map sub_entry sub_lift sub_platform sub_platform_end sub_car sub_head sub_tunnel sub_gate bus tram_boat lift_gondola lift_mast bike_stand'.split()
funcs=[highway,highway,lamp,portal,pier,pier,portal,shelter,portal,portal,street,street,shelter,path,path,path,lamp,post,shelter,path,lift,station,station,coach,coach,station,access,coach,coach,lift,access,access]
def finish():
 if part in ('hw_lamp','st_lamp'):
  for b in both:
   for j in range(5):
    disk(S,b*.216,0,.235+j*.093,.034,.022,0,10)
    disk(A,b*.231,0,.235+j*.093,.021,.019,0,6)
 if part=='st_signpost':
  for j in range(4):
   z=1.774+j*.104
   disk(W if j<3 else H,0,0,z,.157,.069,n=24)
   for b in both:
    disk(S,0,b*.155,z,.028,.024,1,8)
    disk(S,b*.155,0,z,.028,.024,0,8)
 if part=='hw_exit_sign':
  for b in both:
   for j in range(4):disk(S,b*.201,0,.212+j*.14,.038,.029,0,10)
 if part=='bike_stand':
  for b in both:
   for i in both:
    disk(S,b*.64+.182*i,-.51,.315,.053,.052,0,12)
    disk(A,b*.64+.213*i,-.51,.315,.029,.022,0,8)
 if part=='lift_mast':
  for b in both:
   for k in range(8):
    disk(S,b*.52,0,2.03+k*1.36,.106,.035,0)
    disk(A,b*.551,0,2.03+k*1.36,.052,.033,0,8)
 if part=='st_lamp':
  for b in both:
   for k in range(8):
    box(S,b*.118,0,2.73+k*.129,.039,.212,.062,.027,0,n=2)
 # service plates, ribbed extrusions, wear strips and replaceable fittings
 if part in ('hw_gate','hw_gantry','hw_end'):
  d=.96 if part=='hw_gate' else .56
  for b in both:
   for i in both:
    x=7.78*b;y=i*(d/2+.063)
    box(S,x,y,.284,.369,.023,.25,.046,1)
    for j in range(5):box(D,x,y+i*.014,.214+j*.036,.23,.026,.018)
    for j in range(4):
     disk(A,x+.14*(-1)**j,y+i*.014,.204+.16*(j//2),.019,.021,1,6)
    if part!='hw_end':
     for k in both:
      box(D,x+k*.153,i*(d/2+.024),2.61,.051,.032,3.84)
      for j in (0,1,2):box(J,x+k*.153,i*(d/2+.046),1.25+j*.43,.04,.026,.32,.018,1,n=2)
    else:
     for j in range(6):
      disk(S,b*(.77+j*1.21),i*.304,.917,.048,.023,1,8)
 if part in ('hw_exit_sign','st_lamp','lift_mast','st_signpost','st_map','st_stop_bus'):
  if part=='st_stop_bus':bases=[(-2.34,.85),(2.34,.85)]
  elif part=='st_map':bases=[(-.97,0),(.97,0)]
  else:bases=[(0,0)]
  for x,y in bases:
   r=.32 if part=='hw_exit_sign' else .306 if part=='st_signpost' else .92 if part=='lift_mast' else .246
   if part!='lift_mast':
    box(S,x,y,.048,2*r,2*r,.096,.07)
   for i in both:
    for j in both:
     t=.19 if part=='lift_mast' else .1
     u=x+i*(r-.043);v=y+j*(r-.043)
     disk(D,u,v,t,.034,.022,n=8)
     disk(A,u,v,t+.018,.026,.024,n=6)
  if part in ('hw_exit_sign','st_lamp','st_signpost'):
   ex=part=='hw_exit_sign';p=part=='st_signpost'
   for i in both:
    for j in both:
     if p:
      disk(S,i*.069,j*.069,1.46,.035,1.52,n=8)
     else:
      box(S,i*.091,j*.137,1.87,.04,.035,1.59,.015,n=2)
   for j in range(3):
    disk([S,M,D][j],0,0,1.04+j*.08,.193,.053,n=20)
   if ex:
    for b in both:
     box(W,0,b*.133,2.68,2.71,.18,.134,.06,1)
     for j in range(10):
      box(H if j<3 else S,b*(.18+j*.113),-.229,2.68,.081,.026,.065,.028,1,n=2)
      disk(S,b*(.16+j*.114),-.145,3.931,.031,.026,1,8)
     for z in (.18,.77):bolts(0,b*.208,z,.313,4)
     bar(S,(0,.014,1.93),(b*.91,.014,2.66),.072,.09,1)
   elif p:
    for j in range(12):
     a=pi*j/6
     disk(S,.217*cos(a),.217*sin(a),.335,.027,.392,n=8)
     disk(A,.174*cos(a),.174*sin(a),.115,.035,.044,n=8)
    for z in (.14,.555,2.231,3.22):disk(M,0,0,z,.237 if z<1 else .151,.042,n=20)
   else:
    for j in range(12):disk(S,.232*cos(j*pi/6)/max(abs(cos(j*pi/6)),abs(sin(j*pi/6))),.235*sin(j*pi/6)/max(abs(cos(j*pi/6)),abs(sin(j*pi/6))),.725,.022,.128,n=8)
    for b in both:
     for j in range(9):disk(A,-1.5+j*.134,b*.178,4.711,.028,.023,1,8)
  if part=='st_map':
   for b in both:
    box(D,0,b*.069,.389,1.57,.044,.187,.062,1)
    for j in range(11):
     x=(j-5)*.129
     box(M if j%4 else A,x,b*.094,.39,.09,.031,.113,.035,1)
     disk(I,x,b*.139,2.35,.03,.034,n=8)
  if part=='st_stop_bus':
   for b in both:
    for j in range(12):
     box(S,b*(.09+j*.201),0,2.44,.057,1.74,.068,.03,0,n=2)
     disk(I,b*(.099+j*.192),-1.129,2.57,.045,.025,1,8)
 if part=='st_rail':
  for x in (-.918,0,.918):
   box(D,x,0,.061,.155,.159,.122,.034)
   for b in both:
    for z in (.245,.844):
     disk(D,x,b*.059,z,.061,.025,1,12)
     disk(A,x,b*.072,z,.034,.016,1,8)
   for z in (.32,.751,.916,.665):box(S,x,0,z,.134,.133,.038,.029)
  for j in range(2):
   for k in range(4):
    x=-.918+j*.918+(k+1)*.918/5
    for z in (.287,.788):disk(M,x,0,z,.035,.074,n=8)
    box(W,x,0,.531,.058,.067,.357,.023)
 if part=='bike_stand':
  for b in both:
   x=b*.64
   for j in range(6):
    box(S,x,.21+j*.048,1.022,.33,.028,.026,.012,n=1)
    disk(A if j<2 else H,x-.15+j*.06,.057,.974,.02,.022,1,8)
   for i in both:
    for z in (.259,.531):
     disk(D,x+i*.312,.34,z,.064,.025,0)
     disk(S,x+i*.33,.34,z,.041,.023,0,8)
    box(H,x+i*.314,-.18,.176,.049,.56,.025,.022)
 if part=='hw_rest':
  for b in both:
   for j in range(6):box(S,.2+b*.318,3,.341+j*.091,.025,.364,.046,.021,0)
 if part in ('lift_gondola','sub_lift'):
  gon=part=='lift_gondola';h=2.81 if gon else 3.52
  for b in both:
   for j in range(9):
    disk(S,b*.569,-1.468,.515+j*.21,.028,.022,1,8)
   if gon:
    for i in both:
     bar(S,(0,b*.11,h+.81),(i*.91,b*.11,h+.028),.076,.116,1)
     disk(A,i*.91,b*.11,h+.044,.104,.086,n=12)
    for j in range(10):
     t=j*.262+.282
     disk(S,b*1.48,0,t,.054,.033,0,8)
   else:
    for j in range(7):box(S,b*.974,-1.5,.551+j*.076,.293,.079,.046,.02,1)
 if part=='sub_gate':
  for j in range(4):
   x=(j-1.5)*1.14
   for b in both:
    for i in both:
     disk(S,x+b*.171,i*.474,.346,.042,.023,0,8)
     box(S,x+b*.173,i*.41,.746,.025,.214,.296,.052,0)

def build():
 global stage,group,hulls,part,far,hw,wall,sea,cross,faces,blocks,signs,anchors
 data={}
 for stage in range(3):
  for part,fn in zip(parts,funcs):
   for far in ([False,True] if not stage else [False]):
    hw=part=='hw_lamp';wall=part.endswith('wall');sea=part.endswith('sea');cross=part.endswith('cross')
    key=part+('_far' if far else '')
    faces,blocks,signs,anchors,group,hulls=data.get(key,([],[],[],{},0,[]))
    fn()
    if far:
     if part in ('hw_gate','hw_end','hw_gantry'):
      d=.96 if part=='hw_gate' else .56
      h=9 if part=='hw_gate' else 1.14 if part=='hw_end' else 7.6
      for b in both:
       panel(M,1,b*(d/2+.002),h-.22,0,.22,15.14,b)
       panel(H,1,b*(d/2+.004),h-.22,0,.06,14.8,b)
     if part=='st_rail':
      box(H,0,0,.85,1.836,.064,.048)
     if part in ('st_road','st_cross'):
      for b in both:
       if cross:
        for i in both:
         box(W,b*3.6,i*4.75,.156,.2,2.5,.012)
         box(W,i*4.85,b*3.6,.156,2.3,.2,.012)
         box(A,b*3.97,i*4.52,.157,.36,.71,.014)
       else:box(W,b*3.6,0,.156,.2,12,.012)
     if part in ('st_lamp','hw_lamp'):box(G,0,0,.072,.52,.52,.144)
     if part=='hw_exit_sign':
      box(S,0,0,.048,.64,.64,.096)
      box(W,0,0,2.68,2.71,.4,.134)
      box(H,0,-.284,3.96,2.11,.022,.047)
     if part=='st_signpost':box(S,0,0,.048,.612,.612,.096)
     if part in ('st_stop_bus','st_map'):
      for b in both:box(S,b*(2.34 if part=='st_stop_bus' else .97),.85 if part=='st_stop_bus' else 0,.048,.492,.492,.096)
     if part=='sub_entry':
      box(W,0,0,2.93,.45,9,.1)
     if part=='lift_mast':box(G,0,0,.093,1.9,1.9,.186)
     if part=='hw_pier_sea':box(D,0,0,-18.91,4.78,4.58,1.92,.62)
     
    if stage==2:finish()
    data[key]=faces,blocks,signs,anchors,group,hulls
 return data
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
targets={};palettes={}
for key,(faces,blocks,signs,anchors,_,hulls) in build().items():
 col=bpy.data.collections.new(key);bpy.context.scene.collection.children.link(col)
 faces=clean(faces,blocks)
 if half_length:= {'st_bridge':9,'st_stairs':2.5,'sub_entry':4.5}.get(key.removesuffix('_far')):
  faces=[(g,m,[(x,max(-half_length,min(half_length,y)),z) for x,y,z in pts]) for g,m,pts in faces]
 base=key.removesuffix('_far')
 src=limits(faces)
 if key==base:
  dst=src[:]
  
  if base in ('bus','sub_car','sub_head'):dst[1]=(-5.5,5.5) if base=='bus' else (-7,7)
  targets[key]=dst
 else:dst=targets[base]
 def fit(pt):
  return tuple(round(c+(dst[i][0]-src[i][0])*(src[i][1]-c)/(src[i][1]-src[i][0])+(dst[i][1]-src[i][1])*(c-src[i][0])/(src[i][1]-src[i][0]),6) for i,c in enumerate(pt))
 faces=[(g,m,[fit(pt) for pt in pts]) for g,m,pts in faces]
 anchors={k:[fit(pt) for pt in v] for k,v in anchors.items()}
 me=mesh(key,faces)
 if key==base:palettes[key]=list(me.materials)
 else:
  for m in palettes[base]:
   if m.name not in me.materials:me.materials.append(m)
 if base in ('hw_gantry','hw_gate','hw_exit_sign','st_map','sub_entry') and signs:
  for pts,a,b in signs:
   anchors.setdefault('lamp',[]).append([round(sum(pt[k] for pt in pts)/4,4) if k!=2 else round(max(pt[k] for pt in pts)+.037,4) for k in range(3)])
 col['anchors']=json.dumps(anchors)
 for j,(pts,a,b) in enumerate(signs):
  pts=[fit(p) for p in pts]
  pts=[tuple(v if i!=a else fit([c-.004*b if j==a else c for j,c in enumerate(orig)])[a]+.004*b for i,v in enumerate(pt)) for orig,pt in zip(signs[j][0],pts)]
  sg=mesh('sign_%s_%02d'%(key,j+1),[(0,B,pts)])
  uv=sg.uv_layers.new()
  for i,p in enumerate(pts):
   u=[q[1-a]*(-b if a else b) for q in pts];v=[q[2] for q in pts]
   uv.data[i].uv=((u[i]-min(u))/(max(u)-min(u)),(v[i]-min(v))/(max(v)-min(v)))
print('saving')
json.dump(dict(outline=[[x,z,names[m]] for z,x,m in profile()],material='outgoing edge; close last to first',paint=dict(z=.002,solid=[[-7.12,.14],[-.13,.1],[.13,.1],[7.12,.14]],dashed=[[-3.62,.12],[3.62,.12]],length=3,period=6,first_center=3)),open('profile.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('KIT.blend'),compress=True)
