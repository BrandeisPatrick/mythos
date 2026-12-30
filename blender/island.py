"""The Last Shore. Run from the repo with blender -b -t 2 -P blender/island.py.
The editable scene is written to build/LastShore.blend. Unity reads the same triangles,
the walkable surface and the seven landmark positions from a small compressed resource.
"""
import bpy
import gzip
import math
import random
import struct
from math import sin, cos, pi, hypot, atan2, sqrt
from pathlib import Path
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
import numpy as np
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "unity/Mythos/Assets/Mythos/Resources/LastShore.bytes"
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(5621)
roll, pick = rng.uniform, rng.choice
P = Vector
X, Y, Z = P((1,0,0)), P((0,1,0)), P((0,0,1))
TAU = 2*pi
names = ['Ember Peak','Wild Grove','Sun Ruins','Night Hollow','Fairground','Neon City','Galehorn']
centers = [(1,-16),(17.82,-11.2),(17,5),(6,16),(-9,15),(-17,4),(-14,-10)]
outposts = [(7,-33),(27,-17),(30,15),(10,32),(-19,28),(-28,16),(-25,-25)]
crossings = (-27,-19,-12,-4,5,13,21,27)
half_grid = 208
spindles=[]
palette = ['805d46','577140','ae925a','455c52','688353','57745d','7b894d']
groups = {}
obstacles = []
group = 'Shore'
STREET=P((-16.25,-.75,.74))

def on_street(x,y,margin=0):
    return abs(x-STREET.x)<=2.973+margin and abs(y-STREET.y)<=2.175+margin

def quay_paving(x,y,edge=0):
    return (-21.31-edge<x<-12.06+edge and -3.322-edge<y<1.882+edge
            or -12.48-edge<x<-8.817+edge and -3.917-edge<y<3.379+edge)

def market_path(y):
    # The curve meets the island's outer footpath near the bridge and the north gate.
    return -10.55-.396*y+(.113 if y>0 else -.008)*y*y

def paving_weight(x,y):
    # The broad apron becomes two narrow paths, with sand showing through at the edges.
    t=max(0,1-abs(y+.46)/4.05)
    path=(.34+t*.92-abs(x-market_path(y)))*2.41*t
    link=min(2.15-abs(y+.75),-10.08-x,x+13.53)*1.28
    quay=min(2.57-abs(y+.75),-12.42-x,x+21.36)*2.44
    return min(1,max(0,quay,path,link))

def street_grade(x,y,h):
    if not (-21<x<-11 and -4.7<y<3.2): return h
    t=max((abs(x-STREET.x)-3.355)/1.348,(abs(y-STREET.y)-2.565)/1.258,1-bank(x,y)*3.38)
    if t>=1: return h
    t=max(0,t)
    return STREET.z+(h-STREET.z)*t*t*(3-2*t)

def rgb(hexcode):
    return tuple(int(hexcode[i:i+2],16) for i in (0,2,4))

def tint(c,k):
    return ''.join(f'{min(255,max(0,int(v*k))):02x}' for v in rgb(c))

def mix(a,b,t):
    t=max(0,min(1,t))
    return ''.join(f'{round(x*(1-t)+y*t):02x}' for x,y in zip(rgb(a),rgb(b)))

def face(a,b,c,color):
    groups.setdefault(group,[]).append((P(a),P(b),P(c),color))

def quad(a,b,c,d,col):
    face(a,b,c,col)
    face(a,c,d,col)

def direction(a):
    return P((cos(a),sin(a),0))

def ring(p,r,n,angle=0):
    return [p+direction(angle+TAU*i/n)*r for i in range(n)]

def spire(p,r,s,h,col,n=8,turn=0,lean=None):
    q=p+Z*h+(lean or P((0,0,0)))
    a,b=ring(p,r,n,turn),ring(q,s,n,turn)
    for i in range(n):
        j=(i+1)%n
        face(a[i],a[j],b[i],col)
        if s>0:
            face(a[j],b[j],b[i],col)
            face(q,b[i],b[j],col)

def box(p,w,d,h,col,angle=0):
    a=direction(angle)*(w/2); b=direction(angle+pi/2)*(d/2)
    low=[p-a-b,p+a-b,p+a+b,p-a+b]
    top=[v+Z*h for v in low]
    quad(*top,col)
    for i in range(4):
        quad(low[i-1],low[i],top[i],top[i-1],col)

def boulder(p,r,col,elong=1,n=6):
    # Broken strata, with a different long axis for each outcrop.
    a=roll(0,pi)
    stretch=roll(.55,1.03)
    tilt=direction(a)*roll(-.22,.22)
    layer=[]
    for i in range(n):
        b=TAU*i/n
        d=(direction(a)*cos(b)+direction(a+pi/2)*sin(b)*stretch)*roll(.82,1.17)
        layer.append([p+r*(d*.79-Z*.35),
                      p+r*(d+Z*roll(.04,.31)*elong),
                      p+r*(d*roll(.51,.86)+tilt+Z*roll(.53,.88)*elong)])
    for i in range(n):
        l,m=layer[i-1],layer[i]
        quad(l[0],m[0],m[1],l[1],tint(col,.78))
        quad(l[1],m[1],m[2],l[2],col)
        face(l[2],m[2],p+(tilt+Z*.82*elong)*r,tint(col,1.11))

def slope(x,y):
    a=atan2(y,x)
    def inlet(t,w):
        return math.exp((cos(a-t)-1)*2/(w*w))
    edge=(41.2+2.74*sin(3*a+1.6)+1.67*cos(5*a+.8)+1.53*sin(11*a)+.86*sin(17*a)
          +.66*cos(26*a+.7)+.29*sin(39*a)+.22*cos(61*a)+.17*sin(109*a))
    # Three long drowned valleys keep the harbour, lighthouse and eastern arch on the coast.
    return max(19.8,min(48.45,edge-23.8*inlet(2.987,.232)-20.6*inlet(-2.63,.153)
                        -22.8*inlet(.19,.121)-6.7*inlet(-.81,.097)-6.4*inlet(2.04,.117)))

def river(y):
    return -4.75+1.7*sin(y*.33)+.57*cos(y*.54)

def crossing(y):
    return min(abs(y-q) for q in crossings)<.87

def marsh(x,y):
    if y>=-15.3 or y< -25.6: return 10
    t=-15.3-y
    return min(abs(x+4.86+t*.64+.43*sin(t*1.46)),abs(x+4.86-t*.31+.26*sin(t)))

def lagoon(x,y):
    return hypot((x-13.04)/3.12,(y+3.86)/2.19)+.045*sin(2*x-y)+.034*cos(y*3)

def lake(x,y):
    return hypot((x+6.25)/4.96,(y-32.47)/3.19)+.056*sin(.81*x-y)+.039*cos(2*y+x)

def water(x,y):
    return (abs(x-river(y)) < .93 and not crossing(y)) or marsh(x,y)<.51 or lagoon(x,y)<1.04 or lake(x,y)<1.08

def region(x,y):
    return min(range(7),key=lambda n:(x-centers[n][0])**2+(y-centers[n][1])**2)

def road(x,y):
    radius=hypot(x,y)
    d=abs(radius-10.4-.76*sin(3*atan2(y,x))+.25*sin(.83*x+.61*y))
    if radius>18:
        coast=bank(x,y)
        d=min(d,abs(coast-3.23-.39*sin(2.3*x+.27*y))*.84)
        d=min(d,abs(radius-29.66-1.87*sin(4*atan2(y,x))-.49*sin(x*.41+y*.53)))
    for a,b in (centers if radius<=18 else outposts):
        t=max(0,min(1,(x*a+y*b)/(a*a+b*b)))
        bend=.75*sin(t*pi*2.0)*sin(t*pi)*cos(.16*a+.37*b)
        d=min(d,hypot(x-t*a-bend,y-t*b+.8*bend))
    if 13<radius<=23:
        for (a,b),(c,e) in zip(centers,outposts):
            t=max(0,min(1,((x-a)*(c-a)+(y-b)*(e-b))/((c-a)**2+(e-b)**2)))
            d=min(d,hypot(x-a-t*(c-a),y-b-t*(e-b)))
    return d

def noise_at(x,y,scale):
    return noise.noise((x*scale,y*scale,.734),noise_basis='PERLIN_ORIGINAL')

def natural_height(x,y):
    r=hypot(x,y)
    edge=slope(x,y)-r
    h=.56+.46*noise_at(x,y,.23)+.18*noise_at(x,y,.58)+.068*noise_at(x,y,1.43)
    h+=.20*sin(x*.6+y*.21)+.15*cos(y*.73)
    # The high northern divide breaks up into spurs above the sheltered valleys.
    ridge=1-abs(noise_at(x,y,.38))
    h+=math.exp(-((y-16+.8*cos(x*.87))**2)/15)*(.63+1.84*ridge)*math.exp(-((x-4)**2)/123)
    h+=1.65*math.exp(-((x+13)**2+(y+11)**2)/24)
    h+=1.66*math.exp(-((x-1)**2+(y+16)**2)/19)+.95*math.exp(-((x-14)**2+(y+9)**2)/28)
    h+=.38*math.exp(-((x-17)**2+(y-5)**2)/10)
    if r>18:
        # High country to the north, broken sandstone shelves in the east, rolling western downs.
        outer=min(1,(r-18)/5.)
        h+=outer*(.29+.38*noise_at(x,y,.149)+.164*noise_at(x,y,.82))
        snowline=math.exp(-((y-31.5+2.3*cos(x*.46))**2)/50.-((x-8)**2)/298.)
        h+=outer*snowline*(1.38+2.94*ridge)
        h+=outer*1.69*math.exp(-((x+23)**2+(y-24)**2)/91)
        h+=outer*1.33*math.exp(-((x+23)**2+(y+25)**2)/74)
        h+=outer*1.77*math.exp(-((x-9)**2+(y+30)**2)/56)
        if x>18:
            mesa=math.exp(-((x-29)**2+(y-13)**2)/134)
            steps=max(0,4.4*mesa+.33*sin(.66*x-.21*y))
            h+=.51*(int(steps)+min(1,3.4*(steps%1)))
            cut=abs(y-11.2-2.77*sin(x*.523))
            h-=min(.932*h,1.87*mesa*max(0,1.24-.51*cut))
        if lake(x,y)<1.47:
            h=.673+max(0,lake(x,y)-1)*2.11*(h-.673)
    # Dry mesas, a stepped valley in the wet west and the high shores of the tarn.
    if y>10.5 and x<-6.5:
        hill=math.exp(-((x+13.2)**2+(y-15.9)**2)/39)
        steps=max(0,3.6*hill+.22*sin(.6*y+.3*x))
        h+=.42*(int(steps)+min(1,4*(steps%1)))
    if x>11 and y>0:
        step=math.exp(-((x-17)**2+(y-5)**2)/27)
        h+=min(1.14,max(0,4.3*step-.89))
    shore=lagoon(x,y)
    if shore<1.41:
        h=.448+(max(0,shore-.97)*2.28)*(h-.448)
    h=.45+(h-.45)*min(1,max(0,(r-2.6)/1.8))
    valley=abs(x-river(y))
    if valley<2.7 and lake(x,y)>1.07: h=.34+(h-.34)*max(0,(valley-1.16)/1.54)
    if edge<1.8:
        h=min(h,.045+max(0,edge)**1.5*.37)
    return max(.012,h)

def height(x,y):
    return street_grade(x,y,natural_height(x,y))

def point(x,y):
    return P((x,y,height(x,y)))

def floorpoint(x,y):
    h=natural_height(x,y)
    if abs(x-river(y))<.79 or marsh(x,y)<.43: h=-.70
    if lagoon(x,y)<.97: h=-.085
    if lake(x,y)<.999: h=.09
    if hypot(x,y)>slope(x,y): h=max(-1.07,bank(x,y)*1.48)
    return P((x,y,h))

def block(p,r):
    obstacles.append((p.x,p.y,r))

def bank(x,y):
    return slope(x,y)-hypot(x,y)

def ground_colour(x,y,k,col):
    # Broad changes in soil follow the valley, the dune fields and the line of frost.
    wave=sin(.77*x+.37*y+sin(.81*y))+cos(.97*y-.23*x)
    if k==0:
        heat=min(hypot(x-1,y+16),hypot(x-7,y+33))
        return mix(col,'513c3b' if wave<.2 else '945336',.56-.055*(heat-4))
    if k==1:
        return mix(col,'27705c',.24+.13*wave)
    if k==2:
        seam=cos(2.6*y-.86*x+1.61*sin(x*.74))
        return mix(col,'aa603c' if seam<0 else 'ffe1a5',.22*abs(seam)+.08)
    if k==3:
        snow=max(0,min(1,(y-10+.7*wave)/7))
        return mix(col,mix('485769','d2e7ef',snow),.39+.12*wave)
    if k==4:
        return mix(col,'d8a33c',.22+.13*wave+.1*cos(4*y+.63*x))
    if k==5:
        distance=min(hypot(x+17,y-4),hypot(x+28,y-16))
        return mix(col,'556f7a',.89-.09*distance+.075*wave)
    return mix(col,'8b6081',.10+.18*wave)

