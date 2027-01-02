"""Generate slope inserts and freestanding coastal rocks. No external assets."""
import bpy, math, json
from math import sin,cos,pi,tan,radians
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
colors=dict(rock_warm='d3bb92',rock_warm2='b3966c',rock_white2='cfd9dc',rock_grey='8d8c9a',
 rock_grey2='6a6879',nite_a='3b3550',rock_white='eef0ea',grass='86c79a',grass_dry='c2b67c',
 grass_sky='bfe6d4',grass_nite='4a4560',water_foam='ffffff')
for name,h in colors.items():
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    rgb=[int(h[j:j+2],16)/255 for j in (0,2,4)]
    m.diffuse_color=tuple(((x+.055)/1.055)**2.4 for x in rgb)+(1,)
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
palettes=dict(d=('rock_warm','rock_warm2','grass_dry'),f=('rock_white2','rock_grey','grass'),
 x=('rock_grey2','nite_a','grass_nite'),r=('rock_white','rock_white2','grass_sky'))
sizes=dict(wall_a=(24,18),wall_b=(24,18),band=(30,5),rib=(10,26),peak=(30,20),scree=(14,2))
jobs=[('mt_'+k+'_'+s,k,s,*wh) for k in palettes for s,wh in sizes.items()]
jobs.extend([('sea_stack_a','f','stack',11,18),('sea_stack_b','f','stack',15,30),('sea_arch','f','arch',30,18)])
T=2*pi
Z=V((0,0,1))
def direction(a):return V((cos(a),sin(a),0))
def face(v,m,s=False):
    faces.append(tuple(v));mats.append(m);smooth.append(s)
def strip(rows,mat,wrap=True,cap=False,soft=False,tag='rock'):
    first=len(faces)
    for j,points in enumerate(rows):
        cur=list(range(len(pts),len(pts)+len(points)))
        pts.extend(map(V,points))
        if j:
            for i in range(len(cur)-int(not wrap)):
                k=(i+1)%len(cur)
                face([last[i],last[k],cur[k],cur[i]],mat(i,j-1),soft)
        elif cap:face(cur[::-1],mat(0,0))
        last=cur
    if cap:face(cur,mat(0,j-1))
    groups.append((first,len(faces),tag))
def bounds():
    return [(min(v[i] for v in pts),max(v[i] for v in pts)) for i in range(3)]
def normalize(box):
    old=bounds()
    for p in pts+anchor:
        for k,(a,b) in enumerate(box):
            l,h=old[k];p[k]=a+(p[k]-l)*(b-a)/(h-l)
def clump(p,angle):
    # Three low sprays and a fan of folded blades on the exposed lip.
    for j in range(1 if far else 3):
        center=p+direction(angle+2.4*j)*(.19 if j else 0)
        r=.42 if not j else .26
        n=5 if far else 10
        def leaf(a,z,q):
            return center+direction(a)*r*q*(1+.12*sin(3*a))+Z*r*(z+.13*cos(5*a)*q)
        profile=[(-.2,.65),(.5,1),(1,.39)] if far else [(-.25,.55),(.18,.94),(.51,1),(.84,.62),(1,.16)]
        strip([[leaf(T*i/n,z,q) for i in range(n)] for z,q in profile],lambda i,j:green,soft=True,tag='shrub')
    for j in range(3 if far else 8):
        a=j*2.4+angle;u=direction(a);v=Z.cross(u)
        base=p+V((.36,0,-.14))+u*.08
        def blade(t,b):
            return base+u*(.24*t*t+.026*abs(b))+Z*t*(.46+.09*cos(a))+v*.069*b*(1-.8*t)
        strip([[blade(t,b) for b in ([-1,1] if far else [-1,0,1])] for t in ([0,1] if far else [0,.38,.72,1])],lambda i,j:green,False,tag='blade')
