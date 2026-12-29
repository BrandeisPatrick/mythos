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

def height(x,y):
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

def point(x,y):
    return P((x,y,height(x,y)))

def floorpoint(x,y):
    h=height(x,y)
    if abs(x-river(y))<.79 or marsh(x,y)<.43: h=-.70
    if lagoon(x,y)<.97: h=-.085
    if lake(x,y)<.999: h=.09
    if hypot(x,y)>slope(x,y): h=max(-1.07,bank(x,y)*1.48)
    return P((x,y,h))

def block(p,r):
    obstacles.append((p.x,p.y,r))

def bank(x,y):
    return slope(x,y)-hypot(x,y)

def terrain():
    global group
    group='01 | Terraces'
    grid={}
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
                if lake(x,y)<1.27: colour=mix(colour,'93aea4',.96)
                if k==1: colour=mix(colour,'3c6a40',.32)
                if k==6 and margin<1.85: colour=mix(colour,'818a87',.6)
                if lagoon(x,y)<1.17: colour='908162'
                if max(v.z for v in tri)-min(v.z for v in tri)>.36: colour=pick(['62574d','796859','766e63','95826c'])
                face(*tri,colour)

    group='02 | Bridges and roads'
    for j in crossings:
        x=river(j)
        for i in range(-8,9):
            x1=x+i*.245
            y1=.51+.26*cos(i*pi/16)
            box(P((x1,j,y1)),.234,2,.14,pick(['916643','ad8058','755139']))
            if i%4==0:
                for side in [-1,1]:
                    p=P((x1,j+side*.91,y1-.37))
                    spire(p,.115,.09,1.04,'553b32',6)
                    spire(p+Z,.14,.13,.12,'e2ac52',6)
        for side in [-1,1]:box(P((x,j+side*.9,1.05)),4.04,.08,.1,'8b502e')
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
        if k in [0,2,5] and roll(0,1)<.64 or roll(0,1)<.19:
            boulder(p,roll(.12,.76),pick(['736858','9c9a81','776751','a79674']),roll(.55,1.5))
        else:
            if noise_at(x,y,.21)<-.29: continue
            occupied.append((x,y))
            if k in [1,4,2] and roll(0,1)<.8:
                tree(p,roll(.33,.94),pick(['697a31','416634','305733','6d853f'] if k!=4 else ['886f34','6a763b','aa6952','824a36']))
            else:
                pine(p,roll(.4,1.16),pick(['244f3b','315239','374a31','42664a','53643f']))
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
    spire(p-Z*.48,s*.82,s*.63,s*2.4+.48,wall,9)
    spire(p+Z*2.4*s,s*.77,s*.77,s*.25,'e3af65',9)
    spire(p+Z*2.65*s,s*.98,0,s*1.61,roof,9)
    for i in range(7):
        t=i*TAU/7
        box(p+direction(t)*.69*s+Z*1.45*s,.09*s,.24*s,.61*s,'354557',t)
    for i in range(9):
        v=direction(TAU*i/9)
        branch(p+Z*2.65*s+v*s*.98,p+Z*4.245*s+v*.02*s,.029*s,.013*s,'c8a05f',4)
        base=p+v*.72*s+Z*s*.09
        spire(base,.119*s,.085*s,1.016*s,tint(wall,.74),5)
        if i%3==0:
            box(p+v*.702*s+Z*1.54*s,.072*s,.146*s,.425*s,'ffe09b',TAU*i/9)
    for j in range(3):
        spire(p+Z*(.56+j*.512)*s,(.804-.041*j)*s,(.803-.041*j)*s,.047*s,tint(wall,.67),9)
    spire(p+Z*4.2*s,s*.09,s*.06,s*.58,'faf1cc',5)
    q=p+Z*4.74*s
    face(q,q-Z*s*.38,q+P((s*.78,0,-s*.18)),'de424c')

