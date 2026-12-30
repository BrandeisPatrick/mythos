"""Third day, second fire. A stray ember catches the nest under Kindrake's paw."""
from .shot import V,frame,focus,project,pose,joint,turn,move,points,floor
from .cast import first_fire
from .sets import *
from art import flame
from math import tau
from mathutils.noise import fractal
import numpy as np
from mathutils import Quaternion


def shell(loc,scale,rangle,inside,outside,trim):
    # Thin individual broken shell segments with visible inner faces.
    a,b,c=loc
    r=Random(int(3+scale*4))
    outline=[]
    edges=[]
    start=set(bpy.data.objects)
    for i in range(12):
        ang=i*2*pi/12
        h=r.uniform(-.12,.27)
        outline.append((cos(ang),sin(ang),h))
    for j,mat in enumerate((outside,inside)):
        pts=[]
        faces=[]
        factor=1-j*.076
        for i in range(6):
            t=(i+.46)/5.46
            for n,(x,y,h) in enumerate(outline):
                pt=V((x*sin(t*1.55)*.58,y*sin(t*1.55)*.58,-.64*cos(t*1.55)+h*t**4))
                locp=V(loc)+pt*scale*factor
                pts.append(locp)
                if i==5:edges.append(locp)
                one=i*12+n
                two=i*12+(n+1)%12
                if i<5:faces.append((one,two,two+12,one+12))
        faces.append(tuple(reversed(range(12))))
        mesh(pts,faces if not j else [f[::-1] for f in faces],mat,True,'Broken shell')
    for j in range(12):
        k=(j+1)%12
        mesh([edges[j],edges[k],edges[k+12],edges[j+12]],[(0,1,2,3)],trim,False,'Gold vein')
    group(set(bpy.data.objects)-start,loc,rangle,'Hatched')


def cave(r,slate,far):
    far_sky('#ff9193','#3246b1',(.47,'#ffd288'),3.6)
    for q in range(12):
        x=.12+(-1)**q*r.uniform(.32,1.7)
        y=r.uniform(1.68,2.53)
        height=r.uniform(1.65,2.83)
        beam((x,y,-.5),(x*.68,y,height),(.046,.031),far)
        for j in range(7):
            a=V((x*.82,y,.7+j*.13))
            b=a+V((r.uniform(-.4,.4),.22,r.uniform(.33,.79)))
            beam(a,b,(.017,.013),far)
            bead(b,(.136,.108,.046),far,n=11)
    # Fluted rock shelter with a view onto the distant caldera.
    for strand in range(7):
        y=1.95+strand*.47
        for side in [-1,1]:
            p=[]
            q=[]
            for t in range(11):
                for i in range(19):
                    a=.03+i*.112
                    x=cos(a)*2.17*side
                    z=sin(a)*2.9
                    b=fractal(V((x*1.6,y+.087*t,z*.65)),.84,2,4)
                    p.append((x*(1+.079*b),y+.086*t,z+.18*b))
                    n=len(p)-1
                    if i and t:q.append((n-20,n-19,n,n-1))
            mesh(p,q if side>0 else [a[::-1] for a in q],slate,True,'Basalt vault')
    for j in range(24):
        x=r.uniform(-10,10)
        y=r.uniform(6,17)
        radius=r.uniform(.4,2.3)
        peak=r.uniform(1,3)
        lathe('Spire',(x,y,-.05),[(radius,0),(.44*radius,.69*peak),(.20*radius,.9*peak),(.12*radius,peak)],far,7,smooth=False)
    for i in range(77):
        a=r.uniform(0,pi)
        rad=r.uniform(1.12,1.9)
        stone=bead((cos(a)*rad,sin(a)*rad,r.uniform(0,.21)),(r.uniform(.091,.4),.32,r.uniform(.13,.47)),slate,n=9)
        stone.rotation_euler=Euler((r.uniform(-.84,.84),r.uniform(-.28,.42),a))
    for i in range(25):
        for side in (-1,1):
            a=V((side*r.uniform(1.04,1.39),r.uniform(.18,1.8),.23))
            b=a+V((side*r.uniform(-.49,.08),.18,r.uniform(.41,1.35)))
            control=a.lerp(b,.45)+V((side*.11,.2,.14))
            tube([a,control,b],[.022,.014,.002],far,6)
            for j in range(11):
                t=(j*.087+.055)
                p=(1-t)**2*a+2*t*(1-t)*control+t*t*b
                for d in (-1,1):
                    w=.134*(1-t)**.65+.009
                    tip=p+V((d*w,.0,.06))
                    mesh([p,p.lerp(tip,.39)+V((0,0,-.033)),tip,p.lerp(tip,.39)+V((0,.05,.03))],[(0,1,2),(0,2,3)],far,False,'Fern blade')