def block(j,x,y,w,d,h,dx=0,dy=0,base=-3,mode='closed',top=.73):
    # An irregular quarried footprint, with broad faces separated by narrow arrises.
    opened=mode=='slope'
    chip=mode=='stone'
    tower=mode=='tower'
    a=seed+j*2.176
    turn=.24*sin(a)+(.18 if k=='x' else 0)
    if chip:turn=.79*sin(a)
    N=(4 if far else 10) if chip else (6 if far else 24)
    if kind=='band' or kind=='rib':N=4 if far else (28 if kind=="rib" else 22)
    if far and (kind.startswith('wall') or kind=='stack'):N=5
    if kind=='arch':N=6 if far else 28
    if tower:N=9 if far else 38
    # Distinct bevels at foot and crown. Most of the height is a single fracture face.
    prof=[(0,.82),(.074,1),(.16,1.02),(.21,.996),(.27,1.0),(.68,.94),(.77,.963),(.835,.952),(.91,.91),(.971,top+.08),(1,top)]
    if k=='f':prof[5:8]=[(.69,.975),(.81,.95),(.87,.943)]
    if chip:prof=[(0,.79),(.44,1),(.59,1.06),(.77,.95),(.88,.89),(.97,.72),(1,.56)]
    if tower:
        prof=[(0,.86),(.07,.79),((-base)/(h-base),.64),(.19,.78),(.27,.75),(.37,.625),(.435,.58),(.51,.73),(.565,.88),(.63,.85),(.79,1.02),(.88,1.09),(.92,1.02),(.98,.93),(1,.79)]
    if far:
        if chip:prof=[(0,1),(1,.75)]
        elif tower:prof=[prof[i] for i in (0,2,6,8,11,14)]
        else:prof=[prof[i] for i in (0,2,8,10)]
    def point(i,t,r):
        u=i/N
        b=pi+pi*u if opened else T*u+pi/4
        X,Y=cos(b),sin(b)
        f=(abs(X)**5+abs(Y)**5)**(-.2)
        if opened and i in (0,N):Y=0
        bevel=.07*sin(3*b+a)+.05*cos(5*b-a)
        if not far and stage>=2:
            bevel+=.029*cos(9*b+a+2*t)
        X*=f*(1+bevel);Y*=f*(1+bevel)
        if opened:X,Y=X+turn*Y,Y*(1+.18*X*sin(a))
        else:X,Y=X*cos(turn)-Y*sin(turn),Y*cos(turn)+X*sin(turn)
        # Terminating saw cuts along one flank only.
        if not far and stage==3 and j%3==1 and not chip:
            r-=.13*max(0,cos(b-a))**5*max(0,1-abs(t-.21)/.065)
        if not far and not tower:
            r+=.055*sin(2*b+a+12*t)*sin(pi*t)
        r*=1+.047*sin(3*b+5*t+a)*sin(pi*t)
        lift=(.038 if k=='d' else .112 if k=='x' else .061)*X+.035*cos(b*3+a)
        z=t+lift*sin(pi*t)
        if tower and t<=-base/(h-base)+.0001:z=t
        if not far and t>0 and t<1 and not tower:
            z+=.011*sin(4*b+a+9*t)
        # Tilt the fracture plane of unplanted crowns. Leave terrace caps level.
        planted=kind.startswith('wall') and j in (1,3)
        if not planted and not tower and kind!='arch' and not (chip and j==0):
            pitch={'d':.067,'f':.115,'x':.225,'r':.15}[k]
            if kind=='peak':pitch*=1.37
            if chip:pitch=.16
            if kind=='stack':pitch=.08
            if kind=='rib' and j==0:pitch=0
            z+=pitch*(.5 if j%2 else -.5)*r*X*t
        return V((x+t*dx+.5*w*r*X,y+t*dy+d*r*Y*(1 if opened else .5),base+(h-base)*z))
    rings=[[point(i,t,r) for i in range(N+int(opened))] for t,r in prof]
    start=len(faces)
    strip(rings,lambda i,j:dark,not opened,tag=mode)
    if not chip:face(list(range(len(pts)-len(rings)*len(rings[0]),len(pts)-(len(rings)-1)*len(rings[0])))[::-1],dark)
    face(list(range(len(pts)-len(rings[-1]),len(pts))),green if tower or (kind=='arch' and j>=3) or (k=='f' and kind.startswith('wall') and j in (1,3)) else light)
    groups[-1]=(start,len(faces),mode)
    center=V((x+dx,y+dy-(d*top*.49 if opened else 0),h))
    if tower:
        edge=rings[1 if far else 2]
        waves=[]
        for f in ([1,0] if far else [1,.74,.48,.18,0]):
            waves.append([p+(p-V((x,y,0))).normalized()*f*(.69+.2*sin(i*T/N*5))+Z*.055*sin(pi*f) for i,p in enumerate(edge)])
        strip(waves,lambda i,j:'water_foam',tag='foam')
    return center