def terrain():
    global group,original_quay
    group='01 | Terraces'
    grid={}
    verge=[]
    def axis(i):
        return i*.36+math.copysign(max(0,abs(i)-64)*.088,i)+roll(-.064,.064)
    for i in range(-128,129):
        for j in range(-128,129):
            x=axis(i);y=axis(j)
            grid[i,j]=floorpoint(x,y)
    for i in range(-128,128):
        for j in range(-128,128):
            a,b,c,d=[grid[q] for q in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            for tri in ((a,b,c),(a,c,d)):
                mid=sum(tri,P((0,0,0)))/3
                x,y=mid.x,mid.y
                if mid.z<-.94: continue
                margin=bank(x,y)
                k=region(x,y)
                colour=mix(palette[k],'7c9253',.41+.19*sin(x*.54)*cos(y*.51))
                colour=mix(colour,'c6ad6c',.12+.13*cos(y*.6+x*.54))
                if mid.z>1.55: colour=mix(colour,'776b56',min(.76,(mid.z-1.55)*.55))
                if margin<1.55: colour=mix(colour,'dbc593',(1.55-margin)*.94)
                if abs(x-river(y))<1.23: colour=mix(colour,'967f5c',.7)
                if y<-15 and x<0: colour=mix(colour,'615743',max(0,.86-.35*marsh(x,y)))
                if k==0 and y<-16: colour=mix(colour,'4c3e39',.59)
                if k==2: colour=mix(colour,'c09a67',.66)
                if k==3 and y>15: colour=mix(colour,'b9d1dc',min(.91,(y-15)/9))
                if k==4 and y>19: colour=mix(colour,'b4a23f',.28+.18*sin(.83*y))
                if k==1 and x>20: colour=mix(colour,'38784f',.41)
                if k==6 and y<-21: colour=mix(colour,'8c8c5b',.47)
                if margin>1.35 and abs(x-river(y))>1.22 and hypot(x,y)>3.8:
                    colour=ground_colour(x,y,k,colour)
                if lake(x,y)<1.27: colour=mix(colour,'93aea4',.96)
                if k==1: colour=mix(colour,'3c6a40',.32)
                if k==6 and margin<1.85: colour=mix(colour,'818a87',.6)
                if lagoon(x,y)<1.17: colour='908162'
                if max(v.z for v in tri)-min(v.z for v in tri)>.36:
                    rock=pick(['62574d','796859','766e63','95826c'])
                    layer=['49393a','696640','bc7547','6b819e','a87e48','515c6a','667672'][k]
                    colour=mix(rock,layer,.47+.22*sin(mid.z*8+.5*x+.25*y))
                # Choose the original cliff colour before levelling the quay so the
                # random sequence for the rest of the island stays unchanged.
                if -22.5<x<-9.5 and -6.25<y<4.75:
                    verge.append((*tri,colour))
                    tri=[P((v.x,v.y,street_grade(v.x,v.y,v.z))) for v in tri]
                    if on_street(x,y,.065): colour='485565'
                    elif on_street(x,y,.336): colour=mix(colour,'757675',.69)
                if quay_paving(x,y) and margin>.45 and not on_street(x,y):
                    colour=mix(colour,'4c5460',paving_weight(x,y))
                face(*tri,colour)

    original_quay=surface([verge])
    group='02 | Bridges and roads'
    for j in crossings:
        x=river(j)
        previous={}
        for i in range(-8,9):
            x1=x+i*.245
            y1=.51+.26*cos(i*pi/16)
            box(P((x1,j,y1)),.234,2,.14,pick(['916643','ad8058','755139']))
            if i%4==0:
                for side in [-1,1]:
                    p=P((x1,j+side*.956,y1-.37))
                    spire(p,.115,.09,1.04,'553b32',6)
                    spire(p+Z,.14,.13,.12,'e2ac52',6)
                    if side in previous:
                        for h in (.721,.927):
                            branch(previous[side]+Z*h,p+Z*h,.038,.038,'8b502e',4)
                    previous[side]=p
    for i in range(8500):
        x,y=roll(-42,42),roll(-42,42)
        if not water(x,y) and bank(x,y)>1 and road(x,y)<.69 and abs(x-river(y))>1.6:
            boulder(point(x,y)-Z*.025,roll(.035,.125),pick(['957d62','b6a587','b5a580']),.38,4)
    group='03 | Breakwaters'
    for i in range(61):
        a=roll(0,TAU)
        p=direction(a)*(slope(cos(a),sin(a))+roll(.22,3.9))
        r=roll(.37,1.42)
        for j in range(7):
            q=p+direction(roll(0,TAU))*r*roll(0,1.48)
            boulder(q-Z*.56,r*roll(.24,1),pick(['746e60','70665a','8e8269','796f60']),roll(.75,2.1),7)
    for j in range(5):
        a=(.19,1.43,2.57,3.96,5.72)[j]
        p=direction(a)*(slope(cos(a),sin(a))+4.6)
        for i in range(8):
            q=p+direction(roll(0,TAU))*roll(0,1.52)
            boulder(q-Z*.59,roll(.39,1.67),pick(['787366','827769','64594c']),roll(.84,2.5),7)

def pine(p,s,hue):
    spire(p-Z*.22,s*.115,s*.025,s*2.34,'4e392a',5)
    skew=direction(roll(0,TAU))*roll(.01,.22)*s
    for i in range(5):
        center=p+Z*(.47+i*.41)*s+skew*i/5
        top=center+Z*s*(1.17-i*.037)+skew*.24
        tips=[]
        for j in range(12):
            a=j*pi/6+i*1.23
            length=(.82 if j%2 else .47)*s*(1-i*.135)*roll(.8,1.26)
            tips.append(center+direction(a)*length+Z*s*roll(-.19,.20))
        for j in range(12):
            color=tint(hue,(.71+i*.118)*roll(.87,1.07))
            snow=p.y>13 and p.x>-5 and p.x<12 and i>1
            if snow: color=mix(color,'d9e8ed',.44+.11*i)
            face(tips[j-1],tips[j],top,color)
            if j%2==0 or s<.655: continue
            axis=(tips[j]-center).normalized()
            side=axis.cross(Z)
            root=tips[j].lerp(top,.49)
            end=tips[j]+axis*s*.104-Z*s*.076
            crest=root.lerp(end,.41)+Z*s*.142
            for u in (-1,1):
                v=root+side*s*.21*u
                face(v,end,crest,tint(color,1.18))
                face(v,crest,root,color)
                base=v.lerp(end,.43)
                face(base,crest,base+axis*.196*s+side*u*.091*s,mix(color,'a0ae64',.18))
    if s>.81:block(p,.34)

def tree(p,s,hue):
    spire(p-Z*.19,s*.18,s*.095,1.59*s,'5a422f',7)
    for i in range(6):
        az=i*2.4
        lean=direction(az)*s*roll(.44,.79)
        if i==5: lean*=.17
        q=p+lean+Z*s*(1.36+.154*i)
        spire(p+Z*.66*s,.09*s,.035*s,q.z-p.z-.66*s,'60412d',5,az,lean)
        boulder(q,s*roll(.63,.96),tint(hue,.81+.061*i),roll(.79,1.31),7)
        if i>1 and s>.55: orchard(q,s,hue)
    if s>.71:block(p,.39)

def grove():
    global group
    group='04 | Woodland'
    occupied=[]
    for _ in range(3360):
        x=roll(-43,43);y=roll(-43,43)
        if water(x,y) or bank(x,y)<1.22 or road(x,y)<.93 or abs(x-river(y))<1.62 or hypot(x,y)<4.2:continue
        if min(hypot(x-a,y-b) for a,b in centers+outposts)<3.23: continue
        if hypot(x-3.75,y+7.25)<1.31: continue
        if any(hypot(x-a,y-b)<.83 for a,b in occupied):continue
        p=point(x,y)
        k=region(x,y)
        first=len(groups.get(group,()))
        old_blocks=len(obstacles)
        if k in [0,2,5] and roll(0,1)<.64 or roll(0,1)<.19:
            boulder(p,roll(.12,.76),pick(['736858','9c9a81','776751','a79674']),roll(.55,1.5))
        else:
            if noise_at(x,y,.21)<-.29: continue
            occupied.append((x,y))
            if k in [1,4,2] and roll(0,1)<.8:
                tree(p,roll(.33,.94),pick(['697a31','416634','305733','6d853f'] if k!=4 else ['886f34','6a763b','aa6952','824a36']))
            else:
                pine(p,roll(.4,1.16),pick(['244f3b','315239','374a31','42664a','53643f']))
        below_platform=-15<x<-10.15 and 1.72<y<2.98
        lamp_site=-10.18<x<-9.55 and -5.149<y<-4.59
        if lamp_site or on_street(x,y,.533) or ((quay_paving(x,y,.267) or below_platform) and len(obstacles)==old_blocks):
            del groups[group][first:]
    group='04b | Reeds and scrub'
    for _ in range(6900):
        x,y=roll(-44,44),roll(-44,44)
        if water(x,y) or bank(x,y)<.51 or road(x,y)<.54 or abs(x-river(y))<.95 or hypot(x,y)<2.62: continue
        p=point(x,y)
        reed=abs(x-river(y))<1.58
        col=pick(['b6a86a','867e3b','899548','547033','576633'])
        for i in range(5):
            a=roll(0,TAU)
            base=p+direction(a)*roll(.01,.14)-Z*.085
            w=direction(a+pi/2)*.045
            h=roll(.23,.54) if reed else roll(.12,.28)
            face(base-w,base+w,base+Z*h+direction(a)*h*.6,col)

def tower(p,s,wall='ede3c3',roof='356591'):
    # The little turrets have a second watch room visible above the curtain wall.
    storey=1.361
    floors=2 if s<1 else 3
    eaves=p+Z*storey*floors
    spire(p-Z*.432,s*.829,s*.677,storey*floors+.432,wall,9)
    for floor in range(floors):
        q=p+Z*storey*floor
        radius=s*(.816-.139*floor/floors)
        spire(q,radius+.043,radius+.037,.075,tint(wall,.72),9)
        for i in range(9):
            a=(i+.5)*TAU/9
            out=direction(a)
            if (i+floor)%3==1: continue
            t=q+Z*.428+out*(radius-s*.058)
            w=min(.296,s*.298)
            glass='ffe09b' if (i*3+floor)%4==0 else '455269'
            casement(t,out,w,.631,glass,'403b48')
            u=Z.cross(out)
            face(t+out*.041-u*w*.5+Z*.63,t+out*.041+u*w*.5+Z*.63,
                 t+out*.041+Z*.786,'51485a')
    spire(eaves,s*.743,s*.814,.157,'c6a672',9)
    spire(eaves+Z*.157,s*.814,s*.814,.089,'695243',9)
    base=eaves+Z*.246
    tip=base+Z*s*1.61
    spire(base,s*.98,0,s*1.61,roof,9)
    for i in range(9):
        v=direction(TAU*i/9)
        branch(base+v*s*.979,tip+v*s*.018,.023,.012,'c8a05f',4)
        q=p+v*.772*s-Z*.193
        spire(q,.098*s,.063*s,1.477,tint(wall,.84),5)
        bracket=eaves+v*.717*s
        branch(bracket-Z*.24,bracket+Z*.124+v*s*.078,.042,.075,tint(wall,.67),4)
    spire(tip-Z*.059,.048,.041,.625,'faf1cc',5)
    q=tip+Z*.541
    face(q,q-Z*.361,q+P((.765,0,-.19)),'de424c')

def railing(p,out,w,metal):
    u=Z.cross(out)
    for i in range(7):
        q=p+u*w*(i/6-.5)
        branch(q,q+Z*.431,.014,.012,metal,4)
    for z in (.128,.431):
        q=p+Z*z
        branch(q-u*w*.5,q+u*w*.5,.017,.017,metal,4)

def banner(p,out,w,h,cloth,edge='f4bc60'):
    u=Z.cross(out)
    branch(p-u*w*.641,p+u*w*.641,.026,.026,'835032',5)
    def fold(t,k):
        billow=h*(.083*sin(t*pi)+.061*t*cos(2.73*k+t*3))
        return p+out*billow+u*w*(k-.5+.091*sin(pi*t))+Z*h*(-t+.164*k*t**4)
    for i in range(5):
        a,b=i/5,(i+1)/5
        for j in range(8):
            t,r=j/8,(j+1)/8
            col=edge if j in (1,6) else tint(cloth,.93+.085*cos(i*1.49))
            quad(fold(t,a),fold(r,a),fold(r,b),fold(t,b),col)
    for j in range(2):
        t=.427+j*.086
        for i in range(3):
            a,b=(i+1)*.2,(i+2)*.2
            c=out*.013
            quad(fold(t,a)+c,fold(t+.045,a)+c,fold(t+.045,b)+c,fold(t,b)+c,'ffefc3')

def trade_sign(p,out,trade):
    # Chamfered enamel plaques, each with a picture cut into the face.
    u=Z.cross(out)
    ink='1c2840'
    ivory='ffdf9f'
    enamel=['773448','b24029','166872','2f4a7d'][trade]
    points=[(-.451,-.081),(-.37,-.176),(.371,-.176),(.451,-.083),
            (.451,.108),(.388,.178),(-.393,.178),(-.451,.107)]
    for offset,s,col in ((0,1,ink),(.01,.924,ivory),(.019,.85,enamel)):
        q=p+out*offset
        rim=[q+s*(u*x+Z*y) for x,y in points]
        for i,b in enumerate(rim):
            face(q,rim[i-1],b,col)
            if not offset: quad(b,rim[i-1],rim[i-1]-out*.061,b-out*.061,ink)
    def plate(shape,col,z=.028):
        corners=[p+u*x+Z*h+out*z for x,h in shape]
        for i in range(2,len(shape)): face(corners[0],corners[i-1],corners[i],col)
    if trade==0:
        plate([(-.156,.054),(-.105,-.071),(.041,-.071),(.091,.054)],ivory)
        plate([(-.09,-.104),(.067,-.104),(.135,-.083),(-.167,-.083)],'fff2d2')
        plate([(.072,.04),(.155,.032),(.13,-.023),(.024,-.06)],ivory)
        plate([(.075,.02),(.127,.018),(.105,-.007),(.057,-.033)],enamel,.036)
        for t in (-.063,.005):
            plate([(t,.072),(t+.056,.121),(t+.021,.123),(t-.022,.078)],'fbba71')
    elif trade==1:
        plate([(-.211,-.05),(-.178,-.091),(.136,-.091),(.221,-.035),(.161,.057),
               (.068,.093),(-.065,.087),(-.155,.047)],ivory)
        for x in (-.104,-.009,.086):
            plate([(x-.02,.104),(x+.012,.02),(x+.053,.005),(x+.009,.092)],enamel,.036)
    elif trade==2:
        for s in (-1,1):
            plate([(0,-.112),(.175*s,-.04),(.175*s,.105),(.015*s,.054)],'fff1cb')
            plate([(.026*s,-.095),(.214*s,-.043),(.214*s,.071),(.189*s,-.024)],'efa350')
    else:
        plate([(-.217,-.065),(.211,-.065),(.179,.069),(-.172,.069)],ivory)
        for i in (-1,0,1):
            x=i*.102
            plate([(x-.04,-.013),(x+.036,-.013),(x+.036,.036),(x-.04,.036)],enamel,.036)
        plate([(-.232,.093),(.243,.093),(.208,.111),(-.21,.111)],'7aceda')
    for side in (-1,1):
        branch(p+u*side*.297-out*.267,p+u*side*.297,.04,.032,ink,4)

def bookseller(p,out):
    # A masked reader leans over an open folio in the gap between the shelves.
    u=Z.cross(out)
    ink='282337'
    origin=p+out*.112
    def profile(q,levels,n=9):
        last=None
        for z,w,d,col in levels:
            rim=[q+u*w*cos(j*TAU/n)+out*d*sin(j*TAU/n)+Z*z for j in range(n)]
            if last:
                for j,b in enumerate(rim): quad(last[j],last[j-1],rim[j-1],b,col)
            last=rim
        for j,b in enumerate(rim): face(q+Z*z,b,rim[j-1],col)
    profile(origin,[(.398,.078,.056,ink),(.525,.092,.048,'315976'),
                    (.616,.109,.049,'456c85'),(.652,.041,.038,'e1a45c')])
    head=origin+out*.021+u*.014
    profile(head,[(.628,.026,.029,ink),(.688,.051,.049,'395064'),
                  (.717,.058,.057,'43617b'),(.774,.062,.061,'ffc28b'),
                  (.801,.077,.078,'764439'),(.832,.067,.06,ink),(.849,.032,.037,'9e6442')],11)
    profile(head-u*.061-out*.031,[(.778,.027,.026,ink),(.831,.058,.05,'35273b'),
                                  (.862,.041,.037,'704751'),(.879,.011,.019,'b36d54')])
    for s in (-1,1):
        hair=head+u*.062*s+out*.049+Z*.783
        face(hair-u*s*.091+Z*.018,hair+u*s*.016,hair+u*s*.007-Z*(.131 if s>0 else .083),ink)
        eye=head+out*.059+Z*.733+u*s*.024
        panel(eye,out,.029,.009,ink)
        panel(eye+out*.004+Z*.001,out,.013,.006,'fed392')
        shoulder=origin+u*s*.085+Z*.59
        elbow=origin+u*s*.146+out*.045+Z*.474
        hand=origin+u*s*.091+out*.113+Z*(.513+.025*s)
        branch(shoulder,elbow,.048,.035,'e2b473',7)
        branch(elbow,hand,.036,.026,'f6dfaa',6)
        spire(hand-Z*.015,.028,.022,.04,'614347',6)
        fold=origin+out*.151+Z*.454
        corner=fold+u*s*.117+Z*(.042+s*.012)-out*.021
        page=Z*.113-out*.06
        quad(fold,corner,corner+page,fold+page,'932f34')
        white=out*.006+Z*.011
        quad(fold+white,corner+white,corner+page+white,fold+page+white,'ffe8aa')

def storefront(p,out,i):
    u=Z.cross(out)
    a=atan2(u.y,u.x)
    front=tint(['824c35','b47143','306365','3f547b'][i-9],.98)
    cloth=['904f3d','d35236','248581','355573'][i-9]
    panel(p+out*.011,out,.993,1.232,front)
    for side in (-1,1):
        post=p+u*.448*side+out*.053
        box(post,.078,.102,1.259,'d9ae75',a)
        box(post,.114,.145,.217,'70675e',a)
    box(p+out*.05+Z*1.151,.956,.093,.097,'eac590',a)
    if i in (9,12):
        doorway(p+out*.027,out,'416477' if i==12 else '843f26','302f3a',.513,.991,True)
        for side in (-1,1):
            q=p+u*side*.349+out*.034
            panel(q+Z*.099,out,.083,.926,'eeb374')
            for j in range(5):
                panel(q+Z*(.204+.171*j)+out*.009,out,.086,.024,front)
    else:
        # The shelves are recessed behind the stone sill.
        panel(p+out*.025+Z*.374,out,.805,.712,'392f37')
        for j in range(3):
            shelf=p+out*.071+Z*(.381+j*.216)
            if i==10:
                box(shelf,.819,.128,.041,'c18454',a)
                for k in range(4):
                    loaf=shelf+Z*.057+u*(k-1.5)*.178
                    spire(loaf,.084,.072,.073,'de9243',7)
                    spire(loaf+Z*.071,.072,.021,.039,'f5c481',7)
                    for offset in (-.024,.018):
                        t=loaf+out*.071+u*offset+Z*.066
                        face(t,t+u*.021,t+u*.002+Z*.028-out*.037,'ab582d')
            else:
                for side in (-1,1):
                    box(shelf+u*.316*side,.219,.151,.041,'c18454',a)
                    for k in range(3):
                        spine=shelf+Z*.041+u*(.244+k*.067)*side
                        h=.103+.052*abs(sin(j+k*2.65))
                        box(spine,.059,.112,h,['d46d49','39718b','d89e58','57968a'][(k+j+side)%4],a)
                        panel(spine+out*.059+Z*(h-.043),out,.048,.017,'e1c999')
        if i==11:
            box(p+out*.097+Z*1.042,.578,.081,.039,'ffe09b',a)
            bookseller(p,out)
        box(p+out*.119+Z*.353,.841,.207,.087,'ddb783',a)
        for k in range(7):
            panel(p+out*.027+u*(k-3)*.111+Z*.079,out,.092,.211,tint(front,.762))
    awning(p+Z*(1.259 if i==11 else 1.184),out,1.027,.249,cloth,i in (10,11))
    trade_sign(p+Z*1.531+out*.228,out,i-9)
    if i in (9,12):
        lamp=p+out*.153+u*(.419 if i==12 else -.419)
        spire(lamp,.056,.037,1.673,'32465b',8)
        spire(lamp,.107,.089,.197,'4a5258',8)
        branch(lamp+Z*1.525,lamp+out*.229+Z*1.767,.044,.029,'3e515c',6)
        cap=lamp+out*.316+Z*1.716
        box(cap,.247,.256,.083,'384a58',a)
        box(cap-Z*.174,.174,.189,.18,'ffe09b',a)
        box(cap-Z*.209,.206,.214,.039,'7b5838',a)

def city(p):
    # A single arcade behind the quay supports seven stepped wings.
    plinth=p+Z*.318
    spire(plinth,2.417,2.417,1.374,'2b425b',14,pi/14)
    for i in range(14):
        a=i*pi/7
        out=direction(a)
        u=Z.cross(out)
        q=plinth+out*2.363
        band='6ce9ec' if i%3 else 'df8edb'
        box(q-u*.526,.142,.092,1.37,'6a8497',a)
        if 9<=i<=12:
            storefront(P((q.x,q.y,STREET.z+.028)),out,i)
        elif i==13:
            # The right-hand corner serves cold drinks beneath the station deck.
            case=q-out*.025+Z*.094
            box(case,.217,.728,1.079,'ae3138',a)
            panel(case+out*.114+Z*.47,out,.648,.543,'c9ddd6')
            for row in range(3):
                shelf=case+out*.129+Z*(.502+.159*row)
                panel(shelf,out,.619,.017,'5a5159')
                for k in range(5):
                    can=shelf+u*(k-2)*.117+Z*.024
                    hue=['b7333b','2e7880','dea137','504a75'][(row+k)%4]
                    spire(can,.034,.036,.109,hue,6)
            panel(case+out*.115+Z*.099,out,.469,.139,'292f41')
            panel(case+out*.116+u*.164+Z*.312,out,.187,.068,'ffe09b')
        elif i%2:
            casement(q+Z*.283,out,.847,.753,'6791a6' if i%3 else 'dfa869','1f304b')
            awning(q+Z*1.186,out,.941,.217,'4f7081')
        else:
            doorway(q+Z*.028,out,'385f71','142841',.514,.99,True)
            for side in (-1,1):
                panel(q+u*.397*side+Z*.115+out*.017,out,.095,.886,'7d9fb0')
        panel(q+out*.016+Z*1.267,out,.963,.043,band)
    spire(plinth+Z*1.357,2.509,2.519,.123,'758a9d',14,pi/14)
    terrace=plinth+Z*1.48
    for j in range(7):
        a=TAU*j/7
        out=direction(a)
        u=Z.cross(out)
        # Retain the original draw for each building, at a human floor height.
        floors=(rng.randint(3,8)+1)//2
        q=terrace+out*1.735
        neon='6ce9ec' if j%2 else 'df8edb'
        w=1.263+.053*cos(1.513*j)
        storey=1.378
        for n in range(floors):
            t=q+Z*n*storey
            width=w-(.113 if n>1 else 0)
            box(t,1.159,width,storey,'354766',a)
            box(t+Z*1.227,1.237,width+.088,.123,'536580',a)
            for side,span,r in ((out,width,1.159),(u,1.159,width),(-u,1.159,width)):
                h=Z.cross(side)
                facebase=t+side*(r*.5+.008)
                panel(facebase+Z*.306,side,span-.078,.808,'1f3046')
                for m in range(3):
                    window=facebase+h*(m-1)*span*.298+side*.009
                    light=['688eac','82b9c3','3a5974','467395','ffe09b'][(m+n*3+j)%5]
                    panel(window+Z*.351,side,span*.251,.594,light)
                    panel(window+Z*.981,side,span*.251,.083,'608fa8')
                panel(facebase+side*.043+Z*1.251,side,span+.077,.069,neon)
            if n==1 and j in (0,4,6):
                edge=t+out*.705
                box(edge-Z*.046,.352,width+.184,.094,'a0abb1',a)
                railing(edge+out*.149+Z*.048,out,width+.13,'263b58')
        top=q+Z*(floors*storey)
        box(top,1.212,w,.142,'243551',a)
        spire(top+Z*.14,.862,.257,.585,'bdc9d6',4,a+pi/4)
        box(top+Z*.723,.455,.438,.081,'466581',a)
        if j%2==0 or j==5:
            spire(top+Z*.799,.073,.022,.77,'33506a',6)
            spire(top+Z*1.556,.059,.058,.102,'fb6c88',6)
    tower(terrace,1.458,'81a7bb','234266')

# One island unit is 2.25 m. The traveler's height is .78, including hair.
# Set openings in world units independently of the width available at each site.
def panel(p,out,w,h,col):
    u=Z.cross(out)*(.5*w)
    quad(p-u,p+u,p+u+Z*h,p-u+Z*h,col)

def doorway(p,out,wood,frame='503e35',width=.462,h=.96,glazed=False):
    u=Z.cross(out)
    a=atan2(u.y,u.x)
    panel(p+out*.008,out,width+.026,h+.019,'2a2630')
    for sign in (-1,1):
        q=p+u*sign*(width/2+.026)
        box(q,.052,.097,h,frame,a)
        box(q+Z*(h-.061),.089,.115,.073,tint(frame,1.34),a)
    box(p+Z*h,width+.168,.13,.079,frame,a)
    box(p+out*.049-Z*.059,width+.156,.192,.062,'928575',a)
    for i in range(5):
        q=p+u*((i-2)*width/5)+out*.017+Z*.011
        panel(q,out,width/5-.007,h-.026,tint(wood,.952+.078*sin(2.54*i)))
    for t in (.179,.657):
        box(p+out*.028+Z*h*t,width-.023,.038,.036,frame,a)
    if glazed:
        for i in (-1,1):
            q=p+out*.027+u*i*.096+Z*h*.732
            panel(q,out,.164,h*.181,'bdc2aa')
    box(p+u*(width*.326)+out*.056+Z*.434,.053,.044,.069,'dfa45c',a)

def casement(p,out,w,h,glass,frame='4e3a32',shutters=None):
    u=Z.cross(out)
    a=atan2(u.y,u.x)
    box(p,w,.062,h,frame,a)
    for sign in (-1,1):
        q=p+out*.037+u*sign*(w*.23)+Z*.047
        panel(q,out,w*.393,h-.102,glass)
        panel(q+out*.008+Z*(h-.178),out,w*.393,.076,mix(glass,'fbe2b2',.27))
        if shutters:
            t=p+u*sign*w*.708
            box(t,.385*w,.079,h,shutters,a)
            for z in (.168,.719):
                panel(t+out*.046+Z*h*z,out,.373*w,.046,tint(shutters,.69))
    box(p+out*.02-Z*.044,w+.105,.135,.058,tint(frame,1.37),a)

def awning(p,out,w,d,col,cloth=False):
    u=Z.cross(out)
    front=p+out*d-Z*(.33*d)
    for side in (-1,1):
        brace=u*side*w*.405
        branch(p+brace-Z*.158,front+brace-out*.043,.031,.027,'6f4934',4)
    for i in range(7):
        a,b=u*w*(i/7-.5),u*w*((i+1)/7-.5)
        c='fff0c1' if cloth and i%2 else tint(col,.93+.12*(i%2))
        quad(front+a,front+b,p+b,p+a,c)
        quad(front+b,front+a,front+a-Z*.062,front+b-Z*.062,c)
        if cloth: face(front+a-Z*.062,front+b-Z*.062,front+(a+b)/2-Z*.097,c)

def tiled_roof(p,u,w,d,rise,col):
    v=Z.cross(u)
    angle=atan2(u.y,u.x)
    ridge=p+Z*rise
    for side in (-1,1):
        q=p+side*u*(w+.013)
        face(q-v*(d+.128)*side,q+v*(d+.128)*side,q+Z*rise,'d1bc97')
        box(q-Z*.021,.088,2*d,.066,'5d4032',angle)
        box(q,.072,.076,rise,'78513c',angle)
        eave=p+side*v*(d+.128)
        low=eave-u*(w+.124)
        high=ridge-u*(w+.124)
        span=u*(2*w+.248)
        quad(low,low+span,high+span,high,tint(col,.704))
        box(eave-Z*.059,2*w+.302,.071,.099,'483428',angle)
        # Staggered shingles tip outward over the preceding course.
        for j in range(6):
            for k in range(11):
                t=(k-.5*(j%2))*.1
                a,b=max(0,t),min(1,t+.096)
                if a>=b: continue
                foot=low.lerp(high,j/6)+Z*.046
                top=low.lerp(high,(j+.99)/6)+Z*.019
                shade=tint(col,1.012+.121*sin(k*4.23+side*4+j*5.71))
                if side<0: quad(foot+span*a,foot+span*b,top+span*b,top+span*a,shade)
                else: quad(foot+span*b,foot+span*a,top+span*a,top+span*b,shade)
        for end in (-1,1):
            offset=u*(w+.099)*end
            branch(eave+offset,ridge+offset+Z*.037,.053,.042,'724732',5)
    branch(ridge-u*(w+.166)+Z*.038,ridge+u*(w+.166)+Z*.038,.063,.063,'8d5c40',7)
    chimney=p+u*w*.51+v*d*.555
    box(chimney,.239,.21,rise+.176,'89654d',angle)
    for z in (.056,.221):
        box(chimney+Z*(rise+z),.302,.263,.059,'c4a384',angle)
    box(chimney+Z*(rise+.276),.136,.161,.019,'483438',angle)

def cottage(p,s,r,col,style):
    # Keep each old footprint. The upper rooms project over the lane on timber joists.
    block(p,s*.97)
    u=direction(r)
    v=Z.cross(u)
    w,d=.746*s,.597*s
    step=on_ground(p-v*(d+.095))
    floor=P((p.x,p.y,step.z+.087))
    edge=[on_ground(p+u*w*i+v*d*j).z for i in (-1,1) for j in (-1,1)]
    depth=max(.276,floor.z-min(edge)+.142)
    two=style in ('watch','inn','house','bakery')
    shop=style in ('tickets','bakery')
    stone=style=='quarry'
    wall='dcbf89' if stone else 'e5ce9d' if shop else 'd0bd99'
    trim='624332' if not stone else '925336'
    shutters='3f6d68' if col[0] in ('8','9') else '91603f'
    storey=1.38 if two else 1.343
    box(floor-Z*depth,w*2,d*2,depth+storey,wall,r)
    box(floor-Z*depth,2*w+.043,2*d+.04,depth+.207,'7e6b56',r)
    for side in (-1,1):
        for end in (-1,1):
            q=floor+u*(w-.023)*side+v*(d-.023)*end
            box(q,.086,.086,storey+.018,trim,r)
        sidewall=floor+u*w*side
        glass='e2b567' if side>0 else '678286'
        if shop and side<0: doorway(sidewall-u*.021,-u,'8e543a')
        else: casement(sidewall+Z*.452,u*side,min(.523,1.06*d),.515,glass)
        panel(floor+v*(d+.007)*side+Z*1.161,v*side,2*w,.084,trim)
    if shop:
        casement(floor-v*d+Z*.43,-v,2*w-.19,.584,'4e4144')
        awning(floor-v*d+Z*1.173,-v,2*w+.13,.297,col,True)
        box(floor-v*(d+.054)+Z*.385,1.94*w,.17,.073,'825239',r)
        for i in range(4):
            q=floor-v*(d+.057)+u*w*(i-1.5)*.331+Z*.461
            spire(q,.057,.067,.067,'e2a343' if i%2 else 'ce6442',6)
    else:
        doorway(floor-v*(d+.021),-v,shutters if style=='watch' else '915431',trim,glazed=not stone)
        awning(floor-v*d+Z*1.19,-v,.765,.266,col)
        if w>.636:
            for side in (-1,1):
                casement(floor+u*side*(w+.26)*.50-v*d+Z*.451,-v,.244,.486,'ffe09b')
        casement(floor+v*d+Z*.47,v,.451,.492,'7b8b89')
    # Fit the doorstep to the local bank, including the sloping fairground.
    outer=on_ground(p-v*(d+.216))
    if floor.z>outer.z+.079:
        box(floor-v*(d+.161)-Z*.248,.622,.189,.169,'a58f71',r)
    eaves=floor+Z*storey
    if two:
        w+=.25
        d+=.202
        for j in (-1,0,1):
            box(eaves+u*j*(w-.133)-Z*.122,.119,2*d+.077,.124,trim,r)
        box(eaves-Z*.062,2*w+.091,2*d+.09,.126,'704830',r)
        upper=1.343
        box(eaves+Z*.061,2*w,2*d,upper,'f1dfbd',r)
        for side in (-1,1):
            for end in (-1,1):
                q=eaves+u*(w-.023)*side+v*(d-.023)*end
                box(q,.089,.089,upper+.084,trim,r)
                t=eaves+u*(w*.456)*side+v*d*end+Z*.414
                casement(t,v*end,min(.462,w*.497),.584,'ffdc94' if side>0 else '759091',trim,shutters)
            casement(eaves+u*w*side+Z*.441,u*side,.5,.61,'91abb7',trim,shutters)
            box(eaves+v*d*side+Z*1.201,2*w,.078,.073,trim,r)
        if style=='inn':
            q=eaves-v*d+Z*.286
            box(q-v*.092,1.93*w,.253,.078,'614036',r)
            for i in range(10):
                t=q+u*(i-4.5)*.19-v*.119+Z*.077
                spire(t,.089,.082,.079,'496e42',5)
                spire(t+Z*.074,.059,.026,.067,'de7057' if i%3 else 'f5d278',5)
        eaves+=Z*upper
    if stone:
        box(eaves,2*w+.218,2*d+.24,.096,'b77742',r)
        for side in (-1,1):
            box(eaves+u*w*side+Z*.092,.112,2*d,.271,'f1d09a',r)
            box(eaves+v*d*side+Z*.092,2*w+.116,.112,.266,'f1d09a',r)
    else:
        rise=.621+.22*s+(.246 if style=='alpine' else 0)
        tiled_roof(eaves,u,w,d,rise,col)

def volcano(p):
    n=55
    layers=[]
    for height_,radius in [(-2.3,4.35),(-.62,3.74),(.36,2.94),(1.51,2.25),(2.66,1.57),(3.05,1.27),(2.57,.93)]:
        layer=[]
        for i in range(n):
            a=i*TAU/n
            r=radius*(1+.092*cos(a*5)+.047*sin(a*14)+.043*sin(19*a+height_))
            h=height_+.19*sin(3*a)+roll(-.105,.105)
            layer.append(p+direction(a)*r+Z*h)
        layers.append(layer)
    for i in range(n):
        for j in range(1,len(layers)):
            l,m=layers[j-1],layers[j]
            rock=pick(['554336','483c37','4f433e','5b4b43','6b5848','60524e'])
            if j==6: rock='973b1c'
            if j<=5 and i in (7,16,29,34,47): rock='e96924' if j>1 else '9d462a'
            quad(l[i-1],l[i],m[i],m[i-1],rock)
        face(layers[-1][i-1],layers[-1][i],p+Z*2.56,pick(['ff8a2b','ffab46','ed6c23']))
    for _ in range(75):
        a=roll(0,TAU)
        radius=roll(2.66,4.3)
        q=p+direction(a)*radius
        q.z=height(q.x,q.y)-.2
        boulder(q,roll(.18,.76),pick(['483a31','4c4038','725845']),roll(1,2))

def features():
    global group
    for i,(x,y) in enumerate(centers):
        group=f'{i+5:02d} | '+names[i]
        p=point(x,y)
        block(p,[3.83,2.46,2.94,3.21,2.75,2.69,1.76][i])
        if i==0:
            volcano(p)

        elif i==1:
            tree(p,2.45,'486e33')
            for j in range(7):
                q=point(x+cos(j)*2.61,y+sin(j)*2.61)
                spire(q,.31,.14,1.16,'fff0b3')
                spire(q+Z*1.16,.78,0,.77,pick(['ca5b55','ee842e']))
            for j in range(5):boulder(p+direction(j*1.257)*1.86+Z*4.36,1.16,'7f8332')
        elif i==2:
            for j in range(6):
                radius=2.93-j*.108
                spire(p-Z*.483,radius,radius,.621+.104*j,'e9be83' if j%2==0 else 'f6d59b',16)
            for j in range(8):
                q=p+direction(j*pi/4+pi/8)*1.9+Z*.59
                spire(q,.48,.48,.22,'d7a85c')
                spire(q+Z*.22,.32,.27,2.7,'fae6b9')
                spire(q+Z*2.91,.4,.5,.28,'e2ba64')
            spire(p+Z*3.76,2.65,2.54,.36,'ffd08c')
            spire(p+Z*4.13,2.32,0,1.48,'399e95')
            boulder(p+Z*5.84,.44,'ffd967')
        elif i==3:
            spire(p-Z*.83,3.16,2.64,1.47,'51455e',9)
            tower(p+Z*.65,1.3,'918476','313342')
            for j in range(5):
                tower(p+direction(TAU*j/5)*1.88+Z*.65,roll(.58,.84),'978c84','394354')
        elif i==4:
            spire(p-Z*.6,2.25,2.25,2.45,'f8e7c8',12)
            q=ring(p+Z*1.85,2.72,16)
            for j in range(16):
                face(q[j-1],q[j],p+Z*4.48,'ec5467' if j%2 else 'fff1c2')
                spire(p+direction(TAU*j/16)*2.18,.09,.09,1.98,'b65733',5)
            spire(p+Z*4.4,.12,.08,1.18,'ffba39')
            face(p+Z*5.6,p+Z*4.87,p+Z*5.21+P((1.34,0,0)),'e43a47')
            for j in range(4):
                q=p+direction(j*1.57)*2.4
                q.z=height(q.x,q.y)
                boulder(q+Z*3.3,.43,pick(['eb384e','fdac48','a9deea']),1.53)
                spire(q,.035,.025,3.32,'fce7bd',4)
        elif i==5:
            city(p)
        else:
            for n in range(5):spire(p+Z*(n*1.05-.53),1.4-.15*n,1.25-.15*n,1.05,'fbebcc' if n%2==0 else 'd7503b',12)
            spire(p+Z*4.7,1.12,1.12,.3,'333951')
            spire(p+Z*5,.79,.79,1.04,'ffce58')
            spire(p+Z*6.04,1.16,0,1.22,'24435e')
    group='12 | Port and villages'
    for x,y,style in [(-17,-7,'watch'),(-13,-13,'fisher'),(-11,-12,'house'),(-15,9,'bakery'),
                      (-9,11,'tickets'),(9.1,-5.4,'house'),(15.9,-6.2,'fisher'),
                      (14,9,'quarry'),(9,13,'alpine')]:
        cottage(point(x,y),roll(.57,.96),roll(-1,1),pick(['954326','693632','375159']),style)
    jetty=direction(2.09)
    for i in range(26):
        p=P((-17-.32*i,-10-.17*i,.28))
        box(p,1.69,.35,.18,tint('b78050',1+.076*sin(i*2.77)),2.09)
        if i%6==0:
            for s in (-1,1):
                post=p+jetty*.7*s
                spire(post-Z*1.32,.11,.1,1.96,'613f36',6)
                spire(post+Z*.511,.111,.114,.057,'c6a279',6)
                if i>6 and not (i==24 and s==1):
                    prev=post+P((1.92,1.02,0))
                    for h in (.331,.491):
                        mid=post.lerp(prev,.5)+Z*(h-.092)
                        branch(post+Z*h,mid,.018,.016,'b9a580',4)
                        branch(mid,prev+Z*h,.016,.018,'b9a580',4)
    for s in (-1,1):
        a=P((-17,-10,.275))+jetty*.69*s
        branch(a,a+P((-8,-4.25,0)),.113,.116,'5a453a',5)
    group='13 | Crown'
    p=P((0,0,.415))
    for n in range(3):spire(p+Z*(n*.17),2.66-.34*n,2.66-.34*n,.18,['544f4d','b6945a','766854'][n],12)
    for j in range(5):
        q=p+direction(j*TAU/5)*1.23+Z*.53
        spire(q,.37,0,1.55,'fbd770',5)
        boulder(q+Z*1.57,.16,'fff1ad')
    spire(p+Z*.52,1.31,1.38,.61,'d99138',10)
    spire(p+Z*1.13,1.41,1.42,.16,'ffe290',10)
    spire(p+Z*1.4,.08,.62,1.1,'33bad6',6)
    spire(p+Z*2.5,.62,.05,1.27,'90ffff',6)
    block(p,1.68)


def pinnacle(x,y,r,h,salt,kind='ice'):
    # Each stratum has a broken edge. Several spurs meet in a single summit.
    p=point(x,y)-Z*.53
    block(p,r*.81)
    n=17
    rings=[]
    lean=direction(salt)*r*.32
    if kind=='ice':
        levels=[(1.04,0),(.84,.28),(.60,.47),(.46,.57),(.39,.72),(.21,.84),(.043,1)]
    else:
        levels=[(1,0),(.92,.22),(.67,.36),(.83,.47),(.81,.56),(.57,.63),(.65,.86),(.67,.95),(.57,1)]
    for radius,t in levels:
        row=[]
        for i in range(n):
            a=i*TAU/n
            w=1+.14*cos(5*a+salt)+.086*sin(a*9+t)+.082*cos(2*a+salt)
            z=t+(.047*sin(a*4+salt)+.08*cos(a*7+t))*(.29 if kind!='ice' else sin(t*pi))
            row.append(p+direction(a)*w*r*radius+lean*t+Z*z*h)
        rings.append(row)
    cold=['5f6c75','77858a','485568','8c9899','637985']
    dry=['87573b','a4744d','6f4738','c39369','8f5e44','9a6142','c48c56','bc915e']
    for j in range(1,len(rings)):
        low,high=rings[j-1],rings[j]
        for i in range(n):
            if kind=='ice':
                col=pick(cold)
                if j>=5 or j>=3 and i%5<2: col=pick(['d5e2e5','f5f4e9','e5edef','b4ced1'])
            else: col=tint(dry[j-1],roll(.88,1.09))
            quad(low[i-1],low[i],high[i],high[i-1],col)
    for i in range(n):
        face(rings[-1][i-1],rings[-1][i],p+Z*h+lean,'eff7ff' if kind=='ice' else 'dbaf77')

def arch(origin,direction_,s):
    # An eroded limestone window with a high arch between two pillars.
    p=origin
    a=direction(direction_)
    b=direction(direction_+pi/2)
    prev=None
    for i in range(16):
        angle=pi*i/15
        center=p+s*(a*2.14*cos(angle)+Z*3.47*sin(angle))
        outer=a*cos(angle)+Z*sin(angle)
        strip=[]
        for j in range(8):
            t=j*pi/4
            strip.append(center+(outer*cos(t)+b*sin(t))*s*(.53+.56*(cos(angle)**6)+roll(-.09,.17)))
        if prev:
            for j in range(8):
                quad(prev[j-1],prev[j],strip[j],strip[j-1],pick(['d0b382','9b8966','b89d71','ae9270','bea778']))
        prev=strip
    for sign in (-1,1):
        q=p+a*s*sign*2.13
        block(q,s*.99)
        for i in range(8):
            boulder(q+direction(roll(0,TAU))*roll(.1,1.06)*s,roll(.36,.88)*s,pick(['978975','675e51','968376']),1.4)

def basin():
    global group
    group='15 | Wild Grove • twin cataracts'
    p=P((13,-3.86,.36))
    for i in range(10):
        q=point(13+cos(i*.62)*3.76,-1.94+1.63*abs(sin(i*.62)))
        boulder(q-Z*.4,roll(.7,1.47),pick(['595f45','6d6850','615e52','656a4d']),roll(1.8,3.4),9)
        block(q,1.07)
    for j in range(50):
        a=TAU*j/50
        q=p+P((cos(a)*3.2,sin(a)*2.21,0))
        boulder(q-Z*.11,roll(.14,.54),pick(['9b916d','837657','826e51','4d6545']),roll(.6,1.84))
    group='Water | Spring'
    edge=[p+P((cos(a*TAU/66)*3.24,sin(a*TAU/66)*2.28,0)) for a in range(66)]
    for i in range(len(edge)):
        face(p,edge[i-1],edge[i],pick(['117275','267d7a','267a74']))
    for j in (-1,1):
        x=p.x+j*.56
        for l in range(6):
            w=.108
            a=x+.11*(l-2.5)
            top=2.83+.25*j+.18*cos(l*.8)
            first=None
            for t in range(9):
                r=t/8
                q=P((a+.042*sin(r*pi*1.83+l),-1.14-1.48*r,top-(top-.37)*r*r))
                if first:
                    quad(first,first+X*w,q+X*w,q,'d5ffed' if l%3 else '6fc8d1')
                first=q
            boulder(first,.17,'d2f4ea',.88)
    group='15b | Water meadow'
    for j in range(24):
        a=roll(0,TAU)
        q=p+P((cos(a)*2.71,sin(a)*1.7,.022))
        spire(q,.129,.136,.013,'6a9544',7)
        if j%4==0:boulder(q+Z*.027,.069,'fee1bc')

def geology():
    global group
    group='16 | Night Hollow • glacial cirque'
    for i,(x,y,r,h) in enumerate([(-.62,17.23,2.35,4.51),(1.84,19.23,2.58,6.28),(4.36,19.5,2.02,4.97),
            (7.35,19.38,2.45,5.36),(10.06,16.24,2.26,5.15),(11.81,14.42,1.99,5.33),(9.67,12.89,1.67,3.71)]):
        pinnacle(x,y,r,h,i)
    for j in range(28):
        q=point(roll(-1,11),roll(16,20))
        boulder(q,roll(.24,.87),pick(['c7dee0','92afb2','e1ebed']),roll(.8,1.58))
    group='17 | Sun Ruins • mesas and sea caves'
    for i,(x,y,r,h) in enumerate([(20.2,2.28,1.7,3.81),(21.96,1.4,1.36,3.55),
            (16.42,9.65,1.75,3.32),(14.3,10.71,1.31,2.34),(21.64,6.45,.78,2.97)]):
        pinnacle(x,y,r,h,i+9,'mesa')
    arch(P((23.65,4.89,-.56)),.37,1.18)
    group='18 | Galehorn • tide stacks'
    arch(P((-20.99,-13.09,-.63)),.31,.91)
    for i in range(36):
        x=roll(-19,-12)
        y=-15.1+.73*sin(.7*x)+roll(-1,1)
        p=point(x,y)
        boulder(p-Z*.43,roll(.45,1.25),pick(['676255','706c60','666b67','736758']),roll(.8,2.83))
        block(p,.47)
    group='19 | Fairground • cultivated terraces'
    for i in range(4):
        for j in range(18):
            a=.58+j*.116
            r=1.75+i*.68+.149*sin(a*5)
            x=-13.76+r*cos(a)
            y=14.32+r*sin(a)
            p=point(x,y)
            box(p-Z*.34,.53,.205,.512,pick(['95866c','ad9576','ae997c']),a+pi/2)
            for n in range(4):
                t=p+direction(a)*.34+direction(a+pi/2)*(n-2)*.12
                t.z=height(t.x,t.y)
                spire(t-Z*.04,.067,.024,roll(.21,.42),pick(['b9aa56','c6b957','98a84f']),5)
    group='20 | Ember Peak • columns of basalt'
    for i in range(156):
        a=roll(3.35,6.11)
        d=roll(3.43,6.25)
        p=point(1+d*cos(a),-16+d*sin(a))
        h=roll(.33,1.31)*(1-.8*(d-3.43)/3)
        rock=pick(['443d3c','544640','635451','382f2f','46464c'])
        # Broken paving along the southern path leaves the traveller's boots visible.
        if d>3.67 and (abs(p.x-1)<1.35 or road(p.x,p.y)<.701): h*=.09
        spire(p-Z*.25,.29,.268,h+.31,rock,6,a)
        if i%3==1:
            spire(p+Z*(h-.022),.283,.257,.102,tint(rock,1.31),6,a)
    group='21 | Neon City • breakwater'
    for i in range(19):
        p=P((-20.61,1.63+.309*i,-1.07))
        box(p,.54,.307,1.33,'5c6165')
        if i%2==0:boulder(p-X*.46+Z*.58,.51,'575656')
    for j in range(3):
        q=P((-21.56,2.06+j*2.36,.14))
        box(q,2.46,.37,.12,'715845')
        spire(q-X*1.06-Z*1.1,.11,.11,1.38,'39312c')
        punt=q+P((-.24,-.713,-.318))
        plank='aa6e42' if j!=1 else '336079'
        rim=[punt+P((x,y,0)) for x,y in [(-.872,-.216),(.296,-.362),(.922,0),(.296,.362),(-.872,.216)]]
        for k,edge in enumerate(rim):
            other=rim[k-1]
            quad(other-Z*.315,edge-Z*.315,edge+Z*.167,other+Z*.167,plank)
            face(punt,other,edge,'735543')
            branch(other+Z*.174,edge+Z*.174,.035,.035,'d4b388',4)
        for s in (-1,1):
            box(punt+X*.339*s+Z*.097,.192,.563,.052,'ce9a58')
        branch(rim[-1]+Z*.174,q-X*1.06+Z*.213,.016,.016,'b99e78',4)
        branch(punt-X*.481-Y*.143+Z*.157,punt+X*.635+Y*.184+Z*.226,.027,.026,'775033',4)
    basin()


# These small-scale details use a separate seed so the existing paths stay open.
paint=random.Random(1181)
def branch(p,q,r,s,col,n=5):
    axis=(q-p).normalized()
    normal=axis.cross(Z if abs(axis.z)<.91 else X).normalized()
    tangent=axis.cross(normal)
    strip=[normal*cos(i*TAU/n)+tangent*sin(i*TAU/n) for i in range(n)]
    for i,a in enumerate(strip):
        b=strip[i-1]
        quad(p+b*r,p+a*r,q+a*s,q+b*s,col)

def garland(p,q,count,sag):
    for i in range(count):
        def line(t):
            return p.lerp(q,t)-Z*(sag*sin(pi*t))
        a=line(i/count);b=line((i+1)/count)
        branch(a,b,.016,.014,'463836',3)
        face(a.lerp(b,.07),a.lerp(b,.88),(a+b)/2-Z*.26,['ea5b4b','ffdf7d','61babe'][i%3])

def orchard(p,s,hue):
    # Small leaf sprays soften the faceted silhouettes of the larger crowns.
    for j in range(4):
        a=paint.random()*TAU
        q=p+direction(a)*s*.694+Z*s*paint.uniform(.1,.47)
        for k in (-1,0,1):
            d=direction(a+k*.86)
            side=d.cross(Z)*s*.112
            base=q-d*s*.21
            tip=q+d*s*paint.uniform(.23,.4)+Z*s*paint.uniform(.016,.344)
            hue1=mix(hue,'afd063',paint.uniform(.035,.31))
            face(base,q+side,tip,hue1)
            face(q-side,base,tip,tint(hue1,.87))

def canopy():
    global group
    group='22 | Wild Grove • buttress roots and hanging lanterns'
    p=point(*centers[1])
    for i in range(9):
        a=i*TAU/9
        b=direction(a)
        q=p+b*1.86
        q.z=height(q.x,q.y)-.145
        knee=q.lerp(p,.47)+Z*.76
        branch(p+Z*2.36,knee,.28,.232,'58412d',7)
        branch(knee,q,.232,.061,'654932',7)
        q=p+b*2.49+Z*4.49
        branch(p+Z*1.4,q,.18,.078,'55402d',7)
        end=p+b*2.51+Z*paint.uniform(1.37,2.72)
        for t in range(13):
            def vine(u):
                return q.lerp(end,u)+direction(u*TAU*1.4+i)*.105
            root=vine(t/13)
            branch(root,vine((t+1)/13),.023,.026,'42612a',4)
            if t%2:
                d=direction(a+t*1.32)
                face(root,root+d*.194-Z*.234,root+d.cross(Z)*.16-Z*.126,'74a149')
        end=vine(1)
        spire(end-Z*.13,.11,.021,.13,'ffd9a0',6)
        spire(end-Z*.33,.012,.11,.203,'61e2c1',6)
    # Bracts and gills around each toadstool.
    for j in range(7):
        q=point(p.x+cos(j)*2.61,p.y+sin(j)*2.61)+Z*1.153
        for i in range(8):
            d=direction(i*TAU/8)
            face(q-Z*.18,q+d*.739,q+direction((i+1)*TAU/8)*.739,'dfc792')
            s=.384 if i%2 else .527
            t=q+d*s+Z*(.789-s*.97)
            face(t-d*.069+Z*.071,t+d.cross(Z)*.087,t+d*.067-Z*.052,'fff3ce')
            face(t-d*.069+Z*.071,t-d.cross(Z)*.087,t+d*.067-Z*.052,'ffdfac')

def landmarks():
    global group
    canopy()
    group='22b | Reeds • wildflowers and riparian grasses'
    for _ in range(3940):
        x,y=paint.uniform(-44,44),paint.uniform(-44,44)
        if bank(x,y)<.68 or water(x,y) or hypot(x,y)<3.18 or abs(x-river(y))<1.19 or road(x,y)<.67: continue
        if y<-12 and x>-5 and x<6 or x>12 and y>2: continue
        p=point(x,y)-Z*.051
        size=paint.uniform(.72,1.44)
        hue=paint.choice(['7f993e','728446','a8a643','7ca052','587748','8a9837'])
        for i in range(6):
            a=i*2.416
            axis=direction(a)
            q=p+axis*paint.uniform(.04,.237)
            v=axis.cross(Z)*size*.045
            end=q+(axis*.21+Z*paint.uniform(.11,.38))*size
            face(q-v,q+v,end,hue)
        if paint.random()>.26: continue
        col=paint.choice(['fee6a5','fb9e69','fff6d9','b9b8fc'])
        for i in range(3):
            d=direction(2.11*i)
            q=p+d*.133
            top=q+Z*paint.uniform(.23,.388)
            face(q-X*.021,q+X*.016,top,'6b833a')
            for j in range(4):
                t=direction(j*pi/2)*.06
                face(top,top+t+Z*.061,top+t.cross(Z)+Z*.043,col)
    group='23 | Galehorn • lantern gallery'
    p=point(-14,-10)
    spire(p+Z*4.78,1.28,1.28,.15,'25324a',16)
    for j in range(16):
        d=direction(TAU*j/16)
        q=p+d*1.21+Z*4.89
        spire(q,.029,.023,.42,'32465d',5)
        branch(q+Z*.40,p+direction(TAU*(j+1)/16)*1.21+Z*5.29,.028,.027,'304562',5)
        if j%2==0: spire(p+d*.789+Z*4.96,.06,.064,1.12,'203147',5)
        if j%4==1:
            for k in (0,1,2):
                q=p+d*(1.245-.212*k)+Z*(.381+1.504*k)
                box(q-d*.046,.147,.358,.611,'392f40',TAU*j/16)
                casement(q+d*.032,d,.273,.517,'ffdca3' if (j+k)%3 else '60798a','26344b')
    spire(p+Z*7.21,.12,.07,.51,'d8ac6a',6)
    group='24 | Night Hollow • castle ward'
    p=point(6,16)
    for j in range(20):
        a=TAU*j/20
        q=p+direction(a)*2.26
        box(q-Z*.35,.36,.772,1.96,'6a697b',a)
        box(q+Z*1.61,.41,.792,.11,'afa299',a)
        box(q+Z*1.72,.41,.38,.29,'918992',a)
        out=direction(a)
        u=Z.cross(out)
        for k in range(4):
            stone=q+out*.186+Z*(.686+k*.216)
            for side in (-1,1):
                c=['746e7b','676573','837a81'][(k+side+j)%3]
                panel(stone+u*side*.184,out,.353,.193,c)
        box(q+Z*1.498,.41,.767,.059,'524e62',a)
        if j%4==2:
            box(q+direction(a)*.186+Z*.7,.045,.138,.52,'322d41',a)
            box(q+direction(a)*.217+Z*.736,.02,.066,.33,'ffe09b',a)
    group='25 | Sun Ruins • mosaic dome and radial colonnade'
    p=point(17,5)
    for i in range(8):
        a=TAU*i/8
        q=p+direction(a+pi/8)*1.90+Z*.59
        spire(q+Z*.33,.36,.36,.13,'ce853f',8)
        spire(q+Z*2.69,.33,.35,.21,'ddab67',8)
        for j in range(6):
            d=direction(j*pi/3)
            spire(q+d*.285+Z*.46,.041,.036,2.25,'ffe6b7',5)
        q=p+direction(a)*2.339+Z*4.12
        branch(q,p+Z*5.628,.077,.043,'edc268',5)
        branch(q,p+direction(a+TAU/8)*2.339+Z*4.12,.113,.113,'ae673b',5)
        d=direction(a+pi/8)
        box(p+d*2.465+Z*3.809,.053,.77,.22,'2e746e',a+pi/8)
    group='26 | Neon City • quay crane'
    p=P((-20.61,5.42,.21))
    for s in (-1,1):
        t=p+P((0,.38*s,0))
        branch(t,t+Z*2.66,.079,.061,'bc7136',5)
        branch(t-X*.31,t+Z*1.43,.06,.05,'de9949',4)
    branch(p+X*.67+Z*2.21,p-X*1.86+Z*3.02,.1,.072,'efac49')
    branch(p+X*.67+Z*2.21,p+Z*3.27,.04,.03,'463b38')
    branch(p+Z*3.27,p-X*1.86+Z*3.02,.04,.03,'463b38')
    branch(p-X*1.75+Z*2.989,p-X*1.75+Z*1.28,.026,.026,'4f3b3b',4)
    box(p-X*1.75+Z*.902,.43,.49,.42,'a06c39')
    group='27 | Fairground • festival flags and observation wheel'
    p=point(-9,15)
    for i in range(8):
        a=i*TAU/8
        garland(p+direction(a)*2.71+Z*1.85,p+direction(a+pi/4)*2.71+Z*1.85,5,.21)
    p=point(-11.58,17.06)
    center=p+Z*2.24
    for side in (-1,1):
        base=center+P((0,.219*side,0))
        for i in range(16):
            a=i*TAU/16
            q=base+P((cos(a)*1.97,0,sin(a)*1.97))
            r=base+P((cos(a+pi/8)*1.97,0,sin(a+pi/8)*1.97))
            branch(q,r,.062,.062,'f1c066',5)
            if i%2: continue
            branch(q,base,.031,.03,'dc6042',4)
            if side==1: box(q+P((0,-.219,-.34)),.48,.65,.31,['d53e41','268883','ac5587','da9a32'][i//2%4])
        for sign in (-1,1):
            branch(base,p+P((sign*.92,.44*side,-.16)),.1,.14,'535166')
    group='28 | Crown • engraved calendar and bronze orrery'
    p=P((0,0,.415))
    for i in range(48):
        a=TAU*i/48
        d=direction(a)
        box(p+d*2.488+Z*.181,.19 if i%4 else .32,.065,.011,'e2bc6c',a)
        if i%4==0:
            branch(p+d*1.976+Z*.515,p+direction(a+pi/6)*1.976+Z*.515,.036,.036,'ebc281')
    for j in range(2):
        u=direction(1.05+j*1.23)
        v=Z*.54+u.cross(Z)*.842
        center=p+Z*2.47
        for i in range(32):
            def dial(a):
                return center+(u*cos(a)+v*sin(a))*(1.01+.115*j)
            branch(dial(i*pi/16),dial((i+1)*pi/16),.022,.022,'f6cc73',4)

def headlands():
    """The outer paths connect a second destination in each region."""
    global group
    group='29 | Ember Peak • Cinder Steps'
    p=point(*outposts[0])
    # A collapsed lava tube leaves a ring of black basalt columns around a glowing pool.
    for i in range(64):
        d=direction(i*TAU/64)
        q=p+d*(2.1+roll(-.4,.33))
        spire(q-Z*2.1,.426,.405,roll(2.3,3.75),'453738' if i%3 else '5a4546',6)
        if i%8==0:
            spire(q+Z*.57,.204,.096,roll(.84,2.16),'e96924',5)
    spire(p+Z*.25,2.23,2.09,.39,'ff8a2b',26)
    block(p,2.6)
    for i in range(13):
        q=point(7+roll(-4,4),-33+roll(-4,4))
        spire(q-Z*.25,.29,.198,1.49,'412f32',6)
    for i in range(23):
        x=12.42+.36*i
        y=-28.5+1.67*cos(i*.39)
        if bank(x,y)<1.2:continue
        q=point(x,y)
        boulder(q-Z*.54,roll(.51,1.25),pick(['442f34','674040','594343']),roll(1.7,3.6),7)
        block(q,.48)

    group='30 | Wild Grove • Lantern Shrine'
    p=point(*outposts[1])
    block(p,1.82)
    # Four occupied floors. The turned-up corners are continuous with each tiled pitch.
    box(p-Z*.849,2.52,2.52,1.041,'617c6f')
    for j in range(5):
        box(p-Y*(1.672-.091*j)-Z*.59,.969,.103,.658-.104*(4-j),'96a38c')
    for j in range(4):
        q=p+Z*(1.495*j+.193)
        r=1.77-.25*j
        half=r*.67
        box(q,2*half,2*half,1.521,'b76433')
        for i in range(4):
            out=direction(i*pi/2)
            u=Z.cross(out)
            anchor=q+out*half
            box(anchor+Z*.177,2*half+.057,.109,.085,'673a32',i*pi/2+pi/2)
            if j==0 and i==3:
                doorway(anchor+out*.027,out,'7f3b2c','512f29',.512,.996)
                for side in (-1,1):
                    lantern(anchor+u*.851*side+out*.107+Z*1.221,.78)
            else:
                for side in (-1,1):
                    casement(anchor+u*half*.432*side+Z*.389,out,half*.677,.651,
                             'ffdc8b' if (i+j)%3 else 'ffe09b','432f35')
            box(anchor+Z*1.102,2*half+.153,.151,.097,'e8aa55',i*pi/2+pi/2)
            spire(anchor-u*half,.081,.074,1.345,'9c4128',7)
            for k in (-1,0,1):
                bracket=anchor+u*k*half*.835+Z*.989
                branch(bracket,bracket+out*.241+Z*.243,.043,.057,'814330',4)
            def roof(t,h):
                edge=q+(out+u*t)*(.9546*r)+Z*(1.262+.135*abs(t)**3)
                if j==3: ridge=q+(out+u*t)*.104+Z*2.061
                else: ridge=q+(out+u*t)*((r-.25)*.657)+Z*1.545
                return edge.lerp(ridge,h)-Z*(sin(h*pi)*.043)
            for n in range(10):
                a,b=-1+.2*n,-.8+.2*n
                for band in range(4):
                    h=band/4
                    shade=['275858','1b6664','216261','226c68'][(n*3+band*2+i)%4]
                    quad(roof(a,h),roof(b,h),roof(b,h+.25),roof(a,h+.25),shade)
                left,right=roof(a,0),roof(b,0)
                quad(right,left,left-Z*.091,right-Z*.091,'293d43')
                branch(left,right,.034,.034,'efaa47',4)
            for band in range(4):
                h=band/4
                branch(roof(-1,h),roof(-1,h+.25),.054,.047,'ca934a',5)
    spire(p+Z*6.729,.211,.194,.144,'724330',8)
    spire(p+Z*6.86,.136,.017,.847,'f6b944')
    for i in range(4):
        q=point(27-.6*i,-20.4-i*1.38)
        for s in (-1,1):
            base=q+X*1.44*s
            spire(base-Z*.65,.138,.119,3.384,'bb3925')
            spire(base-Z*.68,.253,.224,1.03,'47352e')
            block(base,.27)
            spire(base+Z*2.422,.19,.192,.041,'ffd889')
            for side in (-1,1):
                branch(base+Z*2.062,base+X*side*.391+Z*2.48,.067,.086,'903a2f',5)
        box(q+Z*2.48,3.84,.265,.174,'c44932')
        box(q+Z*2.64,4.24,.427,.095,'2d3542')
        box(q+Z*2.733,4.109,.312,.062,'865034')
        garland(q+X*1.36+Z*2.499,q-X*1.36+Z*2.499,7,.38)
    # A forest of long, bent bamboo on the sheltered bank.
    for i in range(112):
        x=roll(20,34);y=roll(-25,-9)
        if bank(x,y)<1.12 or road(x,y)<1.2 or hypot(x-27,y+17)<3:continue
        q=point(x,y)
        v=direction(roll(0,6.28))
        h=roll(2.25,4.2)
        spire(q-Z*.22,.079,.052,h,'58854d',5,0,v*.328)
        for j in range(5):
            t=q+v*.31+Z*(h-roll(.21,1.5))
            b=direction(j*2.399)
            face(t,t+b*.685+Z*.25,t+b*.36+b.cross(Z)*.151,'84a742')
    group='31 | Sun Ruins • Amber Gorge'
    p=point(*outposts[2])
    # Two broken courses of arched waterway cross the eroded valley.
    for j in range(6):
        q=p+X*(j-3)*2.39+Z*.55
        box(q-Z*3,.56,.93,5.46,'bb8b56')
        box(q+Z*2.33,.79,1.12,.27,'e3ba77')
        box(q+Z*3.68,.62,1.08,.25,'efc48a')
        block(q,.61)
        if j==5: continue
        for i in range(11):
            a=i*pi/11
            b=(i+1)*pi/11
            r=q+X*1.195+Z*2.042
            for s in (-1,1):
                def step(t,k):
                    return r+P((k*cos(t),s*.473,k*sin(t)))
                col='e7bc84' if i%2 else 'c39466'
                quad(step(a,.968),step(b,.968),step(b,1.336),step(a,1.336),col)
            quad(step(a,.968),step(b,.968),step(b,.968)-P((0,.946,0)),step(a,.968)-P((0,.946,0)),'895b41')
        box(q+Z*3.33+X*1.19,2.41,.95,.441,'b57951')
        box(q+Z*3.727+X*1.19,2.42,1.09,.106,'f1c685')
    for j in range(8):
        x=22.53+j*1.96; y=9.67+3.02*sin(.51*x)+roll(-1.11,1.11)
        if bank(x,y)>1.52:pinnacle(x,y,roll(.7,1.34),roll(2.15,4.48),j+12,'mesa')

    group='32 | Night Hollow • Frostwatch'
    p=point(*outposts[3])
    block(p,2.22)
    spire(p-Z*1.945,2.176,2.137,1.37,'53687c',12)
    for i in range(3):spire(p+Z*(i*.416-1.036),2.174-.171*i,2.159-.171*i,.456,'7c9099',12)
    spire(p+Z*.174,1.73,1.58,2.069,'d4e5e7',12)
    spire(p+Z*2.22,1.83,1.79,.32,'283d56',12)
    spire(p+Z*2.541,1.78,1.34,.87,'537997',18)
    spire(p+Z*3.41,1.34,.375,.674,'7ca3b5',18)
    for j in range(18):
        e=direction(TAU*j/18)
        a=p+Z*2.541+1.783*e
        b=p+Z*3.41+1.34*e
        c=p+Z*4.084+.375*e
        branch(a,b,.035,.037,'bad1d5',5)
        branch(b,c,.037,.025,'86aabc',5)
        if j not in (15,16):
            q=p+Z*.154+e*1.784
            spire(q,.028,.026,.558,'4b5e7a',4)
            if j!=14: branch(q+Z*.532,p+Z*.686+direction(TAU*(j+1)/18)*1.784,.025,.026,'7f99ad',4)
    for i in range(10):
        if i==9: continue
        a=i*TAU/10
        box(p+Z*.731+direction(a)*1.611,.169,.381,1.15,'35495b',a)
        casement(p+Z*.806+direction(a)*1.711,direction(a),.279,.974,'ffe09b','283d56')
    out=direction(-pi/4)
    q=p+out*1.813+Z*.264
    box(q-out*.145,.328,.883,1.275,'476381',-pi/4)
    doorway(q+out*.024,out,'5f8797','273a56',.498,.998,True)
    awning(q,out,.955,.273,'6592a8')
    for j in range(3):
        box(q+out*(.119+.103*j)-Z*.481,.125,.784,.397-j*.107,'bbc1bd',-pi/4)
    a=p+Z*3.5
    q=p+P((1.4,-1.37,5.591))
    branch(a,q,.428,.568,'cc9757',12)
    branch(q,q+(q-a)*.149,.632,.641,'2e384d',12)
    branch(q+(q-a)*.149,q+(q-a)*.157,.517,.517,'61e2c1',12)
    for i in range(12):
        x=-3.27+1.91*i; y=35.4+1.53*cos(x*.83)
        if bank(x,y)>1.1:pinnacle(x,y,roll(1.06,1.95),roll(3.48,6.99),i+26)
    group='Water | Glacial lake'
    p=P((-6.25,32.47,.571))
    rim=[p+P((cos(i*TAU/64)*5.41,sin(i*TAU/64)*3.53,0)) for i in range(64)]
    for i in range(64):face(p,rim[i-1],rim[i],'267c99')
    group='33 | Night Hollow • Moraine lake'
    for i in range(53):
        a=roll(.071,3.28)
        q=p+P((cos(a)*5.11,sin(a)*3.26,-.181))
        boulder(q,roll(.173,.966),pick(['efffff','a6bcca','7bbabe','798b99']),roll(.95,2.41))
    for i in range(14):
        a=roll(0,TAU)
        q=p+P((cos(a)*roll(1,4),sin(a)*roll(.53,2.3),-.032))
        spire(q,.64,.59,.074,'bee3ed',5,a)

    group='34 | Fairground • Mill Vale'
    p=point(*outposts[4])
    block(p,1.54)
    spire(p-.51*Z,1.57,1.07,4.89,'e6ce94',12)
    spire(p+4.36*Z,1.36,.126,1.44,'7e332e',12)
    for j in range(12):
        t=j*TAU/12
        axis=direction(t)
        start=p+axis*1.567
        if j==9: start=p+axis*1.411+Z*1.45
        branch(start,p+Z*4.34+axis*1.078,.052,.063,'765337')
        branch(p+axis*1.376+Z*4.346,p+Z*5.77+axis*.117,.045,.04,'c4855a',5)
        if j%2:
            box(p+axis*1.261+Z*1.996,.145,.457,.743,'594135',t)
            casement(p+axis*1.341+Z*2.045,axis,.382,.651,'ffcd81','533932','426060')
        else:
            box(p+axis*1.124+Z*3.454,.163,.329,.523,'594135',t)
            casement(p+axis*1.217+Z*3.49,axis,.298,.444,'baa277')
    for h,r in ((.22,1.551),(1.49,1.398),(3.12,1.225),(4.253,1.128)):
        spire(p+Z*h,r,r,.117,'8b6249',12)
    q=p-Y*1.537+Z*.205
    box(q+Y*.099,.748,.207,1.197,'604735')
    doorway(q-Y*.009,-Y,'aa7747','57352b',.521,1.017)
    awning(q+Z*1.197,-Y,.899,.154,'84452d')
    hub=p+P((0,-1.31,3.6))
    spindles.append(hub)
    # The spindle rotates in the front plane. Bring the sails clear of the door and slope.
    hub=hub-Y*.512
    branch(hub+Y*.83,hub-Y*.159,.165,.145,'4d3933',10)
    branch(hub-Y*.153,hub-Y*.212,.123,.114,'d39a52',10)
    group='Rotor0 | Mill sails'
    for i in range(4):
        a=pi*i/2+.617
        d=P((cos(a),0,sin(a)))
        tangent=d.cross(P((0,1,0)))
        branch(hub,hub+d*2.486,.104,.056,'5b4438')
        quad(hub+d*.516,hub+d*2.431,hub+d*2.431+tangent*.511,hub+d*.61+tangent*.327,'ffedc5')
        for j in range(7):
            t=.623+j*.291
            branch(hub+d*t,hub+d*t+tangent*(.34+j*.028),.023,.02,'735443',4)
    group='34b | Mill Vale • fields'
    for i in range(5):
        q=point(-16.4+i*.36,24.63+i*1.14)
        for j in range(12):
            t=q+X*(j*.301)
            t.z=height(t.x,t.y)-.18
            high=roll(.49,.89)
            for head in range(8):
                axis=direction(head*2.4+j)
                origin=t+axis*(.034+.016*head)
                top=origin+axis*.054+Z*high*(.927+.105*sin(head*1.72))
                face(origin-X*.019,origin+X*.019,top,'a38d38')
                face(top-Z*.121-X*.044,top-Z*.121+X*.044,top+Z*.102,'f4c965' if head%2 else 'd7a344')
                face(top-Z*.136-Y*.045,top-Z*.136+Y*.045,top+Z*.095,'e4c256')
                face(origin,origin+Z*high*.605,origin+axis*.173+Z*high*.61,'999642')
    cottage(point(-22.2,27.8),1.165,.321,'85513b','inn')
    cottage(point(-18.91,24.11),.982,-.126,'5b5f75','granary')

    group='35 | Neon City • Signal Bluffs'
    p=point(*outposts[5])
    block(p,1.39)
    for i in range(4):
        a=direction(pi*i/2+.41);b=direction(pi*(i+1)/2+.41)
        branch(p+a*1.45-Z*.75,p+a*.22+Z*7.411,.131,.065,'bd553b')
        for j in range(7):
            u=p+a*(1.34-.139*j)+Z*j
            v=p+b*(1.19-.139*j)+Z*(j+1)
            branch(u,v,.043,.044,'ebb272',4)
            branch(u,p+b*(1.34-.139*j)+Z*j,.068,.061,'cc6641',4)
    spire(p+Z*6.339,.86,.85,.52,'c2e7ec')
    spire(p+Z*7.28,.21,.128,1.39,'fb6c88')
    for n in range(3):
        group='35b | Signal Bluffs • mast'
        q=point(-24.41+1.36*n,17.194+2.1*n)
        spire(q-Z*.56,.271,.169,5.204,'a5c4ce')
        block(q,.37)
        hub=q+P((0,-.276,4.603))
        spindles.append(hub)
        group='Rotor'+str(n+1)+' | Turbine'
        for i in range(3):
            a=.38+n*.84+i*TAU/3
            d=P((cos(a),0,sin(a)))
            v=d.cross(P((0,1,0)))
            face(hub-v*.066,hub+v*.32+d*.832,hub+d*2.477,'e6f8f5')
            face(hub-v*.066,hub+d*2.477,hub-v*.12+d*.924,'769393')
    group='36 | Galehorn • Standing Stones'
    p=point(*outposts[6])
    for i in range(12):
        a=TAU*i/12
        q=p+direction(a)*2.82
        h=roll(1.46,3.14)
        spire(q-Z*1.33,.538,.416,h+1.35,pick(['6d7774','7b786e','869085']),5,a)
        block(q,.56)
        if i%3:
            r=p+direction(a+.2618)*2.739
            box(r+Z*h,1.92,.862,.497,'7b7968',a+1.8326)
            lichen(r+Z*(h+.507),a+1.8326,i)
    spire(p-Z*.32,.829,.73,.714,'677a74',8)
    spire(p+Z*.396,.66,.015,2.13,'61e2c1',6)
    block(p,.846)
    for i in range(31):
        q=point(roll(-31,-21),roll(-31,-19))
        if bank(q.x,q.y)>.86 and road(q.x,q.y)>1.17:
            boulder(q,roll(.11,.493),pick(['8f847e','828573','706c66']))

def surface(by):
    points=[v for tris in by for a,b,c,_ in tris for v in (a,b,c)]
    return BVHTree.FromPolygons(points,[(i,i+1,i+2) for i in range(0,len(points),3)],all_triangles=True)

def on_ground(p,mesh=None):
    # Follow the actual facets under the painted trail, including the stepped slopes.
    base=ground if mesh is None else mesh
    return base.ray_cast(P((p.x,p.y,10)),-Z,14)[0]

def inlay(p,u,outline,col):
    v=Z.cross(u)
    top=on_ground(p+sum((u*x+v*y for x,y in outline),P((0,0,0)))/len(outline))
    edge=[on_ground(p+u*x+v*y) for x,y in outline]
    if top is None or any(q is None or abs(q.z-top.z)>.34 for q in edge): return
    top+=Z*.028
    edge=[q+Z*.019 for q in edge]
    for i,q in enumerate(edge):
        face(top,edge[i-1],q,col)

def tracks(p,u,animal):
    v=Z.cross(u)
    if animal=='dragon':
        inlay(p,u,[(-.17,-.09),(.02,-.17),(.13,-.08),(.13,.08),(.02,.17),(-.17,.09)],'543a31')
        for s in (-1,0,1):
            foot=p+u*(.192-.049*abs(s))+v*.144*s
            inlay(foot,(u+v*.55*s).normalized(),[(-.058,0),(0,-.06),(.175,0),(0,.06)],'553331')
    elif animal=='fox':
        inlay(p,u,[(-.068,-.06),(.033,-.061),(.064,0),(.033,.061),(-.068,.06)],'714c38')
        for s in (-1.5,-.5,.5,1.5):
            foot=p+u*(.132-.045*abs(s))+v*.058*s
            inlay(foot,u,[(-.03,0),(0,-.026),(.042,0),(0,.026)],'6c4730')
    else:
        inlay(p,u,[(-.09,-.045),(-.036,-.045),(-.036,.045),(-.09,.045)],'6c4934')
        inlay(p,u,[(-.013,-.04),(.078,-.053),(.11,0),(.078,.053),(-.013,.04)],'744936')

def trails():
    global group
    group='37 | Crown • broken mosaic'
    # Leave a gap in the paving where each road reaches the steps.
    for j in range(48):
        u=direction(j*TAU/48)
        p=u*2.947
        if road(p.x,p.y)<.48 or abs(p.x-river(p.y))<1.14: continue
        col=['968365','ae976e','908772','baa073'][j%4]
        inlay(p,u,[(-.212,-.16),(.192,-.187),(.251,-.09),(.213,.18),(-.212,.158)],col)
        if j%3:
            inlay(u*3.36,u,[(-.1,-.19),(.091,-.201),(.104,.173),(-.094,.194)],'62716c')

    group='37b | Trails • local paving and travellers’ tracks'
    for i,(x,y) in enumerate(centers+outposts):
        k=i%7
        length=hypot(x,y)
        def path(d):
            t=d/length
            bend=.75*sin(t*TAU)*sin(t*pi)*cos(.16*x+.37*y)
            return P((x*t+bend,y*t-.8*bend,0))
        stone=['765950','989361','dcaf70','80858b','b8824b','687689','908e78'][k]
        start=3.8 if i<7 else 20.9
        end=length-([3.97,2.8,3.2,3.19,2.76,2.67,1.86][k] if i<7 else 2.64)
        for j in range(int((end-start)/.418)):
            d=start+.418*j
            p=path(d)
            if bank(p.x,p.y)<1.3 or water(p.x,p.y) or abs(p.x-river(p.y))<2.26: continue
            u=(path(d+.02)-path(d-.02)).normalized()
            v=Z.cross(u)
            side=1 if j%2 else -1
            if k==0 and (i==0 or d>24):
                if j%3==1: tracks(p+v*(.122*side+.066),u,'dragon')
                if j%3!=1: tracks(p-v*(.306+side*.04),-u,'boot')
                continue
            if (j+2*k)%7 in (1,2) or k in (1,4,6) and j%3==0: continue
            for s in (-1,1):
                if s==side and (j%5==1 or k in (1,4,6)): continue
                shade=tint(stone,1+.124*cos(j*2.17+s*3.41))
                q=p+v*(s*.202+.048*sin(1.38*j))
                if k==5:
                    inlay(q,u,[(-.192,-.181),(.191,-.181),(.191,.181),(-.192,.181)],shade)
                    if s<0: inlay(q-v*.245,u,[(-.19,-.04),(.19,-.04),(.19,.04),(-.19,.04)],'81bbb9')
                else:
                    inlay(q,u,[(-.164,-.107),(-.061,-.183),(.166,-.17),(.142,.14),(.04,.18),(-.176,.145)],shade)
    for i in range(4):
        p=P((27-.6*i,-20.4-i*1.38,0))
        u=P((.4,.917,0))
        for j in (-1,0,1):
            tracks(p+u*.381*j+Z.cross(u)*(.075 if j==0 else -.075),u,'fox')

def ledge(p,u,r,h,stone,cap):
    # Long split stones stand in the current or lie in seams on the hillside.
    v=Z.cross(u)
    rim=[u*x+v*y for x,y in [(-.96,-.21),(-.24,-.61),(.87,-.42),(.93,.19),(.07,.58),(-.83,.47)]]
    low=[p+d*r-Z*max(.27,h) for d in rim]
    top=[p+d*r*(.82+.07*cos(4*j))+Z*h*(1+.12*sin(j*1.54)) for j,d in enumerate(rim)]
    for j,q in enumerate(top):
        quad(low[j-1],low[j],q,top[j-1],stone)
        face(top[j-1],q,p+Z*(h*1.17),cap)

def riverbanks():
    global group
    group='38 | River • shale shelves and rushes'
    for side in (-1,1):
        for j in range(93):
            y=-38.4+.733*j+.25*side
            x=river(y)+side*(.826+.103*sin(2.87*y))
            if bank(x,y)<.61 or lake(x,y)<1.1 or min(abs(y-c) for c in crossings)<1.13: continue
            if cos(1.87*y+.26*side)+sin(y*.71)<-.69: continue
            u=P((river(y+.5)-river(y-.5),1,0)).normalized()
            p=P((x,y,-.289))
            col='83906a' if y<14 else '9aa6a1'
            ledge(p,u,.43+.105*sin(y*4),.34+.135*cos(y*5),'52564d',col)
            ledge(p-X*.184*side+u*.25,u,.214,.185,'415055','777d69')
            if j%3==2 or y>19: continue
            for n in range(7):
                q=p+u*.19*cos(n*2.41)+X*side*.045
                d=direction(n*2.15+j)
                v=d.cross(Z)*.042
                tip=q+Z*(.66+.173*sin(n*2.84))+d*.19
                face(q-v,q+v,tip,'90a357' if n%2 else '677f47')

    group='38b | River • timber bridge frames'
    for y in crossings:
        for side in (-1,1):
            p=P((river(y),y+side*.967,.51))
            def rail(t):
                return p+X*t+Z*(.253*cos(.796*t))
            for n in range(-4,4):
                a,b=rail(n*.49),rail((n+1)*.49)
                quad(a,b,b-Z*.169,a-Z*.169,'64432c')
                quad(a+Z*.068,b+Z*.068,b+Z*.032,a+Z*.032,'d2a267')
            for n in (-1,1):
                q=rail(n*1.96)-Y*side*.057
                spire(q+Z*.425,.118,.118,.068,'493938',6)
                branch(q-Z*.19,rail(n*.74)-Z*.083,.072,.066,'5e3927',4)

def rosette(p,s,a,dry):
    green='729379' if dry else '4b8941'
    light='b0bb68' if dry else '92bb49'
    for j in range(8):
        d=direction(a+2.4*j)
        v=Z.cross(d)*s*(.093 if dry else .144)
        knee=p+s*(d*(.256-.015*j)+Z*(.21+.023*j))
        tip=p+s*(d*(.58-.052*j)+Z*((.16 if dry else .027)+.062*j))
        fold=knee+Z*.092*s
        for side in (-1,1):
            edge=knee+v*side
            if side<0:
                face(p,edge,fold,green)
                face(fold,edge,tip,light)
            else:
                face(p,fold,edge,'45674a')
                face(fold,tip,edge,green)
    if sin(a)>.19:
        q=p+Z*.41*s
        branch(p,q,.032*s,.018*s,green,4)
        spire(q,.089*s,.024*s,.184*s,'ef8743' if dry else 'ed6650',5)

def sunflower(p,s,a):
    axis=direction(a)
    normal=(axis+Z*.92).normalized()
    u=Z.cross(normal).normalized()
    v=normal.cross(u)
    q=p+(axis*.082+Z*.531)*s
    face(p-u*.025,p+u*.025,q,'657030')
    for side in (-1,1):
        t=p.lerp(q,.6)
        face(t,t+axis*.165*s,t+u*.283*side*s+Z*.074*s,'879440')
    def ray(j):
        return u*cos(j*pi/4)+v*sin(j*pi/4)
    for j in range(8):
        left=q+ray(j)*s*.073
        right=q+ray(j+1)*s*.073
        tip=q+ray(j+.5)*s*.212-normal*s*.026
        face(q+normal*s*.037,left,right,'643b2f')
        face(left,tip,right,'ffcd42' if j%2 else 'f1ac2e')

def uplands():
    global group
    # A separate seed and low plants keep the trees and every saved route in place.
    herbs=random.Random(8031)
    cluster=herbs.uniform
    for i in range(2020):
        x,y=cluster(-42,42),cluster(-42,42)
        if bank(x,y)<.9 or water(x,y) or abs(x-river(y))<1.51 or hypot(x,y)<4.15: continue
        k=region(x,y)
        distance=road(x,y)
        if distance<.83 or distance>2.84: continue
        if any(hypot(a-x,b-y)<r+.22 for a,b,r in obstacles): continue
        # Keep the same planting draws beyond the new street.
        mesh=original_quay if -21.5<x<-10.5 and -5.2<y<3.7 else ground
        p=on_ground(P((x,y,0)),mesh)
        if p is None: continue
        rim=[on_ground(q,mesh) for q in ring(p,.5,8)]
        if any(q is None or abs(q.z-p.z)>.37 for q in rim): continue
        if mesh is original_quay: p=on_ground(p)
        a=cluster(0,TAU)
        u=direction(a)
        s=cluster(.71,1.13)
        if k==0:
            group='39 | Ember Peak • cooling basalt'
            ledge(p,u,.51*s,.19*s,'493436','61484a')
            ledge(p+Z.cross(u)*.215,u,.34*s,.263*s,'443334','895441')
        elif k in (1,2):
            group='04c | Wild Grove • ginger' if k==1 else '04d | Sun Ruins • aloes'
            rosette(p-Z*.051,s,a,k==2)
        elif k==3:
            group='39b | Night Hollow • frost heave'
            ledge(p,u,.593*s,.174*s,'677c8a','bdcfda')
            ledge(p+Z.cross(u)*.152,u,.372*s,.252*s,'7ca0ae','edf4ef')
        elif k==4:
            group='04e | Fairground • sunflowers'
            sunflower(p-Z*.041,s,4.52+.52*cos(a))
        elif k==5:
            group='39c | Signal Bluffs • slate'
            u=direction(-.38+.23*cos(a))
            ledge(p,u,.49*s,.178*s,'4e505a','7c868b')
        else:
            group='04f | Galehorn • sea lavender'
            for j in range(8):
                v=direction(2.41*j+a)
                t=p+v*.14-Z*.052
                tip=t+v*.19*s+Z*s*(.245+.082*sin(j*3.61))
                face(t-X*.052,t+X*.052,tip,'768957')
                face(tip-X*.065,tip+X*.065,tip+Z*.158*s,'b795cf' if j%2 else '8b698e')

    group='04g | Mill Vale • sunflower rows'
    for i in range(3):
        for j in range(9):
            p=P((-17.35+.333*j+.066*i,23.51+.377*i,0))
            if road(p.x,p.y)>.64: sunflower(on_ground(p)-Z*.036,1.12+.17*sin(i+j*5),4.35+.28*cos(j))

def lantern(p,s):
    # Suspend the paper shade from its top. Only the centre catches the night light.
    branch(p,p-Z*.18*s,.018*s,.021*s,'453330',4)
    for h,r,t,d,col in [(.26,.145,.054,.094,'cd6531'),(.46,.147,.145,.2,'ffe09b'),
                        (.55,.055,.147,.09,'b74929'),(.62,.046,.046,.071,'6f432b')]:
        spire(p-Z*h*s,r*s,t*s,d*s,col,8,pi/8)

def ember():
    global group
    group='05b | Ember Peak • fractured rim'
    peak=surface([groups['05 | Ember Peak']])
    x,y=centers[0]
    def crust(a,r):
        p=P((x,y,10))+direction(a)*r
        return peak.ray_cast(p,-Z,14)[0]
    # Each small rivulet starts in one of the five existing flows.
    for j in (7,16,29,34,47):
        for side in (-1,1):
            previous=None
            for i in range(13):
                t=i/12
                a=(j-.5)*TAU/55+side*t*(.28+.042*sin(j+i*1.3))
                r=1.46+.996*t+.15*side
                w=.036-.027*t
                left,right=crust(a-w,r),crust(a+w,r)
                if left is None or right is None: break
                a,b=left+Z*.032,right+Z*.032
                if previous and abs(previous[0].z-a.z)<.49:
                    quad(previous[0],a,b,previous[1],'e96924')
                previous=(a,b)
    for j in range(23):
        a=j*TAU/23
        p=crust(a,1.22+.098*sin(j*1.14))
        if p is not None:
            ledge(p,direction(a+1.57),.144+.052*sin(j),.087+.05*cos(2*j),'493732','795142')

    group='29b | Cinder Steps • rafts of black crust'
    p=point(*outposts[0])+Z*.64
    for j in range(19):
        u=direction(2.4*j)
        q=p+u*(.64+.85*abs(cos(1.26*j)))
        ledge(q,u,.186+.137*abs(cos(j)),.051+.024*sin(j*1.61),'8e422b','3a3031')

def ember_step(x,y):
    # A short flight of steps, shared by the basalt treads and the walking grid.
    if y>-19.56:return 0
    d=max(abs(x-1)-1.52,-20.42-y)
    if d<0:return 1.84
    if d<.25:return 1.716
    if d<.50:return 1.592
    if d<.75:return 1.468
    return 0

def scale_shrine():
    global group
    # Dress the outcrop after planting. Keep the separate rock and forest
    # random streams identical everywhere else on the island.
    for name,tris in groups.items():
        if 'Ember Peak' not in name and not name.startswith(('04 |','04b |')):continue
        for a,b,c,_ in tris:
            for p in (a,b,c):
                h=ember_step(p.x,p.y)
                if h:p.z=min(p.z,h-.145)
    group='66 | Ember Peak • dressed basalt'
    for j in range(3,-1,-1):
        y=-20.415-.25*j
        h=ember_step(1,y)
        width=3.04+.50*j
        size=.25 if j else .855
        box(P((1,y+size/2,h-.75)),width,size,.731,'3a3440')
        n=6+j
        for k in range(n):
            centre=P((1+((k+.5)/n-.5)*width,y+size/2,h))
            slab=['574b47','66554d','706055','584e4e'][(j*3+k)%4]
            def rim(inset):
                a=X*(width/n*.5-inset);b=Y*(size*.5-inset)
                return [centre-a-b,centre+a-b,centre+a+b,centre-a+b]
            outline=rim(.016)
            quad(*outline,slab)
            edge=[pt-Z*.021 for pt in rim(.003)]
            for i in range(4):
                quad(edge[i-1],edge[i],outline[i],outline[i-1],tint(slab,1.17))
            box(centre-Y*(size/2+.003)-Z*.042,width/n-.02,.017,.016,'cc924e')
        for side in (-1,1):
            stud=P((1+side*(width/2-.12),y+.117,h))
            box(stud,.125,.125,.006,'352b34',pi/4)
            box(stud+Z*.006,.082,.082,.005,'d6a262',pi/4)

    # Inlay a compass in the top tread. Its longest points lead up to the scale.
    p=P((1,-19.988,1.846))
    for i in range(8):
        u=direction(i*pi/4); v=Z.cross(u)
        tip=p+u*(.324 if i%2==0 else .196)
        a,b=p+u*.089-v*.049,p+u*.089+v*.049
        face(p,a,tip,'eab363')
        face(p,tip,b,'b57238')
        if i%2: box(p+u*.25-Z*.006,.029,.029,.009,'f4c674',pi/4)

    # Two tapered iron posts carry a dragon scale. The lower frame is clear
    # of both heads when the traveler and a rival stand on the upper tread.
    group='67 | Ember Peak • votive scale'
    base=P((1,-19.51,1.84))
    for side in (-1,1):
        p=base+X*1.247*side
        spire(p-Z*.38,.234,.173,.63,'4d4552',6,pi/6)
        spire(p+Z*.24,.144,.092,1.24,'532e30',8)
        for z,r in [(.23,.187),(.32,.14),(1.19,.11),(1.44,.125)]:
            spire(p+Z*z,r,r,.044,'d7a453',8,pi/8)
        spire(p+Z*1.48,.117,0,.221,'fac374',6)
        beam=p+Z*1.316
        branch(beam,beam-Y*.273,.038,.036,'432c32')
        lantern(beam-Y*.235,.68)
    def rope(t):
        return base+P((2.49*t-1.245,-.02,1.313-.218*sin(pi*t)))
    for i in range(24):
        branch(rope(i/24),rope((i+1)/24),.026,.026,'cc9154' if i%2 else '916239',5)
    for i in (4,7,17,20):
        p=rope(i/24)
        q=p-Z*.138+X*.036-Y*.041
        quad(p-X*.037,p+X*.037,q+X*.041,q-X*.034,'fceac6')
        face(q-X*.034,q+X*.041,q-Z*.113-X*.033,'e55035')
    centre=rope(.5)-Z*.191
    for span,offset,col in [(.188,.034,'ffbf5c'),(.149,.058,'ae271a')]:
        rim=[centre+span*(X*x+Z*z)-Y*offset for x,z in
             [(0,1),(.73,.49),(.56,-.28),(0,-1.18),(-.56,-.28),(-.73,.49)]]
        for i,pt in enumerate(rim):
            face(pt,rim[i-1],centre-Y*(offset+.056),col if i%2 else tint(col,.81))
    branch(centre-Y*.115-Z*.138,centre-Y*.115+Z*.126,.009,.009,'ffe09b',4)

def forest():
    global group
    group='04h | Wild Grove • flowering canopy'
    p=point(*centers[1])
    crown=surface([groups['06 | Wild Grove']])
    for j in range(118):
        a=j*2.39996
        start=p+direction(a)*(.297*sqrt(j))+Z*11
        q=crown.ray_cast(start,-Z,12)[0]
        if q is None or q.z<p.z+3.41: continue
        for side in (-1,0,1):
            u=direction(a+.84*side)
            v=Z.cross(u)*.138
            m=q+u*.241+Z*.187
            tip=q+u*.527+Z*(.105+.14*sin(a*3.7))
            face(q,m-v,tip,'80a343')
            face(q,tip,m+v,'567e32')
        if j%4==0:
            bud=q+Z*.19
            for n in range(5):
                u=direction(n*TAU/5+a)*.154
                face(q,bud+u,bud+Z.cross(u)*.77,'f2ae65' if j%3 else 'f6d492')

    group='40 | Lantern Shrine • lights beneath the eaves'
    p=point(*outposts[1])
    for j in (1,2,3):
        edge=p+Z*(1.495*j+1.586)
        r=(1.77-.25*j)*1.35
        for q in ring(edge,r,4,pi/4):
            mount=edge.lerp(q,min(1,1.58/r))
            if r>1.58: branch(q,mount,.035,.03,'8c4f36',4)
            lantern(mount,1.01-.142*j)
    for i in range(4):
        q=point(27-.6*i,-20.4-i*1.38)
        for side in (-1,1):
            lantern(q+X*1.37*side-Y*.13+Z*2.65,.686)

def desert():
    global group
    group='41 | Sun Ruins • tiled cupola'
    p=point(*centers[2])
    # A narrow treasury leaves daylight between the columns, with a door facing the steps.
    hall=p+Z*.658
    spire(hall,1.044,1.044,3.102,'d89b5f',8,pi/8)
    for level,r in ((.107,1.131),(1.228,1.108),(2.728,1.114)):
        spire(hall+Z*level,r,r,.107,'efc98c',8,pi/8)
    for j in range(8):
        out=direction(j*pi/4)
        u=Z.cross(out)
        front=hall+out*.974
        if j==6:
            box(front+Z*.217,.841,.137,1.088,'c4874f')
            doorway(front+out*.074+Z*.238,out,'327676','71412e',.53,1.024)
            for k in range(2):
                box(front+out*(.238-k*.115),.849,.121,.105+k*.113,'ffe2ac')
        else:
            panel(front+Z*.338,out,.193,.712,'96552f')
        casement(front+Z*1.715,out,.301,.731,'31746d','915427')
        for side in (-1,1):
            q=front+u*.343*side
            box(q+Z*1.315,.089,.052,1.534,'f1d097',j*pi/4)
        out=direction((j+.5)*pi/4)
        u=Z.cross(out)
        soffit=p+out*2.453+Z*3.762
        for k in (0,1,6,7):
            q=soffit+u*(k-3.5)*.232
            panel(q+out*.021+Z*.063,out,.184,.193,'9d6336' if k%4 else '32736d')
    for i in range(8):
        u,v=direction(i*pi/4),direction((i+1)*pi/4)
        def tile(t,h):
            return p+u.lerp(v,t)*(2.32*(1-h))+Z*(4.157+1.48*h)
        for row in range(5):
            for j in range(6):
                t=(j+.029)/6
                h=row*.157
                col=['27847f','319288','3ea895','469d97'][(i+row*2+j*3)%4]
                if row==0: col='deae5b' if j in (1,4) else '1e6b69'
                quad(tile(t,h),tile(t+.155,h),tile(t+.155,h+.143),tile(t,h+.143),col)
    spire(p+Z*5.392,.395,.341,.116,'a56931',12)
    spire(p+Z*5.505,.448,.435,.079,'efbe56',12)

    group='42 | Amber Gorge • dry stone channel'
    p=point(*outposts[2])+Z*.55
    for j in range(6):
        q=p+X*(j-3)*2.39
        for h in (-1.47,-.39,.69,1.77):
            box(q+Z*h,.613,.985,.082,'996741')
        if j==5: continue
        box(q+X*1.195+Z*3.826,2.383,.72,.045,'a3714c')
        for s in (-1,1):
            for i in range(5):
                e=q+X*(.239+i*.478)+Y*.446*s+Z*3.826
                if (i+2*j+3*s)%11==2: continue
                box(e,.462,.184,.215+.039*sin(i+3*j),'efc383' if i%3 else 'ca9b5e')
            # Flared keystone and a dark recess inside the cornice.
            e=q+X*1.195+Y*.494*s+Z*3.022
            quad(e-X*.113,e+X*.113,e+X*.187+Z*.506,e-X*.187+Z*.506,'f2cb8b')
            box(q+X*1.195+Y*.496*s+Z*3.58,2.387,.085,.076,'8c5436')

def highlands():
    global group
    group='43 | Night Hollow • gatehouse'
    p=point(*centers[3])
    spire(p-Z*2.36,3.16,3.14,1.61,'463d50',9)
    a=-pi/1.8
    out=direction(a)
    u=Z.cross(out)
    front=p+out*3.01-Z*1.603
    box(front-out*.391,1.597,.769,2.141,'686074',a+pi/2)
    box(front+Z*2.11-out*.36,1.679,.771,.136,'afa196',a+pi/2)
    for i in (-1,0,1):
        box(front+Z*2.236-out*.27+u*.595*i,.298,.489,.286,'7d7789',a+pi/2)
    spring=front+Z*1.064
    quad(front-u*.46,front+u*.46,spring+u*.46,spring-u*.46,'252337')
    for side in (-1,1):
        leaf=front+u*side*.23+out*.029
        for plank in range(4):
            panel(leaf+u*(plank-1.5)*.108,out,.101,1.051,'815335' if plank%2 else '946443')
        for z in (.149,.765):
            panel(leaf+out*.012+Z*z,out,.443,.064,'4c3d3b')
            for end in (-1,1):
                panel(leaf+out*.021+u*end*.152+Z*(z+.012),out,.038,.038,'c29358')
        box(leaf-u*side*.161+out*.027+Z*.451,.061,.051,.092,'ce9d5b',a+pi/2)
    for j in range(11):
        t=j*pi/11
        b=u*cos(t)+Z*sin(t)
        c=u*cos(t+pi/11)+Z*sin(t+pi/11)
        face(spring,spring+b*.46,spring+c*.46,'252337')
        quad(spring+b*.46,spring+b*.638,spring+c*.638,spring+c*.46,'b4a598' if j%2 else '958786')
    for j in range(-3,4):
        v=u*j*.113
        apex=spring+Z*sqrt(.46**2-v.length**2)
        branch(spring+v+out*.012,apex+v+out*.012,.028,.022,'936341',4)
    for s in (-1,1):
        q=front+u*.549*s
        box(q-out*.067,.165,.181,1.064,'a4968e',a+pi/2)
        towerfoot=p+out*2.42+u*s*1.08
        spire(towerfoot-Z*1.844,.375,.32,2.97,'736c7c',8)
        spire(towerfoot+Z*1.104,.411,.396,.19,'c3ad8b',8)
        spire(towerfoot+Z*1.294,.491,0,.744,'323950',8)
        lantern(towerfoot+out*.392+Z*1.142,.891)

    group='44 | Frostwatch • telescope lens'
    p=point(*outposts[3])
    pivot=p+Z*3.5
    end=p+P((1.4,-1.37,5.591))
    barrel=end-pivot
    axis=barrel.normalized()
    u=Z.cross(axis).normalized()
    v=axis.cross(u)
    for t,r in ((.452,.517),(.82,.566),(1.084,.658)):
        q=pivot+barrel*t
        branch(q,q+axis*.077,r,r,'82542e',12)
    q=end+barrel*.151
    def lens(t,r):
        return q+(u*cos(t)+v*sin(t))*r
    for j in range(16):
        a,b=j*pi/8,(j+1)*pi/8
        quad(lens(a,.51),lens(a,.612),lens(b,.612),lens(b,.51),'e3b363')
        face(q+axis*.123,lens(a,.519),lens(b,.519),'78c4cc' if j in (4,5,6) else '284c68')

def cataracts():
    global group
    # The two streams come over different ledges. Continue each ribbon back to its source.
    for j in (-1,1):
        p=P((13+j*.56,-.633,2.83+.25*j))
        group='45 | Wild Grove • moss banks'
        spire(p-Z*(p.z-.14),.853,.664,p.z-.37,'435444',7,.32*j)
        ledge(p-Z*.452,X,.87,.234,'484d39','757942')
        for i in range(6):
            q=p+X*(.11*(i-2.5))-Y*.507+Z*(.18*cos(i*.8))
            t=q+Y*.46+Z*.063
            group='Water | Spring mouths'
            quad(q,q+X*.109,t+X*.109,t,'7eb9b8' if i%2 else 'aae1ce')
            group='45 | Wild Grove • moss banks'
            quad(q-X*.003,t-X*.003,t-X*.003-Z*.53,q-X*.003-Z*.53,'485645')
            quad(q,q-Z*.53,q+X*.11-Z*.53,q+X*.11,'3a564e')
        group='Water | White water'
        q=P((p.x+.055,-2.62,.377))
        for i in range(2):
            for n in range(14):
                if (n+4*i)%5==0: continue
                a=pi*(1+n/14)
                r=.397+.28*i+.034*sin(n*4)
                u,v=direction(a),direction(a+pi/14)
                quad(q+u*r,q+u*(r+.056),q+v*(r+.067),q+v*r,'9cd8cc')

    group='04i | Wild Grove • hanging fern beds'
    shelf=surface([groups['15 | Wild Grove • twin cataracts']])
    for n in range(34):
        x=9.37+.218*n
        if 12<x<14.12: continue
        for j in range(13):
            p=shelf.ray_cast(P((x,-3.4,3.78-.18*j)),Y,3.66)[0]
            if p is None: continue
            for i in range(4):
                v=direction(-.92-1.12*i+.71*sin(n*4.13))
                q=p+v*.28+Z*.126
                tip=q+v*.221-Z*.316
                face(p,tip,q+Z.cross(v)*.123,'9da941')
                face(p,q-Z.cross(v)*.123,tip,'538040')
            break

def fair():
    global group
    group='46 | Fairground • scalloped silk and ticket booth'
    p=point(*centers[4])
    edge=ring(p+Z*1.847,2.51,16)
    for i,b in enumerate(edge):
        a=edge[i-1]
        col='cc374b' if i%2 else 'e9bd73'
        for j in range(6):
            def silk(t):
                return a.lerp(b,t)-Z*(.09+.217*sin(pi*t))
            q,r=silk(j/6),silk((j+1)/6)
            quad(a.lerp(b,j/6),a.lerp(b,(j+1)/6),r,q,col)
            quad(q,r,r-Z*.041,q-Z*.041,'e6a446')
    # The cloth gathers on either side of the dark entrance.
    q=p-Y*2.272-Z*.352
    quad(q-X*.75,q+X*.75,q+X*.75+Z*1.83,q-X*.75+Z*1.83,'542733')
    for side in (-1,1):
        knot=q+X*side*.64+Z*.68-Y*.066
        for i in range(6):
            col='bc3d46' if i%2 else 'eb6260'
            t=q+X*side*.138*i+Z*1.848
            face(knot,t,t+X*side*.138,col)
            t=q+X*side*(.351+.078*i)
            face(knot,t,t+X*side*.078,col)
        box(knot-Y*.012,.274,.079,.087,'e2a443')
        lantern(q+X*side*.964+Z*1.791,.866)
    box(q+Z*1.785,2.038,.214,.096,'7e4431')
    box(q-Z*.37,1.774,.323,.53,'9d5d3e')
    ticket=q+X*.53-Y*.14+Z*.518
    branch(ticket,q+X*.64+Z*.68-Y*.066,.011,.011,'80573e',4)
    box(ticket-Z*.254,.174,.018,.254,'f4d487',.18)
    # The box office faces the terrace, clear of the river crossing on the other side.
    out=direction(-3*pi/4)
    u=Z.cross(out)
    a=-pi/4
    office=p+out*2.234
    office.z=on_ground(office+out*.293).z+.032
    box(office-Z*.317,1.178,.246,1.538,'9f4b35',a)
    panel(office+out*.132+Z*.431,out,.989,.622,'523335')
    box(office+out*.193+Z*.375,1.235,.268,.079,'e4be77',a)
    awning(office+Z*1.311,out,1.315,.389,'d45155',True)
    for side in (-1,1):
        post=office+u*side*.553+out*.151
        spire(post,.063,.059,1.254,'ecb54c',6)
        for i in range(3):
            box(office+u*side*.347+Z*(.451+i*.031)+out*.198,.17,.11,.027,'f2d695',a)
    for i in range(5):
        q=office+out*.151+u*(i-2)*.195
        box(q+Z*.086,.162,.053,.216,'4b8e8d' if i%2 else 'dfa44e',a)
    group='47 | Mill Vale • grain and flour'
    for x,y,s,a in [(-22.2,27.8,1.165,.321),(-18.91,24.11,.982,-.126)]:
        u=direction(a)
        for side in (-1,1):
            for i in range(2):
                q=on_ground(point(x,y)+s*(u*side*(.304+.201*i)-Z.cross(u)*.753))-Z*.034
                h=(.343-.063*i)*s
                spire(q,.097*s,.124*s,h,'d6b779',7)
                spire(q+Z*h,.124*s,.054*s,.065,'ead099',7)
                spire(q+Z*(h+.061),.037,.065,.056,'886232',6)

def hull(p,u,length,width,paint,trim,deck,gangway=False):
    v=Z.cross(u)
    outline=[(-.93,-.55),(-.416,-.94),(.27,-1),(.738,-.604),(1,0),
             (.738,.604),(.27,1),(-.416,.94),(-.93,.55),(-1,0)]
    rim=[u*x*length+v*y*width for x,y in outline]
    for i,t in enumerate(rim):
        a,b=rim[i-1],t
        quad(p+a*.71-Z*1.09,p+b*.71-Z*1.09,p+b-Z*.157,p+a-Z*.157,paint)
        quad(p+a-Z*.157,p+b-Z*.157,p+b,p+a,trim)
        face(p,p+a,p+b,deck)
        branch(p+a,p+b,.048,.048,paint,4)
        branch(p+b,p+b+Z*.216,.026,.022,paint,4)
        if gangway and i==2:
            for end,t in ((a,.486),(b,.897)):
                rail=p+a.lerp(b,t)
                branch(rail,rail+Z*.216,.026,.022,paint,4)
                branch(p+end+Z*.216,rail+Z*.216,.024,.024,trim,4)
        else:
            branch(p+a+Z*.216,p+b+Z*.216,.024,.024,trim,4)

def galehorn():
    global group
    group='48 | Galehorn • keeper’s door and storm bands'
    p=point(*centers[6])
    for i in range(5):
        r=1.287-i*.15
        spire(p+Z*(.484+1.05*i),r,r,.069,'4a4a56' if i==4 else 'bc8765',12)
    q=p-Y*1.364-Z*.073
    box(q+Y*.078,.719,.198,1.128,'9e8670')
    doorway(q-Y*.028,-Y,'496879','283648',.488,.978,True)
    awning(q+Z*1.178,-Y,.924,.207,'354766')
    box(q-Y*.176-Z*.228,.748,.171,.132,'a59479')
    group='49 | Galehorn • the keeper’s cutter'
    # Keep the whole hull in the water at the end of the pier.
    p=P((-28.4,-14.65,.413))
    hull(p,X,2.715,1.037,'84432f','e1b67d','b99266')
    spire(p,.119,.067,3.87,'683d29')
    for side in (-1,1):
        for end in (-1,1):
            branch(p+Z*3.39,p+X*1.771*end+Y*.615*side,.026,.017,'382d31',4)
        def sail(s,t):
            width=2.262 if side>0 else 1.675
            h=3.018 if side>0 else 2.416
            billow=.409*sin(s*pi)*(1-t)
            return p+X*side*(.071+width*s*(1-t))-Y*billow+Z*(.584+t*h+.17*s*(1-t))
        for j in range(6):
            a,b=j/6,(j+1)/6
            for i in range(6):
                col=('f5ecce' if j%2 else 'fffae9') if side>0 else ('cf4a43' if j%2 else 'e96154')
                if i==5: face(sail(a,i/6),sail(b,i/6),sail(a,1),col)
                else: quad(sail(a,i/6),sail(b,i/6),sail(b,(i+1)/6),sail(a,(i+1)/6),col)
        branch(sail(0,0),sail(1,0),.061,.041,'6e422d',5)
    face(p+Z*3.873,p+Z*3.494,p+P((.963,0,3.756)),'cd4834')
    branch(p+X*2.71+Z*.174,P((-24.68,-14.08,.793))+direction(2.09)*.7,.036,.032,'604933',4)

def lichen(p,angle,seed):
    u=direction(angle)
    v=Z.cross(u)
    for side in (-1,1):
        def moss(j):
            edge=p+u*(.094*j+.413*sin(seed+side))+v*side*.437
            back=edge-v*side*(.216+.147*cos(2.4*j+seed))
            return edge,back,edge-Z*(.123+.079*sin(seed+j*1.41))
        for j in range(-5,5):
            a,b,c=moss(j)
            d,e,f=moss(j+1)
            cap='8d974f' if j%3 else '768956'
            if side>0: quad(a,b,e,d,cap)
            else: quad(d,e,b,a,cap)
            quad(a,c,f,d,'59683e')

def coast():
    global group
    group='50 | Standing Stones • weathered floor'
    p=point(*outposts[6])
    for j in range(24):
        if j in (2,5,6,13,17,18,21): continue
        u=direction(j*pi/12)
        q=p+u*1.46
        if bank(q.x,q.y)>1.2:
            inlay(q,u,[(-.34,-.134),(.24,-.21),(.34,-.035),(.32,.18),(-.33,.132)],'768475' if j%2 else '898771')
    for j in range(12):
        u=direction(j*pi/6)
        q=p+u*2.82
        q.z=height(q.x,q.y)
        ledge(q,Z.cross(u),.54,.27,'595950','818451')

    group='51 | Neon City • customs quay'
    p=point(*centers[5])
    spire(p-Z*.618,2.646,2.602,.83,'29384a',14,pi/14)
    spire(p+Z*.205,2.658,2.628,.113,'718faa',14,pi/14)
    for i in range(14):
        a=i*pi/7
        u=direction(a)
        q=p+u*2.572+Z*.068
        box(q,.047,.859,.071,'72c3cd' if i%2 else 'c888b7',a)
        for s in (-1,1):
            box(q+Z.cross(u)*.469*s-Z*.492,.087,.089,.615,'495d76',a)
    for j in range(9):
        q=P((-20.56,1.96+.56*j,.289))
        box(q,.465,.546,.061,'607588' if j%2 else '6e8492')
        if j%2==0:
            box(q-X*.135+Z*.051,.07,.462,.031,'efb14a')
    for i in range(8):
        q=P((-19.26-i*.177,3.96,.263+i*.008))
        box(q,.166,.87,.121,'8599a2' if i%2 else 'a0adaf')
    group='52 | Neon City • coastal ferry'
    p=P((-25.42,4.87,.324))
    a=.86
    u=direction(a)
    v=Z.cross(u)
    hull(p,u,3.052,1.138,'254661','e4904a','778e96',gangway=True)
    q=p+u*.432
    # One occupied wheelhouse with a deck-level hatch directly opposite the gangway.
    box(q,2.897,1.472,.566,'d6dfd6',a)
    box(q+Z*.554,2.934,1.509,.097,'df8939',a)
    box(q+Z*.634,2.87,1.433,.585,'305371',a)
    box(q+Z*1.204,3.041,1.588,.127,'e2e5d2',a)
    for s in (-1,1):
        out=v*s
        front=q+out*.724
        for x in (-1.122,-.687,.438,.92,1.269):
            panel(front+u*x+Z*.698,out,.251 if x>1 else .358,.426,'76b4c4')
            panel(front+u*x+out*.026+Z*.254,out,.193,.134,'285469')
        box(front-u*.168,.526,.094,1.107,'29445e',a)
        doorway(front-u*.168+out*.052+Z*.049,out,'557b87','1c344e',.42,.923,True)
        for j in (-1,0,1):
            panel(q+u*1.444*s+v*.442*j+Z*.681,u*s,.391,.467,'649aa6')
        box(q+u*1.451+out*.661+Z*1.335,.103,.112,.096,'fb6c88' if s>0 else '6ce9ec',a)
        railing(q-u*.356+v*.656*s+Z*1.332,out,1.715,'53647a')
        cargo=p-u*1.62+v*.356*s
        box(cargo,.983,.639,.639,'c46539' if s>0 else '6397a2',a)
        for j in range(6):
            box(cargo+u*((j-2.5)*.158)+Z*.637,.055,.623,.023,'d78548' if s>0 else '7da9ae',a)
    mast=q-u*.541+Z*1.328
    spire(mast,.174,.091,.886,'e0e6e4',8)
    spire(mast+Z*.877,.142,.147,.112,'fb6c88',8)
    box(mast+Z*.627,.16,.82,.143,'5b7796',a)
    box(P((-23.542,4.41,.247)),1.994,.374,.107,'909a9f')
    branch(p+u*3.052+Z*.171,P((-22.62,6.78,.404)),.035,.035,'45546a',4)

    group='53 | Signal Bluffs • receiving dish'
    p=point(*outposts[5])
    shelter=p-Z*.201
    box(shelter-Z*.603,1.436,1.413,1.936,'59697f')
    box(shelter+Z*1.323,1.549,1.537,.106,'b3b2a0')
    doorway(shelter-Y*.717,-Y,'486678','262f3f',.469,.972,True)
    awning(shelter-Y*.729+Z*1.207,-Y,.873,.232,'ce612d')
    for side in (-1,1):
        for j in range(5):
            q=shelter+X*.731*side+Z*(.614+j*.081)
            box(q,.074,.724,.053,'2a3d51')
    q=p+P((-.337,-.683,4.42))
    axis=P((-.39,-.84,.527)).normalized()
    u=Z.cross(axis).normalized()
    v=axis.cross(u)
    branch(q-axis*.722,q,.184,.125,'526477',7)
    def bowl(t,r):
        return q+(u*cos(t)+v*sin(t))*r+axis*(.527*r*r)
    for i in range(18):
        a,b=i*pi/9,(i+1)*pi/9
        face(q,bowl(a,.391),bowl(b,.391),'a9caca')
        quad(bowl(a,.391),bowl(a,.864),bowl(b,.864),bowl(b,.391),mix('a9c4ce','d9e2dc',.5+.39*cos(a-.81)))
        branch(bowl(a,.864),bowl(b,.864),.037,.037,'697e89',4)
    arm=bowl(-pi/2,.859)
    knee=arm+axis*.57
    feed=q+axis*.714-v*.14
    branch(arm,knee,.052,.047,'5c6a7c')
    branch(knee,feed,.047,.033,'6c7c81')
    branch(feed-axis*.081,feed+axis*.134,.088,.121,'da7840',6)

def market_street():
    global group
    # All the woodland draws have run, including the one tree displaced by the street.
    obstacles[:]=[(x,y,r) for x,y,r in obstacles if r>.4 or not on_street(x,y,.533)]
    for name in ('02 | Bridges and roads','04b | Reeds and scrub','04f | Galehorn • sea lavender',
                 '37b | Trails • local paving and travellers’ tracks',
                 '22b | Reeds • wildflowers and riparian grasses','39c | Signal Bluffs • slate'):
        if name not in groups: continue
        scrub=name.startswith(('04b','22b'))
        bridge=name.startswith('02 ')
        groups[name]=[tri for tri in groups[name] if not quay_paving(tri[0].x,tri[0].y,.161)
                      or (bridge and tri[0].x>-8.89 and abs(tri[0].y+4)<1.17)
                      or (scrub and tri[0].x>-12.73 and paving_weight(tri[0].x,tri[0].y)<.056)]

    group='01b | Neon City • market street'
    # Use the ground material so the traveler's shadow and selection ring cross the paving.
    def slab(x,y,w,d,z,col):
        p=STREET+P((x,y,z))
        u,v=X*(w/2),Y*(d/2)
        quad(p-u-v,p+u-v,p+u+v,p-u+v,col)
    # Alternating half bonds on a quiet basalt carriageway.
    for j in range(7):
        for i in range(9):
            left=(i-4-(j%2)*.5)*.743
            a,b=max(-2.967,left),min(2.967,left+.732)
            if b>a:
                c=tint('687584',.988+.046*sin(5.36*i+2.37*j))
                slab((a+b)/2,(j-3)*.344,b-a,.333,.009,c)
    for side in (-1,1):
        # Stone gutters, storm drains and two broad granite pavement courses.
        slab(0,side*1.263,5.936,.102,.011,'485463')
        for i in range(12):
            x=(i-5.5)*.495
            slab(x,side*1.376,.481,.119,.024,'cbc2a2' if i%3 else 'adab9b')
            for j in range(2):
                c=['8d8c82','9b9789','928f84','9d9786'][(i+j*2)%4]
                slab(x,side*(1.626+j*.368),.483,.358,.016,c)
            if i in (1,5,10):
                slab(x,side*1.262,.37,.095,.015,'243443')
                for k in range(6): slab(x+.055*(k-2.5),side*1.262,.021,.093,.019,'798589')
        # Worn ivory crossings at the two ends, leaving the middle free for the station.
        for k in range(7):
            slab(side*2.495,(k-3)*.308,.457,.148,.016,'d3ccb0' if k%3 else 'babaa6')
        for k in range(2):
            slab(side*(1.259+k*.739),0,.174,.036,.016,'d0a662')

    group='55 | Neon City • pier chandlery'
    # The quay shop stands out over the water. Its porch meets the west pavement.
    p=P((-19.981,1.981,STREET.z))
    for side in (-1,1):
        for end in (-1,1):
            q=p+X*.598*side+Y*.727*end
            spire(q-Z*1.689,.128,.109,1.632,'493e39',7)
            branch(q-Z*.263,q+Y*.82*(-end)-Z*1.04,.067,.067,'645346',5)
    box(p-Z*.184,1.504,1.924,.187,'514233')
    landing=p-Y*1.132
    for i in range(9):
        box(landing+X*(i-4)*.166-Z*.091,.159,.342,.094,'bb8550' if i%3 else '9b6a47')
    for side in (-1,1):
        post=landing-X*(.406+side*.268)-Y*.109
        spire(post-Z*1.68,.068,.062,2.108,'604538',7)
        spire(post+Z*.402,.081,.079,.062,'be9251',7)
    branch(landing-X*.674-Y*.109+Z*.376,landing-X*.138-Y*.109+Z*.376,.021,.021,'e2c89d',5)
    q=p-Y*.824
    box(p,1.411,1.648,1.352,'c08455')
    for side in (-1,1):
        box(q+X*.666*side,.099,.116,1.373,'644636')
        casement(p+X*.706*side+Z*.444,X*side,.624,.611,'80b1bc','304755','46686e')
    doorway(q-X*.306,-Y,'4d7778','343d48',.448,.956,True)
    casement(q+X*.307+Z*.452,-Y,.412,.523,'ffe09b')
    awning(q+Z*1.185,-Y,1.341,.234,'277276',True)
    box(q+X*.306-Y*.074+Z*.296,.534,.127,.066,'68472e')
    for i in range(4):
        box(q+X*(.128+i*.119)-Y*.079+Z*.356,.082,.057,.074,'a05e37')
    box(p+Z*1.327,1.549,1.74,.114,'714531')
    upper=p+Z*1.44
    box(upper,1.532,1.707,1.325,'ebd3a4')
    for side in (-1,1):
        casement(upper+X*.355*side-Y*.857+Z*.343,-Y,.434,.679,'8ba9a6','494643','397784')
        casement(upper+X*.766*side+Z*.362,X*side,.654,.624,'ffce92','494643','397784')
    box(upper-Y*.924+Z*.112,1.587,.345,.087,'775436')
    railing(upper-Y*1.066+Z*.196,-Y,1.504,'3a555e')
    tiled_roof(upper+Z*1.31,X,.767,.853,.744,'99513d')
    rail=upper+X*.617-Y*1.07+Z*.528
    branch(rail,rail+Y*.216,.036,.031,'765238',5)
    banner(rail,-Y,.299,.739,'247c78')

def market_approach():
    global group
    group='01c | Neon City • dock road and junction'
    # Cut the pavers along the actual bank facets. No change to the saved slopes.
    bank_faces=[]
    for a,b,c,_ in groups['01 | Terraces']:
        if -22<a.x<-8 and -4.61<a.y<4.31:
            bank_faces.append((min(a.x,b.x,c.x),max(a.x,b.x,c.x),min(a.y,b.y,c.y),
                               max(a.y,b.y,c.y),(a,b,c)))
    def clip(row,axis,value,sign):
        points=[]
        for i,v in enumerate(row):
            last=row[i-1]
            inside=(v[axis]-value)*sign>=0
            if inside!=((last[axis]-value)*sign>=0):
                points.append(last.lerp(v,(value-last[axis])/(v[axis]-last[axis])))
            if inside: points.append(v)
        return points
    def tile(x,y,width,depth,col,lift=.012):
        x0,x1=x-width/2,x+width/2
        y0,y1=y-depth/2,y+depth/2
        gap=Z*lift
        for left,right,bottom,top,tri in bank_faces:
            if right<=x0 or left>=x1 or top<=y0 or bottom>=y1: continue
            row=clip(clip(tri,0,x0,1),0,x1,-1)
            row=clip(clip(row,1,y0,1),1,y1,-1)
            for j in range(2,len(row)):
                a,b,c=row[0],row[j-1],row[j]
                if (b-a).cross(c-a).z>.000001:
                    face(a+gap,b+gap,c+gap,col)

    # The wide slabs stop on the level, before the path rolls into the valley.
    slate='657384'
    kerb='c2b698'
    for west in (True,False):
        road_end=-19.22 if west else -13.28
        step=-.521 if west else .332
        for i in range(4 if west else 1):
            x=road_end+step*(i+.5)
            for j in range(7):
                if west and i>1 and j==6: continue
                if west and i==3 and j in (0,5): continue
                tile(x,-.75+(j-3)*.344,abs(step)-.011,.334,tint(slate,.94+.083*abs(sin(i+2*j))))
            for side in (-1,1):
                if west and side==1: continue
                if west and i==3: continue
                tile(x,-.75+side*1.375,abs(step)-.013,.125,kerb,.023)
                for j in range(2):
                    tile(x,-.75+side*(1.626+j*.368),abs(step)-.013,.352,'948e81',.016)
            if i%2: tile(x,-.75,.19,.042,'d7b672',.02)
    # Broad granite margins continue in front of the shops and around the corner.
    for sign in (-1,1):
        for i in range(12):
            x=-19.47+.549*i
            tile(x,-.734+sign*2.371,.533,.351,'848780' if i%2 else '94948a')
    # Staggered, chipped stones turn with the footpath. Dust fills the missing courses.
    for j in range(31):
        y=-4.04+.253*j
        t=max(0,1-abs(y+.46)/4.05)
        opening=max(0,1-abs(y+.75)/2.35)
        left=market_path(y)-.26-t*.916
        if opening: left=max(-12.94,min(left,-12.97+max(0,.466-opening)*3.86))
        right=market_path(y)+.274+t*.844
        for i in range(13):
            x=-12.766+i*.342+(j%2)*.157
            wobble=sin(j*3.37+i*4.11)
            if x<left-.135*wobble or x>right+.139*wobble: continue
            if y<-3.39 and x>-9.849: continue
            wear=max(paving_weight(x,y),.16)
            if wear<.48 and cos(i*1.33+j*4.53)<-.5: continue
            w=.125+.029*wear+.008*wobble
            d=.085+.027*wear
            q=P((x,y+.017*wobble,0))
            hue=mix('af946c','64717a',wear)
            inlay(q,direction(.08*wobble),[(-w,-d*.71),(-w*.535,-d),(w*.91,-d),
                (w,d*.62),(w*.44,d),(-w*.95,d*.95)],tint(hue,.98+.117*sin(i*3.574+j)))
    # A few worn stones continue towards the landing rather than ending at a curb.
    for i in range(7):
        q=P((-9.65+.108*i,-3.55-.068*i,0))
        inlay(q+Y*(.131 if i%2 else -.125),direction(-.34),
              [(-.091,-.103),(.078,-.122),(.088,.107),(-.092,.087)],'a39070')
    # A sleeper under the first plank closes the gap above the riverbank.
    box(P((river(-4)-2.069,-4,.071)),.142,1.85,.459,'775032')
    for i in range(3):
        for j in range(4):
            tile(-20.364+i*.352,.46-j*.144,.331,.126,'937453',.023)
    group='56b | Quay line • bridge lamp'
    # The lamp uses the existing tree island beside the approach to the bridge.
    foot=on_ground(P((-9.875,-4.875,0)))
    spire(foot-Z*.192,.174,.146,.464,'4a5361',8)
    spire(foot+Z*.247,.063,.047,1.596,'263449',8)
    spire(foot+Z*.305,.082,.082,.073,'ddad61',8)
    top=foot+Z*1.813
    branch(top,top+Y*.352+Z*.151,.049,.035,'3b4555',5)
    branch(top-Z*.226,top+Y*.271+Z*.117,.026,.021,'926e42',5)
    shade=top+Y*.372+Z*.137
    spire(shade-Z*.254,.111,.138,.26,'ffe09b',8)
    spire(shade,.202,.046,.136,'355466',8)
    spire(shade-Z*.292,.124,.127,.055,'4e4140',8)
    banner(top-Z*.218-Y*.068,-Y,.245,.517,'cc593c')

def tram():
    global group
    group='Tram | Quay line carriage'
    # The car and its two suspension trucks move together 7.35 units along X.
    p=P((-12.90,1.33,2.25))
    ink='26324a'
    coral='d94835'
    ivory='ffedc4'
    def outline(h,w,d,bevel):
        return [p+P((x,y,h)) for x,y in [(-w+bevel,-d),(w-bevel,-d),(w,-d+bevel),
                (w,d-bevel),(w-bevel,d),(-w+bevel,d),(-w,d-bevel),(-w,-d+bevel)]]
    previous=outline(-.108,1.327,.399,.123)
    for h,w,d,bevel,col in [(0,1.443,.494,.125,ink),(.078,1.493,.521,.135,'688494'),
            (.317,1.535,.541,.151,coral),(.413,1.529,.54,.148,ivory),
            (.468,1.525,.54,.148,'a52e32'),(1.042,1.486,.525,.137,ink),
            (1.137,1.472,.526,.135,coral),(1.182,1.461,.521,.135,ivory),
            (1.248,1.375,.449,.119,'bfccd0')]:
        rim=outline(h,w,d,bevel)
        for j,q in enumerate(rim):
            quad(previous[j-1],previous[j],q,rim[j-1],col)
        previous=rim
    for j,q in enumerate(rim): face(p+Z*1.248,rim[j-1],q,'fbefd5')
    for sign in (-1,1):
        out=Y*sign
        base=p+out*.549
        for s in (-1,1):
            door=base+X*(.167*s)
            panel(door+Z*.07,out,.312,.983,'eb7551')
            panel(door+out*.006+Z*.098,out,.281,.934,coral)
            panel(door+out*.011+Z*.497,out,.238,.451,ink)
            panel(door+out*.017+Z*.532,out,.181,.363,'6b9ba9')
            panel(door+out*.018+Z*.324,out,.291,.074,ivory)
            panel(door+out*.025+Z*.141,out,.209,.031,'ffcc72')
            for j in range(2):
                q=base+X*s*(.609+.499*j)
                panel(q+Z*.507,out,.426,.456,'40728a')
                panel(q+out*.006+Z*.514,out,.417,.109,'305067')
                # Broad slanted reflections over the dark window band.
                a=q+out*.014-X*.199+Z*.648
                quad(a,a+X*.134,a+X*.352+Z*.279,a+X*.221+Z*.279,
                     '82bac3' if (s+j)%2 else '659aa7')
            box(base+X*s*1.165+Z*.103,.329,.035,.064,'99302e')
        box(base+Z*.018,.732,.062,.052,ink)
        # The cab at each end can lead the return journey.
        nose=p+X*sign*1.542
        for s in (-1,1):
            q=nose+Y*s*.163
            panel(q+Z*.514,X*sign,.292,.441,'6399ab')
            panel(q+X*sign*.006+Z*.524,X*sign,.284,.098,'335870')
            box(q+Y*s*.071+Z*.178,.051,.135,.09,'ffe09b')
        box(nose+Z*.049,.053,.676,.073,ink)
        box(nose+Z*.776,.017,.034,.217,'273849')
    # Roof ventilators and the suspended wheel pairs straddle a fixed steel track.
    for i in range(5):
        box(p+X*(i-2)*.093+Z*1.244,.067,.596,.051,'82939b')
    for end in (-1,1):
        q=p+X*.916*end+Z*1.241
        box(q,.54,.59,.092,'384252')
        for sign in (-1,1):
            hanger=q+Y*.222*sign+Z*.068
            box(hanger,.326,.074,.344,ink)
            for offset in (-.148,.148):
                axle=hanger+X*offset+Z*.276
                branch(axle-Y*.066,axle+Y*.066,.105,.105,'566571',8)
                center=axle+Y*sign*.066
                for j in range(8):
                    def edge(t):
                        return center+P((.104*cos(t),0,.104*sin(t)))
                    face(center,edge(j*pi/4),edge((j+1)*pi/4),ink)

def quay_line():
    global group
    group='56 | Neon City • quay line'
    track=P((-9.49,1.33,3.956))
    box(track-Z*.164,11.578,.284,.287,'45586b')
    for sign in (-1,1):
        edge=track+Y*.152*sign
        box(edge-Z*.126,11.575,.049,.057,'a9b1aa')
        box(edge+Z*.098,11.602,.074,.044,'26364c')
    for i in range(13):
        box(track+X*(i-6)*.879+Z*.116,.131,.421,.071,'65788a')
    for west in (True,False):
        sign=1 if west else -1
        terminal=P((-14.923 if west else -3.544,1.33,2.25))
        blue='26374e'
        deck=terminal+X*sign*1.83+Y*1.024
        box(deck-Z*.151,3.928,.804,.152,blue)
        box(deck-Y*.411-Z*.094,3.932,.043,.08,'eeaa49')
        for i in range(9):
            q=deck+X*(i-4)*.426
            box(q,.406,.781,.023,'9ea9a5' if i%2 else 'bac3ba')
        # Piers are inside the existing city block and river bed. The lane below stays open.
        pier=terminal+Y*1.113-X*.135*sign
        if west:
            foot=on_ground(P((-15.19,2.616,0)))-Z*.278
            box(foot,.346,.291,2.221-foot.z,blue)
            box(foot+Z*.254,.382,.343,.167,'ca8046')
            box(pier-Z*.316,.51,.577,2.167,blue)
        else:
            box(pier-Z*2.977,.67,.879,4.84,blue)
            for level in (1.24,2.42,3.73):
                box(pier+Z*(level-2.26),.746,.957,.085,'ca8046')
            for j in range(5):
                panel(pier-Y*.448+Z*(j*.31-1.844),-Y,.48,.168,'6196a2')
            spire(pier-Z*2.868,.597,.572,.79,'485863',8)
        box(terminal+Z*1.635+Y*.521,.549,1.738,.178,'638194')
        branch(pier-Z*.626,deck+X*.986*sign-Z*.126,.127,.113,'405568',6)
        # The leading edge hangs from the canopy. Keep the chord clear of the sliding doors.
        chord=deck-Y*.312-Z*.251
        box(chord,3.817,.129,.079,'39485b')
        for i in range(6):
            a=chord+X*(i-3)*.619+Z*.033
            b=a+X*.619
            joint=a.lerp(b,.5)+Z*.126
            branch(a,joint,.031,.031,'b88047',4)
            branch(b,joint,.031,.031,'b88047',4)
        for edge in (-1,1):
            # Truss and roof both sit behind the sliding doors.
            r=deck+X*edge*1.776+Y*.306
            box(r,.095,.095,1.466,blue)
            box(r+Z*.914,.147,.151,.064,'e59744')
            post=r-Y*.618
            box(post-Z*.21,.083,.096,1.674,'39516a')
            box(post+Z*.246,.103,.123,.115,'f0b558')
            branch(post+Z*1.126,post-X*.353*edge+Z*1.448,.047,.034,blue,5)
            branch(post+Z*1.184,r+Z*1.438,.038,.036,'697e87',4)
        branch(pier+Z*1.632,deck+X*1.858*sign+Y*.327+Z*.122,.051,.051,'475b6b')
        box(deck+Z*1.432,4.102,1.051,.112,'2f485b')
        box(deck+Z*1.544,4.022,.956,.071,'c85541' if west else '3c8681')
        # Bent copper seams over the ridgeline and gold trim on the front fascia.
        for j in range(14):
            loss=.015*abs(j-6.5)
            q=deck+X*(j-6.5)*.29+Z*1.616
            peak=q+Z*(.24-loss)
            for side in (-1,1):
                toe=q+Y*.542*side
                quad(toe-X*.143,toe+X*.143,peak+X*.143,peak-X*.143,
                     ('bd4737' if west else '297a83') if j%2 else ('d85b3f' if west else '4c9d97'))
            branch(q-Y*.541,peak,.023,.019,'e0a355',4)
        box(deck-Y*.542+Z*1.482,4.118,.041,.053,'f6be56')
        for i in range(3):
            q=deck+Y*.324+X*(i-1)*1.166
            railing(q,-Y,1.133,blue)
            box(q-Y*.355+Z*1.407,.833,.085,.036,'ffe09b')
        for seat in (-1.264,1.264):
            q=deck+X*seat+Y*.144
            box(q+Z*.192,.741,.217,.062,'bb7346')
            box(q+Y*.094+Z*.304,.74,.063,.175,'c58859')
            for s in (-1,1):
                box(q+X*.232*s+Y*.082,.068,.069,.382,blue)
        e=terminal-Y*.146+Z*1.728
        box(e,.507,.103,.092,'bf8548')
        banner(e-Y*.064,-Y,.378,.982,'d84732' if west else '26757a')
    tram()

def cinder_hoist():
    global group
    group='57 | Cinder Steps • ore hoist'
    # An iron crucible hangs over a bright seam. Its legs are on the old rim.
    p=point(*outposts[0])
    base=p+P((.738,1.66,0))
    top=base+Z*3.012
    arm=p+P((-.231,-.486,2.738))
    for side in (-1,1):
        q=base+X*.482*side
        branch(q-Z*.486,top,.141,.085,'6a4740',6)
        pivot=(q-Z*.486).lerp(top,.511)
        branch(pivot-Z*.091,pivot+Z*.091,.151,.139,'3e3f47',6)
        branch(pivot,arm,.065,.04,'ab6240',5)
    branch(base+Z*1.692,top+Z*.532,.119,.091,'a46037',6)
    branch(base+Z*2.067,arm,.126,.087,'d98647',6)
    branch(top+Z*.51,arm,.037,.023,'453941',5)
    branch(arm,arm-Z*1.436,.024,.024,'292637',5)
    pot=arm-Z*1.881
    for side in (-1,1):
        branch(arm-Z*1.434,pot+X*.241*side+Z*.262,.025,.017,'392e35',4)
    spire(pot,.164,.274,.294,'3b3038',9)
    spire(pot+Z*.252,.281,.279,.067,'c68146',9)
    group='29c | Cinder Steps • molten ore'
    spire(pot+Z*.314,.216,.217,.019,'ff8a2b',9)

def forest_floor():
    global group
    group='58 | Wild Grove • veils and caps'
    x,y=centers[1]
    for j in range(7):
        q=point(x+cos(j)*2.61,y+sin(j)*2.61)
        fringe=ring(q+Z*.979,.344,14,j)
        root=ring(q+Z*1.071,.155,14,j)
        for k,pt in enumerate(fringe):
            pt.z+=.039*sin(k*2.68+j)
        for k,pt in enumerate(fringe):
            quad(fringe[k-1],pt,root[k],root[k-1],'ddbd87' if k%2 else 'fff0bc')
            inner=q+direction(k*TAU/14+j)*.171+Z*.967
            outer=q+direction(k*TAU/14+j)*.759+Z*1.142
            face(inner,outer,outer+direction(k*TAU/14+j+1.57)*.072,'b88761')
        # Keep the shelf fungi on the inside, away from the path.
        for k in range(3):
            r=q-direction(j+.168*(k-1))*.342+Z*(.084+.117*k)
            spire(r,.091,.109,.041,'eeb16e',7)
            spire(r+Z*.04,.109,.038,.056,'b85738',7)
    group='59 | Wild Grove • lotus pools'
    for j in range(11):
        a=.464*j+2.417
        p=P((13+cos(a)*2.152,-3.86+sin(a)*1.419,.395))
        for n in range(9):
            q=p+direction(a+n*.655)*.248
            r=p+direction(a+(n+1)*.655)*.248
            face(p,q,r,'617a32' if n%2 else '73944b')
        if j%2: continue
        for n in range(10):
            u=direction(n*2.4)
            tip=p+(u*.148+Z*.083 if n<6 else u*.073+Z*.154)
            middle=p+u*.091+Z*.028
            v=Z.cross(u)*.062
            face(p,middle-v,tip,'f5a790')
            face(p,tip,middle+v,'ffe4c8')
        spire(p,.031,.026,.109,'efb340',6)

def old_masonry():
    global group
    group='60 | Sun Ruins • ceramic jars and dyed silk'
    p=point(*centers[2])
    for j in (1,3,5,7):
        out=direction(j*pi/4)
        q=p+out*2.186+Z*3.762
        banner(q,out,.571,1.667,'237976' if j in (1,5) else 'bb583a','e8c277')
    for side in (-1,1):
        q=p+X*side*1.462-Y*1.947+Z*.529
        for z,r1,r2,h,col in ((0,.124,.202,.19,'af6137'),(.18,.205,.191,.126,'d98e4c'),
                               (.30,.193,.079,.115,'aa522d'),(.41,.092,.107,.132,'b66b32'),
                               (.534,.139,.138,.047,'d9974e'),(.578,.096,.096,.011,'4d3432')):
            spire(q+Z*z,r1,r2,h,col,10)
        for sign in (-1,1):
            grip=q+X*sign*.239+Z*.346
            branch(grip,q+X*sign*.085+Z*.468,.03,.027,'985637',5)
            branch(grip,q+X*sign*.171+Z*.213,.029,.027,'985637',5)

    group='61 | Night Hollow • retaining walls'
    p=point(*centers[3])
    for j in (4,5,7,8):
        u=direction(j*TAU/9)
        v=direction((j+1)*TAU/9)
        def wall(t,z):
            radius=3.171 if z<-.829 else 3.183-.52*(z+.83)/1.47
            return p+u.lerp(v,t)*radius+Z*z
        for row in range(9):
            z=-1.789+.239*row
            for k in range(5):
                left=max(.032,(k-.5*(row%2))*.25)
                right=min(.968,(k+1-.5*(row%2))*.25-.009)
                if right<=left or z<-.75 and (left<.136 or right>.864): continue
                col=['585066','514960','544a62','625568'][(k*3+row)%4]
                quad(wall(left,z),wall(right,z),wall(right,z+.224),wall(left,z+.224),col)
    out=direction(-pi/1.8)
    for side in (-1,1):
        q=p+out*2.861+Z.cross(out)*1.122*side+Z*.665
        branch(q-out*.288,q,.04,.046,'ae794c',5)
        banner(q,out,.512,.998,'633c73','c99460')
        for i in range(3):
            spire(q+Z.cross(out)*(i-1)*.158-Z*.028,.073,.076,.061,'b4c1cb',5)
    # Frost caught on the north-facing crenellations.
    for j in range(10):
        a=j*pi/10
        q=p+direction(a)*2.26+Z*2.008
        box(q,.435,.39,.048+.023*sin(a*4),'c5d7e2',a)

def festivals():
    global group
    group='62 | Fairground • gondolas'
    wheel=point(-11.58,17.06)+Z*2.24
    for i in range(8):
        a=i*pi/4
        carriage=wheel+P((cos(a)*1.97,0,sin(a)*1.97))
        if carriage.z-height(carriage.x,carriage.y)<1.36: continue
        canopy=carriage+Z*.353
        for side in (-1,1):
            for end in (-1,1):
                post=carriage+X*side*.207+Y*end*.268
                branch(post-Z*.036,post+Z*.366,.021,.021,'694134',4)
        box(canopy,.579,.757,.081,'f5bf5e')
        panel(carriage-Y*.329-Z*.206,-Y,.312,.078,'f4cd84')
    for i in range(32):
        q=wheel+P((cos(i*pi/16)*1.967,-.253,sin(i*pi/16)*1.967))
        if q.z-height(q.x,q.y)<1.029: continue
        spire(q-Z*.037,.047,.046,.079,'ffe09b' if i%2 else 'e67a53',5)
    group='63 | Fairground • entrance'
    p=point(*centers[4])
    for i in range(16):
        q=p+direction(TAU*i/16)*2.512+Z*1.713
        spire(q,.055,.072,.076,'f3cd67',6)
    for side in (-1,1):
        q=p+X*1.391*side-Y*1.922+Z*1.608
        banner(q,direction(-pi/2+.627*side),.341,1.261,'b93452' if side>0 else '287b84')

def beacon_house():
    global group
    group='64 | Galehorn • signal halyards'
    p=point(*centers[6])
    for side in (-1,1):
        q=p+X*.714*side-Y*1.199
        lantern(q+Z*1.135,.706)
        branch(q+Z*1.127,q+Z*1.124+Y*.274,.04,.042,'6a4539',5)
        foot=p+X*side*1.411-Y*.427
        spire(foot-Z*.198,.117,.088,.511,'584537',7)
        spire(foot+Z*.292,.12,.112,.084,'b6a380',7)
        top=p+X*side*1.119-Y*.489+Z*5.267
        branch(foot+Z*.326,top,.014,.012,'67534b',4)
        for i in range(5):
            t=top.lerp(foot+Z*.326,.125+.086*i)
            tip=t+X*side*(.376+.166*cos(i*2.58))-Z*.219+Y*.081
            face(t,t-Z*.284,tip,['d84d3f','f2d594','387788'][i%3])
    group='65 | Galehorn • a locked hatch'
    ship=P((-28.4,-14.65,.413))
    for side in (-1,1):
        q=ship+X*side*1.091-Y*.468
        box(q,.721,.446,.206,'4d3325')
        for i in range(5):
            box(q+X*(i-2)*.136+Z*.206,.126,.427,.037,'bd8851')
        for i in (-1,1):
            box(q+X*i*.215+Z*.234,.045,.469,.047,'4a4241')
        box(q-Y*.229+Z*.077,.071,.044,.112,'d79e51')

def crown():
    global group
    group='54 | Crown • enamel and hammered brass'
    p=P((0,0,.415))
    for i in range(10):
        u,v=direction(i*pi/5),direction((i+1)*pi/5)
        def panel(t,h,relief=0):
            return p+u.lerp(v,t)*(1.322+.07*h+relief)+Z*(.52+.61*h)
        quad(panel(.066,.077),panel(.934,.077),panel(.934,.911),panel(.066,.911),'ad6733')
        quad(panel(.121,.114,.01),panel(.879,.114,.01),panel(.879,.851,.01),panel(.121,.851,.01),'3e7379')
        face(panel(.201,.343,.018),panel(.759,.343,.018),panel(.493,.77,.018),'e5b970')
        q=p+u.lerp(v,.5)*1.425+Z*1.188
        spire(q,.042,.041,.112,'ac7b42',6)

SUN=P((-.78,-.34,1)).normalized()

def bake():
    # A single lookup gives the player soft sunlight, footpaths, water depth and skylight.
    bvh=surface([tris for name,tris in groups.items() if not name.startswith(('Rotor','Tram'))])
    n=1536
    values=np.zeros((n,n,4),dtype=np.float32)
    hemisphere=[(direction(2.39996*k)+Z*(.31+.89*(k%7)/6)).normalized() for k in range(36)]
    for j in range(n):
        for i in range(n):
            x=(i+.5)*104/n-52
            y=(j+.5)*104/n-52
            margin=bank(x,y)
            offset=abs(x-river(y))
            hit=ground.ray_cast(P((x,y,10)),-Z,14)[0] if margin>-1 else None
            h=max(-.285,hit.z if hit else -.285)
            origin=P((x,y,h+.046))
            shadow=bvh.ray_cast(origin,SUN,13)[0] is not None
            sky=1.
            if hit:
                k=(19*i+13*j)%36
                for q in range(4):
                    d=bvh.ray_cast(origin,hemisphere[(k+q*9)%36],2.42)[3]
                    if d is not None: sky-=.25*(1-d/2.42)
            path=0.
            if margin>0 and not water(x,y):
                distance=road(x,y)+.134*noise_at(x,y,1.7)+.052*noise_at(x,y,5.7)
                path=min(1,max(0,(.56-distance)*4.4))*min(1,offset*.83)
            depth=max(0,-margin/5.3)
            if offset<.92 and margin>0: depth=.41-.362*offset
            if marsh(x,y)<.52 and margin>0: depth=.14
            if lake(x,y)<1.155: depth=max(.026,.45*(1-lake(x,y)))
            if abs(x-1)<4.3 and y< -19: path=0
            if -22<x<-8 and quay_paving(x,y,.088): path*=1-paving_weight(x,y)
            values[j,i]=(.16 if shadow else 1,path,min(1,depth),sky)
    def blur(a,step):
        for axis in (0,1):
            a=(np.roll(a,-step,axis)+a*2+np.roll(a,step,axis))*.25
        return a
    sun=values[:,:,0]
    values[:,:,0]=.28*sun+.48*blur(sun,1)+.24*blur(blur(sun,2),4)
    values[:,:,3]=.48*blur(values[:,:,3],1)+.52*blur(blur(values[:,:,3],2),3)
    # Each row starts with a PNG filter byte. The first row is north.
    pixels=np.clip(np.flipud(values)*255,0,255).astype('uint8')
    def chunk(tag,body):
        return struct.pack('>I',len(body))+tag+body+struct.pack('>I',zlib.crc32(tag+body))
    rgb_bytes=b''.join(bytes([0])+row.tobytes() for row in pixels)
    encoded=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))
    encoded+=chunk(b'IDAT',zlib.compress(rgb_bytes,6))+chunk(b'IEND',b'')
    OUT.with_name('ShoreLight.bytes').write_bytes(encoded)
    return bvh

def sight_lines(bvh,grid,size,accessible):
    """At each stop find the lowest camera angle with a clear view of a person."""
    # Test the torso, knee and both shoulders. Orthographic rays are parallel.
    # Ignore a single clipped edge of a sleeve. The tram is free to pass through.
    rays=[(angle,Vector((0,-cos(math.radians(angle)),sin(math.radians(angle)))))
          for angle in (25,32,40,49,57,64,71,76,83)]
    angles=np.zeros((size,size),np.uint8)
    for i in accessible:
        x=(i%size-size//2)/4
        y=(i//size-size//2)/4
        z=grid[i][0]+.035
        angle=83
        for a,ray in rays:
            if bvh.ray_cast((x,y,z+.42),ray,11)[0] is not None:continue
            if bvh.ray_cast((x,y,z+.21),ray,11)[0] is not None:continue
            if all(bvh.ray_cast((x+side,y,z+.58),ray,11)[0] is not None for side in (-.092,.092)):continue
            angle=a
            break
        angles.flat[i]=angle
    # Keep a narrow verge of samples beside the walkable path so following a
    # wall never interpolates the view with the unmeasured inside of a roof.
    near=np.maximum.reduce([np.roll(angles,d,axis=k) for d in (-1,1) for k in (0,1)])
    angles=np.maximum(angles,.76*near+.24*angles).round().astype(np.uint8)
    return angles.tobytes()

def save():
    bvh=bake()
    tiles={}
    count=0
    # Sort by world tile so Unity can cull distant scenery while following the hero.
    mat=bpy.data.materials.new('The Last Shore')
    if not mat.use_nodes: mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeVertexColor')
    node.layer_name='Albedo'
    base=mat.node_tree.nodes.get('Principled BSDF')
    mat.node_tree.links.new(node.outputs['Color'],base.inputs['Base Color'])
    base.inputs['Roughness'].default_value=.87
    for title,tris in groups.items():
        mesh=bpy.data.meshes.new(title)
        points=[tuple(v) for a,b,c,_ in tris for v in (a,b,c)]
        mesh.from_pydata(points,[],[(i,i+1,i+2) for i in range(0,len(points),3)])
        mesh.update()
        obj=bpy.data.objects.new(title,mesh)
        bpy.context.scene.collection.objects.link(obj)
        mesh.materials.append(mat)
        colors=mesh.color_attributes.new(name='Albedo',type='BYTE_COLOR',domain='CORNER')
        ink=np.zeros((len(tris),4),dtype=np.float32)
        terrain=title.startswith('01')
        for number,(a,b,c,code) in enumerate(tris):
            raw=rgb(code)
            ink[number]=(*[v/255 for v in raw],1.)
            # Use the spare colour byte to distinguish materials in one draw.
            lava=title.startswith(('05','29')) and code in ('e96924','9d462a','ff8a2b','ffab46','ed6c23')
            crystal=title.startswith('13') and code in ('33bad6','90ffff')
            lamp=code in ('61e2c1','ffe09b','fb6c88','df8edb','6ce9ec','ffce58')
            foliage=title.startswith('04') or title.startswith('22b')
            surface=115 if terrain else 64 if title.startswith('Water') else 218 if lava else 225 if crystal or lamp else 160 if foliage else 191
            if title.startswith('66') and max(a.z,b.z,c.z)-min(a.z,b.z,c.z)<.023:surface=177
            if title.startswith('Rotor'): surface=199+int(title[5])
            if title.startswith('Tram'): surface=207 if lamp else 206
            if surface in (160,177,191) and bvh.ray_cast((a+b+c)/3+SUN*.028,SUN,10)[0] is not None:
                raw=tuple(round(v*k) for v,k in zip(raw,(.70,.76,.83)))
            mid=(a+b+c)/3
            tile=(math.floor(mid.x/12), math.floor(mid.y/12))
            tiles.setdefault(tile,bytearray()).extend(struct.pack('<9f4B',*a,*b,*c,*raw,surface))
            count+=1
        colors.data.foreach_set('color_srgb',np.repeat(ink,3,axis=0).ravel())
    bpy.ops.mesh.primitive_plane_add(size=215,location=(0,0,-.29))
    sea=bpy.context.object
    sea.name='14 | Water'
    ocean=bpy.data.materials.new('Channel')
    ocean.diffuse_color=(.025,.205,.24,1)
    sea.data.materials.append(ocean)
    bpy.ops.object.camera_add(location=(0,-43,55))
    cam=bpy.context.object
    cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=139
    bpy.context.scene.camera=cam
    bpy.ops.object.light_add(type='SUN',location=(8,2,12))
    bpy.context.object.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler()
    bpy.context.object.data.energy=2.5
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.color_type='VERTEX'
                space.overlay.show_overlays=False
                space.region_3d.view_distance=87
    (ROOT/'build').mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'build/LastShore.blend'),compress=True)
    with OUT.open('wb') as target, gzip.GzipFile(fileobj=target,mode='wb',mtime=0) as out:
        out.write(struct.pack('<I',len(tiles)))
        for key in sorted(tiles):
            chunk=tiles[key]
            out.write(struct.pack('<I',len(chunk)//40))
            out.write(chunk)
        for x,y in centers+outposts:out.write(struct.pack('<2f',x,y))
        assert len(spindles)==4
        for p in spindles:out.write(struct.pack('<3f',*p))
        size=half_grid*2+1
        out.write(struct.pack('<I',size))
        grid=[]
        for j in range(size):
            for i in range(size):
                x=(i-half_grid)/4;y=(j-half_grid)/4
                h=height(x,y)
                if crossing(y):
                    j0=min(crossings,key=lambda u:abs(y-u))
                    offset=abs(x-river(j0))
                    if offset<2.13: h=.65+.26*cos(offset*.75)
                if hypot(x,y)<2.66: h=.59+.17*int(hypot(x,y)<2.32)+.17*int(hypot(x,y)<1.98)
                if -21.25<y<-19.5:h=max(h,ember_step(x,y))
                inside=(bank(x,y)>1.03 or on_street(x,y)) and not water(x,y)
                free=inside and not any((a-x)**2+(b-y)**2<r*r for a,b,r in obstacles)
                grid.append((h,free))
        # Exclude pockets among the rock faces before choosing nearest tap destinations.
        accessible={half_grid+15+(half_grid-29)*size}
        pending=list(accessible)
        while pending:
            i=pending.pop()
            for k in (i-1,i+1,i-size,i+size):
                if 0<=k<len(grid) and grid[k][1] and k not in accessible:
                    accessible.add(k)
                    pending.append(k)
        for i,(h,free) in enumerate(grid):
            out.write(struct.pack('<fB',h,free and i in accessible))
        out.write(sight_lines(bvh,grid,size,accessible))
    print('LAST SHORE',count,'triangles',len(tiles),'tiles',len(accessible),'walkable cells',len(obstacles),'obstacles',OUT.stat().st_size,'bytes')

terrain()
ground=surface([groups['01 | Terraces']])
grove()
features()
geology()
landmarks()
headlands()
trails()
riverbanks()
uplands()
ember()
forest()
desert()
highlands()
cataracts()
fair()
galehorn()
coast()
market_street()
market_approach()
quay_line()
cinder_hoist()
forest_floor()
old_masonry()
festivals()
beacon_house()
crown()
scale_shrine()
save()