def straw(r,center,mats,w):
    for i in range(166):
        angle=r.random()*tau
        radius=r.uniform(.69,.97)
        height=.02+r.random()**1.8*.27
        arc=r.uniform(.28,.88)
        slope=r.uniform(-.076,.072)
        points=[]
        for j in range(11):
            t=(j-5)/5
            low=angle+t*arc*.56
            rad=radius+r.uniform(-.021,.022)
            pos=V((cos(low)*rad,sin(low)*rad,height+t*slope+r.uniform(-.021,.015)))
            points.append(pos+V(center))
        rad=r.uniform(.01,w)
        twig=tube(points,[rad*(1-.15*abs(j-5)) for j in range(11)],r.choice(mats),7)
        twig.name='Twisted straw'
    for i in range(146):
        a=r.random()*tau
        c=V((r.uniform(.37,.92)*cos(a),r.uniform(.37,.92)*sin(a),r.uniform(.02,.13)))+V(center)
        b=c+V((-sin(a),cos(a),r.uniform(-.51,.66)))*r.uniform(.059,.33)
        s=V((cos(a),sin(a),0))*r.uniform(.009,.024)
        mesh([c-s,c+s,c.lerp(b,.4)+s*1.8+V((0,0,.021)),b,c.lerp(b,.4)-s*1.8+V((0,0,.021))],
             [(0,1,2,4),(4,2,3)],r.choice(mats),False,'Straw husk')


def look_at_ember(h,point,reaction=False):
    # The original round eyes are skinned to the skull. Give each an editable look direction.
    from .shot import vertices
    for ob,location in vertices(h):
        mesh=ob.original.data
        eyes=set()
        for face in mesh.polygons:
            if mesh.materials[face.material_index].name.startswith('gem'):
                eyes.update(face.vertices)
        if not eyes:continue
        rig=h['rig']
        skull=rig.pose.bones['head']
        skin=rig.matrix_world@skull.matrix@skull.bone.matrix_local.inverted()@rig.matrix_world.inverted()@ob.matrix_world
        # Exactly two separate spheres. Split at the gap in their screen coordinates.
        low=min(location[i,0] for i in eyes)
        high=max(location[i,0] for i in eyes)
        source=ob.original
        source.shape_key_add(name='Original')
        gaze=source.shape_key_add(name='Caught the nest')
        for side in (False,True):
            ids=[i for i in eyes if (location[i,0]>(low+high)/2)==side]
            xyz=location[ids]
            center=V((xyz.min(0)+xyz.max(0))*.5)
            if np.ptp(xyz,axis=0).max()>.235:raise ValueError('Inspect the eye mesh before directing the gaze.')
            pole=1 if side else -1
            outward=(skin.to_3x3()@V((.74*pole,-.66,.14))).normalized()
            aim=(point-center).normalized()
            aim=aim.lerp((bpy.context.scene.camera.location-center).normalized(),.47).normalized()
            if reaction:
                to_camera=(bpy.context.scene.camera.location-center).normalized()
                delta=point-center
                glance=(delta-to_camera*to_camera.dot(delta)).normalized()
                aim=(to_camera+glance*(.542 if side else .389)).normalized()
                shift=outward.rotation_difference(aim)
            else:
                shift=Quaternion().slerp(outward.rotation_difference(aim),.70)
            for k in ids:
                pt=V(location[k])
                gaze.data[k].co=mesh.vertices[k].co+skin.to_3x3().inverted()@(shift@(pt-center)-(pt-center))
        gaze.value=1.