def carve():
    flip=-1 if index%2 else 1
    if kind.startswith('wall'):
        # x, span, projection, skyline. The planted steps are actual block tops.
        plan=[(-5,11.6,2.1,18),(-6.2,7.9,5.6,8),(-10.2,3.4,3.1,12),
              (1.2,4.7,4.3,5.1),(0,3.7,1.85,14.1),(5,6.1,2.8,9),(9.9,4.1,1.2,3.2)]
        if k=='f':plan=[(-6.1,8.3,2,16),(-6,5.8,5.4,7),(-10,3.7,3.5,11),(.8,4,4.7,5),
                 (-3.6,2.85,3.8,18),(-.8,2.65,2.4,12),(4.9,3.7,2.85,9.7),(8,3,1.4,6),(10.6,2,1,3)]
        if flip<0:plan[2],plan[5]=(-10.1,3.6,3.3,8.4),(4.4,5.4,2.9,11.4)
        for j,(x,w,d,h) in enumerate(plan):
            c=block(j,flip*x,0,w,d,h*(1+.09*cos(seed+j)),flip*(.52*sin(j+seed)+(.83 if k=='x' else 0)),mode='slope',top=.85 if j in (1,3) else .64+.14*sin(j+seed))
            if j in (1,3):
                anchor.append(c+V((-.57,0,0)))
                clump(c+V((.34,0,0)),seed+j)
        depth=6
    elif kind in ('rib','band'):
        if kind=='rib':
            plan=[(-1.8,4.8,2.1,26,-.73),(-.8,5.4,3.5,14,.7),(1.65,5,5,7,.6),(-3.55,3.2,4.1,10,.3),(3.9,2,2.5,3,-.4)]
            depth=[16.75,16.74,15.45,16.74][list(palettes).index(k)]
        else:
            plan=[(-10,9.4,1.78,5,.41),(-2.15,5.1,3.4,2.7,-.4),(3.9,5.8,2.3,1.55,.2),(10,3.3,1.9,3.1,-.29),(14,2.7,.94,1,.07)]
            depth=3.3
        for j,(x,w,d,h,s) in enumerate(plan):
            block(j,x*flip,0,w,d,h*(1+.14*sin(j+seed)),s,mode='slope',top=.63+.14*cos(seed+j))
    elif kind=='scree':
        for j in range(26):
            row=0 if j<4 else 1 if j<10 else 2 if j<17 else 3
            m=j-[0,4,10,17][row]
            x=(-4.2+row*.53)+m*[1.83,1.55,1.65,1.34][row]
            r=(2.85 if j==0 else (1.86-.32*row)*(.7+.37*sin(seed+3.8*j)))
            block(j,x,-1.35-1.54*row+.32*cos(j*2.4),r*1.2,r*.88,2 if j==0 else min(1.87,r*(.74+.27*cos(j+seed))),.14*r,0,-3 if j==0 else -.26*r,'stone')
        depth=6.4
    elif kind=='peak':
        plan=[(-6,4,11,9,20,-1,2),(-1,4,8,8,12,1,1),(3,5,7,7,16,1,1),
          (8,2,10,10,8,1,1),(-6,-2,12,9,10,-1,1),(0,-6,13,10,5,-1,2),
          (10,-6,7,6,3,-1,1),(-10,1,5,7,14,1,1)]
        for j,(x,y,w,d,h,dx,dy) in enumerate(plan):
            c=block(j,x*flip,y,w,d,h*(1+.09*sin(seed+j)),dx*flip,dy,top=.52+.16*cos(seed+j))
            # Planting locations are measured on the sloping caps by ray cast.
        depth=24.6
    elif kind=='stack':
        sign=1 if name.endswith('a') else -1
        c=block(0,-2*sign,-1.8,6,6,H,4.4*sign,4.1,mode='tower')
        anchor.extend([c,c+V((.83,0,0))])
        clump(c+V((-1,0,0)),seed)
        block(1,-3*sign,-2.7,4.2,4.7,.58*H,1*sign,.9,top=.52)
        block(2,-3*sign,-3,3.8,4,.29*H,-.34*sign,-.6)
        depth=.82*W
    else:
        # Independent abutments with two overlapping capstones.
        block(0,-10,-1,7,8,13,-.3,2)
        block(1,11,1,4.3,4.6,15,-.23,1)
        block(2,-11,-3,6,5,7,-.9,-1)
        block(3,-4,1,15,6,17,-.45,1,9)
        c=block(4,6,2,12,5,15,.5,1,10)
        clump(c,seed)
        depth=12
    if kind=='rib':
        normalize([(-5,5),(-5,0),(-3,H)])
        lean=tan(radians(25))
        factor=max(0.01,depth-H*lean)
        scale=min((factor+p.z*lean)/(-p.y) for p in pts if p.y<-.001)
        for p in pts:p.y=p.y*scale+p.z*lean
    else:
        box=(-depth,0) if kind.startswith('wall') or kind in ('band','scree') else (-depth/2,depth/2)
        if kind=='stack':
            # Retain the waterline when sizing the green tuft.
            for p in pts+anchor:
                if p.z>0:p.z*=H/(H+.46)
            for p in pts:
                if p.z>H-.12:p.z=H
        if kind.startswith('wall'):
            # Fit only above the upper planting tier so both LODs share root heights.
            pivot=max(p.z for p in anchor)+.7
            high=max(p.z for p in pts)
            for p in pts:
                if p.z>pivot:p.z=pivot+(p.z-pivot)*(H-pivot)/(high-pivot)
        normalize([(-W/2,W/2),box,(-3,H)])