def cottage(p,s,r,col):
    box(p-Z*.34,s*1.6,s*1.34,s*1.23+.34,'cdb88b',r)
    box(p-Z*.28,s*1.66,s*1.4,s*.31+.28,'70614d',r)
    # Timber roof ridge, overhanging eaves and a stone chimney.
    u=direction(r)*s
    v=direction(r+pi/2)*s
    q=p+Z*s*1.19
    for side in [-1,1]:
        a=q+side*.82*v
        b=q+Z*.66*s
        quad(a-.96*u,a+.96*u,b+.96*u,b-.96*u,col)
        face(q+.81*u*side-.68*v,q+.81*u*side+.68*v,b+.81*u*side,'baaa89')
        box(a-Z*.07*s,2*s,.081*s,.1*s,'443328',r)
        for j in [-1,1]:
            box(q+u*.79*side+v*.67*j-Z*s*1.34,.093*s,.07*s,1.42*s,'594536',r)
    box(p+u*.41+v*.28+Z*1.31*s,.28*s,.23*s,.73*s,'806751',r)
    box(p-v*.68,s*.38,.10,s*.79,'442d21',r)
    box(p+u*.8+Z*s*.51,.09,s*.47,s*.45,'634c33',r)
    for j in [-1,1]:
        box(p+u*.85+Z*s*.54+v*.1*j,.04,s*.15,s*.31,'de9b4c',r)
    # Shingle courses follow both roof pitches. Nothing here changes the collision grid.
    for side in (-1,1):
        roofedge=side*.82*v
        for j in range(5):
            for k in range(8):
                a=(k-4)*.235+.01
                dl=.229
                axis=q+roofedge*(1-j/5)+Z*(j*.132+.024)*s
                tip=Z*.126*s-roofedge*.203
                color=tint(col,.927+.163*(.5+.5*sin(k*4.23+side*4+j*5.71)))
                quad(axis+u*a,axis+u*(a+dl),axis+u*(a+dl)+tip,axis+u*a+tip,color)
        for j in (-1,1):
            beam=q+u*.86*j
            branch(beam+roofedge-Z*.04*s,beam+Z*.693*s,.064*s,.049*s,'664936',5)
            box(p+u*side*.461+v*j*.684+Z*s*.451,.37*s,.066*s,.487*s,'503e34',r)
            for off in (-.071,.071):
                box(p+u*(side*.461+off)+v*j*.718+Z*s*.523,.119*s,.022*s,.333*s,'ffe09b',r)
            box(p+u*side*.461+v*j*.708+Z*s*.402,.476*s,.143*s,.076*s,'7f5837',r)
        box(p+side*v*.68+Z*1.054*s,1.64*s,.081*s,.109*s,'614431',r)
    branch(q-.99*u+Z*.67*s,q+.99*u+Z*.67*s,.068*s,.068*s,'674337',7)
    box(p+u*.41+v*.28+Z*1.962*s,.377*s,.312*s,.112*s,'c6afa0',r)
    box(p+u*.41+v*.28+Z*2.071*s,.193*s,.223*s,.02*s,'443837',r)
    for j in range(3):
        box(p+u*((j-1)*.097)-v*.734+Z*s*.032,.084*s,.034*s,.698*s,'885739',r)
    for j in range(2):
        box(p-v*.755+Z*(j*.388+.168)*s,.336*s,.031*s,.053*s,'513e32',r)
    box(p-v*.741+Z*.75*s,.476*s,.178*s,.071*s,'643c2f',r)
    block(p,s*.97)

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
            for j in range(4):box(p+Z*(j*.24-.39),5.74-j*.57,5.74-j*.57,.32,'f6d59b')
            for j in range(8):
                q=p+direction(j*pi/4)*1.9+Z*.59
                spire(q,.48,.48,.22,'d7a85c')
                spire(q+Z*.22,.32,.27,2.7,'fae6b9')
                spire(q+Z*2.91,.4,.5,.28,'e2ba64')
            spire(p+Z*3.76,2.65,2.54,.36,'ffd08c')
            spire(p+Z*4.13,2.32,0,1.48,'399e95')
            boulder(p+Z*5.84,.44,'ffd967')
        elif i==3:
            spire(p-Z*.83,3.4,2.64,1.47,'51455e',9)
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
            for j in range(7):
                q=p+direction(TAU*j/7)*1.77
                levels=rng.randint(3,8)
                for n in range(levels):
                    box(q+Z*(n*.63-.3),1.19,1.14,.55,'354766')
                    box(q+Z*(n*.63+.21),1.21,1.16,.12,'6ce9ec' if j%2 else 'df8edb')
                    for faceid in range(4):
                        angle=pi*faceid/2
                        out=direction(angle)
                        horiz=out.cross(Z)
                        base=q+out*(.598 if faceid%2==0 else .575)+Z*(n*.63-.194)
                        for m in range(4):
                            center=base+horiz*((m-1.5)*.261)
                            light=['688eac','82b9c3','3a5974','467395','ffe09b'][(m+faceid*2+n*3+j)%5]
                            quad(center-horiz*.082,center+horiz*.082,center+horiz*.082+Z*.239,center-horiz*.082+Z*.239,light)
                spire(q+Z*(levels*.63-.3),.73,.07,.82,'ded7e5',4,pi/4)
                if j%2==0:
                    spire(q+Z*(levels*.63+.46),.044,.025,.692,'213a54',5)
                    spire(q+Z*(levels*.63+1.142),.058,.064,.076,'fb6c88',6)
            tower(p,1.5,'81a7bb','234266')
        else:
            for n in range(5):spire(p+Z*(n*1.05-.53),1.4-.15*n,1.25-.15*n,1.05,'fbebcc' if n%2==0 else 'd7503b',12)
            spire(p+Z*4.7,1.12,1.12,.3,'333951')
            spire(p+Z*5,.79,.79,1.04,'ffce58')
            spire(p+Z*6.04,1.16,0,1.22,'24435e')
    group='12 | Port and villages'
    for i,(x,y) in enumerate([(-17,-7),(-13,-13),(-11,-12),(-15,9),(-9,11),(9.1,-5.4),(15.9,-6.2),(14,9),(9,13)]):
        cottage(point(x,y),roll(.57,.96),roll(-1,1),pick(['954326','693632','375159']))
    for i in range(26):
        p=P((-17-.32*i,-10-.17*i,.28))
        box(p,1.69,.31,.18,'b78050',2.09)
        if i%6==0:
            for s in (-1,1):spire(p+direction(2.09)*.7*s-Z*1.32,.11,.1,1.96,'613f36',6)
    ship=P((-24.8,-12,-.77))
    spire(ship,1.1,1.78,1.09,'9e5f35',6)
    spire(ship+Z*1.08,1.82,1.68,.16,'e1b67d',6)
    spire(ship+Z*1.2,.13,.09,3.7,'643f34')
    face(ship+Z*4.79,ship+Z*1.77,ship+P((2.1,0,1.77)),'fff5dd')
    face(ship+Z*4.32,ship+Z*1.77,ship+P((-1.22,0,2.17)),'ed6260')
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
        spire(p-Z*.25,.29,.268,h+.31,pick(['443d3c','544640','635451','382f2f','46464c']),6,a)
    group='21 | Neon City • breakwater'
    for i in range(19):
        p=P((-20.61,1.63+.309*i,-1.07))
        box(p,.54,.307,1.33,'5c6165')
        if i%2==0:boulder(p-X*.46+Z*.58,.51,'575656')
    for j in range(3):
        q=P((-21.56,2.06+j*2.36,.14))
        box(q,2.46,.37,.12,'715845')
        spire(q-X*1.06-Z*1.1,.11,.11,1.38,'39312c')
        barge=q+P((-.24,-.69,-.401))
        box(barge,1.46,.59,.29,'32434c')
        box(barge+Z*.25,.61,.52,.46,'c9b680')
        spire(barge+Z*.59,.04,.026,1.64,'c8c3b2')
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
    group='23 | Galehorn • lantern gallery and rigging'
    p=point(-14,-10)
    spire(p+Z*4.78,1.28,1.28,.15,'25324a',16)
    for j in range(16):
        d=direction(TAU*j/16)
        q=p+d*1.21+Z*4.89
        spire(q,.029,.023,.42,'32465d',5)
        branch(q+Z*.40,p+direction(TAU*(j+1)/16)*1.21+Z*5.29,.028,.027,'304562',5)
        if j%2==0: spire(p+d*.789+Z*4.96,.06,.064,1.12,'203147',5)
        if j%4==1:
            a=TAU*j/16
            for k in (0,1,2):
                box(p+d*(1.281-.24*k)+Z*(.32+1.55*k),.135,.326,.519,'2a2a40',a)
    spire(p+Z*7.21,.12,.07,.51,'d8ac6a',6)
    q=P((-24.8,-12,-.77))
    for i in (-1,1):
        for j in (-1,1):
            branch(q+Z*4.46,q+Z*1.23+P((1.35*i,.56*j,0)),.026,.017,'382d31',4)
    branch(q+P((-1.47,0,1.72)),q+P((2.24,0,1.72)),.063,.068,'724431')
    face(q+Z*4.86,q+Z*4.32,q+P((1.04,0,4.63)),'cc473a')
    group='24 | Night Hollow • castle ward'
    p=point(6,16)
    for j in range(20):
        a=TAU*j/20
        q=p+direction(a)*2.26
        box(q-Z*.35,.36,.772,1.96,'6a697b',a)
        box(q+Z*1.61,.41,.792,.11,'afa299',a)
        box(q+Z*1.72,.41,.38,.29,'918992',a)
        if j%4==2:
            box(q+direction(a)*.186+Z*.7,.045,.138,.52,'322d41',a)
            box(q+direction(a)*.217+Z*.736,.02,.066,.33,'ffe09b',a)
    group='25 | Sun Ruins • mosaic dome and radial colonnade'
    p=point(17,5)
    for i in range(8):
        a=TAU*i/8
        q=p+direction(a)*1.90+Z*.59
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
    group='26 | Neon City • radio towers and quay cranes'
    for i in (0,2,5):
        q=point(-17,4)+direction(TAU*i/7)*1.77
        spire(q,.086,.062,5.531,'4f4866')
        spire(q+Z*5.53,.063,.019,1.16,'c5d0ba')
        spire(q+Z*6.69,.084,.082,.223,'fb6c88')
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
    for j in range(3):
        box(p-Z*(.8-.36*j),4.15-.44*j,4.15-.44*j,.43,'608271')
    for j in range(4):
        z=1.27*j+.35
        r=1.77-.25*j
        box(p+Z*z,1.34*r,1.34*r,1.12,'c86d31')
        for k in range(4):
            a=pi*k/2
            d=direction(a)
            box(p+Z*(z+.24)+d*r*.67,.11,r*.89,.58,'432f35',a)
            for h in (-1,0,1):
                box(p+Z*(z+.27)+d*r*.699+d.cross(Z)*h*.24*r,.08,r*.165,.52,'ffe09b',a)
        low=ring(p+Z*(z+.938),r*1.35,4,pi/4)
        for k in range(4):
            m=low[k-1].lerp(low[k],.5)-Z*.245
            top=p+Z*(z+1.932)
            face(low[k-1],m,top,'23595a')
            face(m,low[k],top,'247272')
            branch(low[k-1],top,.059,.034,'e2a956')
            branch(low[k-1],m,.061,.052,'fb9949')
            branch(m,low[k],.052,.061,'fb9949')
    spire(p+Z*5.72,.157,.013,1.52,'f6b944')
    for i in range(4):
        q=point(27-.6*i,-20.4-i*1.38)
        for s in (-1,1):
            base=q+X*1.44*s
            spire(base-Z*.35,.138,.119,3.084,'bb3925')
            spire(base-Z*.31,.253,.224,.66,'47352e')
            block(base,.27)
            spire(base+Z*2.422,.19,.192,.041,'ffd889')
        box(q+Z*2.48,3.84,.265,.174,'c44932')
        box(q+Z*2.64,4.24,.427,.095,'2d3542')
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
    for i in range(3):spire(p+Z*(i*.416-1.036),2.74-.32*i,2.7-.32*i,.456,'7c9099',12)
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
        q=p+Z*.164+e*2.04
        spire(q,.028,.026,.412,'4b5e7a',4)
        branch(q+Z*.38,p+Z*.544+direction(TAU*(j+1)/18)*2.04,.025,.026,'7f99ad',4)
    for i in range(10):
        a=i*TAU/10
        box(p+Z*.731+direction(a)*1.611,.131,.347,1.22,'35495b',a)
        box(p+Z*.821+direction(a)*1.688,.046,.139,1.02,'ffe09b',a)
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
        branch(p+axis*1.567,p+Z*4.34+axis*1.078,.052,.063,'765337')
        branch(p+axis*1.376+Z*4.346,p+Z*5.77+axis*.117,.045,.04,'c4855a',5)
        if j%2:
            box(p+axis*1.286+Z*2.23,.097,.406,.663,'594135',t)
            box(p+axis*1.333+Z*2.286,.045,.292,.47,'ffe09b',t)
    for h,r in ((.22,1.551),(1.49,1.398),(3.12,1.225),(4.253,1.128)):
        spire(p+Z*h,r,r,.117,'8b6249',12)
    box(p-Y*1.57,.655,.16,1.363,'623c30')
    for i in range(4):
        box(p+X*(i-1.5)*.134-Y*1.662,.116,.039,1.28,'aa7747')
    for h in (.23,.91):box(p-Y*1.693+Z*h,.588,.073,.112,'604735')
    hub=p+P((0,-1.31,3.6))
    spindles.append(hub)
    group='Rotor0 | Mill sails'
    for i in range(4):
        a=pi*i/2+.617
        d=P((cos(a),0,sin(a)))
        tangent=d.cross(P((0,1,0)))
        branch(hub,hub+d*3.428,.104,.066,'5b4438')
        quad(hub+d*.78,hub+d*3.33,hub+d*3.33+tangent*.619,hub+d*.973+tangent*.477,'ffedc5')
        for j in range(7):
            t=.96+j*.38
            branch(hub+d*t,hub+d*t+tangent*.596,.023,.026,'735443',4)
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
    cottage(point(-22.2,27.8),1.165,.321,'85513b')
    cottage(point(-18.91,24.11),.982,-.126,'5b5f75')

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
    spire(p-Z*.32,.829,.73,.714,'677a74',8)
    spire(p+Z*.396,.66,.015,2.13,'61e2c1',6)
    block(p,.846)
    for i in range(31):
        q=point(roll(-31,-21),roll(-31,-19))
        if bank(q.x,q.y)>.86 and road(q.x,q.y)>1.17:
            boulder(q,roll(.11,.493),pick(['8f847e','828573','706c66']))

SUN=P((-.78,-.34,1)).normalized()

def bake():
    # A single lookup gives the player soft sunlight, footpaths, water depth and skylight.
    def surface(by):
        points=[v for tris in by for a,b,c,_ in tris for v in (a,b,c)]
        return BVHTree.FromPolygons(points,[(i,i+1,i+2) for i in range(0,len(points),3)],all_triangles=True)
    bvh=surface([tris for name,tris in groups.items() if not name.startswith('Rotor')])
    ground=surface([groups['01 | Terraces']])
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
            if title.startswith('Rotor'): surface=199+int(title[5])
            if surface in (160,191) and bvh.ray_cast((a+b+c)/3+SUN*.028,SUN,10)[0] is not None:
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
                inside=bank(x,y)>1.03 and not water(x,y)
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
    print('LAST SHORE',count,'triangles',len(tiles),'tiles',len(accessible),'walkable cells',len(obstacles),'obstacles',OUT.stat().st_size,'bytes')

terrain()
grove()
features()
geology()
landmarks()
headlands()
save()