def cracked_cap(h):
    # The shell is a cap of cooled lava. A porous inner lip catches the fire below.
    r=Random(719)
    chalk=patina('Freshly fractured shell','#723b24','#f5dd9b',49,.81,.04,(2,3,3),.036)
    for ob in h['body']:
        cap=ob.vertex_groups.get('cap')
        if not cap:continue
        idx=[v.index for v in ob.data.vertices if any(g.group==cap.index and g.weight>.92 for g in v.groups)]
        if not idx:continue
        rock=set(idx)
        normal=ob.matrix_world.to_3x3().inverted()@V((0,-.2,1)).normalized()
        wear=ob.shape_key_add(name='Chipped shell',from_mix=False) if ob.data.shape_keys else None
        ob.data.materials.append(chalk)
        for face in ob.data.polygons:
            if face.vertices[0] in rock and normal.dot(face.normal)<-.49:
                face.material_index=len(ob.data.materials)-1
                if wear:
                    for index in face.vertices:
                        wear.data[index].co=ob.data.vertices[index].co+ob.data.vertices[index].normal*r.uniform(-.007,.007)
        if wear:wear.value=1.
        for m in ob.data.materials:
            if not m or not m.name.startswith('stone'):continue
            nt,N,L=nodes(m)
            p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            pores=N('ShaderNodeTexNoise')
            pores.inputs['Scale'].default_value=62
            pores.inputs['Detail'].default_value=4.2
            L(N('ShaderNodeTexCoord').outputs['Object'],pores.inputs['Vector'])
            dent=N('ShaderNodeBump')
            dent.inputs['Strength'].default_value=.59
            dent.inputs['Distance'].default_value=.023
            L(pores.outputs[0],dent.inputs['Height'])
            L(dent.outputs[0],p.inputs['Normal'])


def check_gaze(h):
    # The cap and eyes have separate editable keys. Stacking the keys must keep each eye round.
    from .shot import vertices
    refresh()
    for shape,pts in vertices(h):
        ids={k for poly in shape.data.polygons if
             shape.data.materials[poly.material_index].name.startswith('gem') for k in poly.vertices}
        if not ids:continue
        eyes=pts[list(ids)]
        for side in [True,False]:
            sphere=eyes[(eyes[:,0]>eyes[:,0].mean())==side]
            span=np.ptp(sphere,axis=0)
            if min(span)<.195 or max(span)>.205:
                raise ValueError('Eye deformed by another shape key')


def curling_fire(at,scale,wind):
    # An orange sheath curls around a pale core. Give the flame the shape of the moving air.
    tangerine=gradient('Sparks of resin','#ff9c00','#ec3102',1.94,(.19,'#ffbd1b'))
    yellow=gradient('Inside the flame','#fff9b4','#ff7e01',4.84,(.33,'#ffd847'))
    light=shine('#fff39a',5.21)
    for j,(xoff,yoff,phase,height,radius,drift,mat) in enumerate((
        (0,0,1.0,.486,.081,.033,tangerine),(.053,-.019,2.4,.324,.063,.089,tangerine),
        (-.046,-.039,-.4,.329,.052,-.049,tangerine),
        (.013,-.075,-.3,.356,.056,-.009,yellow),(-.014,-.089,-.7,.243,.036,-.047,light),
        (.057,-.085,.64,.171,.033,.034,yellow))):
        shape=[]
        widths=[]
        for k in range(22):
            t=k/21
            x=xoff+(.013+.037*t)*(sin(8*t+phase)-sin(phase))*.81+wind*t*t+drift*t
            shape.append(at+scale*V((x,yoff+.03*sin(7*t+phase),t*height)))
            widths.append(scale*(.001+radius*min(1,.041+12*t)*(.34+.68*sin(min(1,.2+1.05*t)*pi))*(1-t)**.77))
        tube(shape,widths,mat,12).visible_shadow=False
    lamp('POINT',at+V((-.01,-.06,.145))*scale,'#ffa307',.082*scale**2,size=.069)