def combine_planes():
    # Dissolve nearly flat joints inside each stone, never across shells.
    from mathutils.geometry import normal
    oldgroups=groups[:];groups.clear()
    keep=[]
    for start,end,tag in oldgroups:
        a=len(keep)
        if not far and tag in ('stone','slope','closed','tower'):
            edges={};normals={}
            for i in range(start,end):
                normals[i]=normal([pts[v] for v in faces[i]])
                for u,v in zip(faces[i],faces[i][1:]+faces[i][:1]):
                    edges[u,v]=i
            pairs=sorted((normals[i].dot(normals[edges[v,u]]),i,edges[v,u],u,v) for (u,v),i in edges.items() if (v,u) in edges and u<v)
            for score,i,j,u,v in reversed(pairs):
                if score<.9978:break
                p,q=faces[i],faces[j]
                if not p or not q or len(set(p)&set(q))!=2:continue
                if normals[i].dot(normals[j])<.9978:continue
                s=p.index(v);t=q.index(u)
                f=p[s:]+p[:s]+(q[t:]+q[:t])[1:-1]
                faces[i]=f;faces[j]=()
                normals[i]=normal([pts[v] for v in f])
        keep.extend(i for i in range(start,end) if faces[i])
        groups.append((a,len(keep),tag))
    for seq in (faces,mats,smooth):seq[:]=[seq[i] for i in keep]
def save():
    combine_planes()
    combine_planes()
    label=name+('_far' if far else '')
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(pts,[],faces)
    slots=sorted(set(mats))
    for s in slots:mesh.materials.append(bpy.data.materials[s])
    for poly,m,s in zip(mesh.polygons,mats,smooth):
        poly.material_index=slots.index(m);poly.use_smooth=s
    for a,b,tag in groups:
        if tag in ('shrub','blade','foam'):continue
        for poly in list(mesh.polygons)[a:b]:
            if mats[poly.index]==green:continue
            n=poly.normal
            bright=n.z>.34 if k=='f' else n.z>-.22 and (n.z>.32 or n.x<.45)
            poly.material_index=slots.index(light if bright else dark)
    for e in mesh.edges:e.use_edge_sharp=True
    mesh.update()
    ob=bpy.data.objects.new(label,mesh)
    ob['sections']=json.dumps(groups)
    ob['sites']=json.dumps([tuple(p) for p in anchor])
    col=bpy.data.collections.new(label);scene.collection.children.link(col);col.objects.link(ob)
    col.hide_render=col.hide_viewport=label!='mt_d_wall_a'
for stage in (1,2,3):
    for index,(name,k,kind,W,H) in enumerate(jobs):
        seed=.73+index*2.39996
        light,dark,green=palettes[k]
        for far in (False,True):
            pts=[];faces=[];mats=[];smooth=[];groups=[];anchor=[]
            carve()
            if stage==3:save()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'MOUNTAIN.blend'),compress=True)