def first_sneeze(i):
    take=i
    if i>=6:i=2
    r=Random(88)
    h,cam,_=first_fire(i)
    side=-1 if i in (1,2) else 1
    turn(h,'head',x=[23,26,23,8,21,17][i],y=side*3,z=side*8)
    turn(h,'cap',y=8*side)
    turn(h,'head',x=3 if i==2 else -4,y=-side*12 if i==2 else -side*7)
    if take>=6:
        turn(h,'fleg.L',x=-12,y=-18,z=13)
        turn(h,'head',x=4,y=2,z=10)
        turn(h,'cap',x=-15,y=5,z=-6)
    turn(h,'tail1',x=17,z=side*12)
    turn(h,'tail2',x=15,z=-side*11)
    turn(h,'wing.L',x=-28,y=4,z=-18)
    turn(h,'wing.R',x=-31,y=-4,z=18)
    floor(h,.009)
    rise,roll,lens=[(8,8,41),(13,-7,41),(10,-7,43),(7,8,47),(4,8,49),(17,7,43)][i]
    cam=frame(h,1.096,1.067,x=-side*.026,y=.125,rise=rise,roll=roll,lens=54)
    ink(h,'#300d25',.87)
    head=joint(h,'head',1)
    face=points(h)
    nose=V(face[(face[:,1]-face[:,0]*side*.41).argmin()])
    focus(cam,head,2.7)
    sc=bpy.context.scene
    sc.view_settings.look='AgX - Very High Contrast'
    sc.view_settings.exposure=-.5
    near=screen(side*.102,-.526,1)
    axis=near-cam.location
    fire=cam.location+axis*((.134-cam.location.z)/axis.z)
    look_at_ember(h,fire+V((0,0,.19)),take>=6)
    if take>=6:
        cracked_cap(h)
        check_gaze(h)
    print('DRAFT',i,'nose',nose,project(nose),'contact',project(fire),flush=True)
    slate=patina('Charcoal walls','#0e132c','#634355',2.13,.74,0,(1,2,3),.081)
    far=patina('Old fern','#0d2c33','#378f66',2,.74)
    floor_mat=patina('Ash bed','#160e26','#804444',6,.98,.04,(1,1,2),.069)
    block((0,1,-.147),(30,40,.277),floor_mat)
    cave(r,slate,far)
    cold=patina('Old straw','#412038','#9b6546',7,.79)
    fresh=patina('Fresh straw','#834527','#de9d29',4,.61)
    burnt=patina('Charred stalks','#141326','#5a2b23',8,.63)
    before_straw=set(bpy.data.objects)
    straw(r,(0,.063,.01),[cold,fresh,burnt,cold,cold],.029)
    cradle=set(bpy.data.objects)-before_straw
    stone=patina('Egg outside','#201528','#533953',8,.6)
    shell_inside=solid('#ffdaaf')
    gold=solid('#ff9e14',.32,.1,glow='#da4320',power=.49)
    shell((.61*side,-.192,.231),.377,(16,-29*side,-6),shell_inside,stone,gold)
    shell((-.419*side,-.58,.195),.31,(28,37*side,70),shell_inside,stone,gold)
    light=shine('#ffcf52',2.84)
    for n in range(34):
        z=r.uniform(.13,2)
        a=r.uniform(.8,2.1)
        q=bead((r.uniform(-1.2,1.16),r.uniform(.2,1.44),z),r.uniform(.002,.011),light,n=8)
        q.visible_shadow=False
    actors=set(bpy.data.objects)
    # One tiny flame, close enough for the dragon to feel the heat on its toes.
    for i in range(6):
        a=i*tau/6
        loc=fire+V((cos(a)*.129,sin(a)*.134,.037))
        stick=tube([loc+V((-.32*side,-.04,-.02)),loc,loc+V((.099*side,.04,.054))],[.004,.024,.01],burnt)
        tube([loc,loc+V((.08*side,.022,.051))],[.011,.003],light)
    if take>=6:
        # The twig curls up at the end. A small flame burns along the fibre.
        wick=fire+V((.058,-.024,.177))
        bend=wick+V((.134,.009,.054))
        tip=bend+V((.137,-.024,.014))
        start=fire+V((-.29,-.162,-.02))
        tube([start,start.lerp(wick,.51)+V((.029,.009,.03)),wick,bend,tip],[.028,.025,.021,.017,.007],burnt)
        tube([wick,bend,bend+V((.087,-.014,0))],[.023,.019,.012],shine('#ff4209',3.16))
        tube([bend,bend+V((.074,.056,.071))],[.014,.005],burnt)
        if take>=7:
            curling_fire(fire+V((.053,-.117,.085)),.902 if take==7 else .99,-.028)
            curling_fire(bend+V((0,-.035,.036)),.31,.074)
        else:
            flame(bend+V((-.05,0,0)),.194,.046,'#ff6d02','#ffd41f',power=2.75,tongues=6,seed=113)
            flame(fire+V((0,0,.064)),.297,.105,'#ff5700','#ff9600',power=2.9,tongues=9,seed=21)
            flame(fire+V((0,0,.052)),.157,.068,'#ffbc2b','#ffda41',power=6,tongues=6,seed=5)
    else:
        flame(fire+V((0,0,.052)),.464,.136,'#ff6611','#ffd328',power=4.2,tongues=11,seed=109)
        flame(fire+V((0,0,.053)),.244,.085,'#fff338','#fff9c8',power=11,tongues=7,seed=5)
    yellow=shine('#ffb629',6)
    ember=shine('#ff5306',3.6)
    for j in range(18 if take>=7 else 34):
        dist=r.random()*.68
        u=r.uniform(-.17,.17)
        a=fire+V((u+side*dist*dist*.35,r.uniform(-.14,-.01),.12+dist))
        tube([a,a+V((side*.015,0,.036))*r.uniform(.3,1.1)],[r.uniform(.001,.01),.0005],r.choice((yellow,ember,ember)),5)
    # Smoke comes from the nostril, crossing the light before it disperses.
    white=shine('#fae8df',1.15,.105)
    for j in range(3):
        trail=[]
        for k in range(36):
            t=k/35
            trail.append(nose+V((side*(.021+.049*t+.024*sin(15*t+j*.94)*t),-.024-.026*cos(14*t),.028+.298*t)))
        tube(trail,[.001+.007*sin(pi*j/35)**2 for j in range(36)],white,8).visible_shadow=False
    # A last cinder leaves the snout. The end of the nearest twig has just caught.
    source=nose+V((0,-.024,-.097))
    if take>=6:
        source+=V((.083,-.048,-.013))
        drop=source.lerp(fire+V((.042,-.083,.116)),.46)
        bead(drop,(.023,.024,.032),ember,n=11)
        if take>=7:curling_fire(drop,.274,-.068)
        else:flame(drop,.115,.028,'#ff6904','#ff9d00',power=3.3,tongues=5,seed=6)
        lamp('POINT',drop,'#ff6e20',.02,size=.07)
    for i in range(4):
        at=source.lerp(fire+V((0,-.05,.191)),.03+.145*i)
        at.x-=.018*cos(i*2.4)
        bead(at,(.009,.009,.024),yellow,n=9)
        if i==1:glint(at,.043,yellow,angle=9)
    wick=fire+V((.178*side,-.087,.14))
    tube([fire+V((-.17*side,-.04,-.06)),wick],[.025,.017],burnt)
    tube([wick,wick+V((side*.075,0,.013))],[.019,.016],ember)
    if take>=7:curling_fire(wick,.247,-.15)
    else:flame(wick,.111,.035,'#ff6e17','#ffd328',power=4,tongues=5,seed=183)
    lamp('POINT',fire+V((0,-.079,.195)),'#ff6004',.315,size=.121)
    lamp('SPOT',fire+V((0,-.27,.179)),'#ff7821',.32,to=nose,size=.19,angle=91,blend=.73)
    if take>=6:
        lamp('SPOT',(.96,-1.71,.94),'#ff9f37',.59,to=joint(h,'fleg.L',1),size=.145,angle=19,blend=.8)['spot colour']=True
    lamp('AREA',(-side*2.1,-1.36,1.68),'#77d4ff',.65,to=(0,0,.82),size=1.61)
    lamp('AREA',(1.2*side,1.66,3.05),'#fff1b5',5.88,to=(0,0,.5),size=1.09)
    lamp('AREA',(2*side,-2.07,1.92),'#ffc975',.87,to=(0,0,1),size=.82)
    lamp('SUN',(-1.7,6.7,4.44),'#ffce94',2.7,to=(0,0,0),size=.37)
    return h['body']+list(cradle)+[o for o in set(bpy.data.objects)-actors if o.type!='LIGHT' or o.data.type in ('POINT','SPOT')]
