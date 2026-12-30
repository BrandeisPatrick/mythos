"""Create the original rigged player model and portable Unity mesh for The Last Shore.
From the repository root run blender -b -t 2 --python-exit-code 1 -P blender/wayfarer.py.
"""
from pathlib import Path
from math import pi, sin, cos, sqrt
import bpy
import gzip
import struct
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'unity/Mythos/Assets/Mythos/Resources/Wayfarer.bytes'
bpy.ops.wm.read_factory_settings(use_empty=True)
V=Vector
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
TAU=2*pi
joints={}
triangles=[]
ink='101325'
coat='1a233b'
weave='293858'
silk='3d5376'
steel='405375'
edge='829abb'
bone='fff4db'
linen='bea993'
gold='d89744'
light='ffe69f'
leather='52313a'
cognac='975339'
skin='f3b98f'
shade='be705e'
hair='1c2946'
root='10162e'
lock='152035'
sheen='25375a'
glint='32496b'
teal='53e2cd'
# The accent material takes its colour from the player's current deck.
flag='c43732'
fold='80262e'
thread='ef6341'
sigil='e5d696'
kinds={flag:1,fold:2,thread:3,skin:4,teal:5,gold:6,light:6,sigil:8,steel:9,edge:9}
# Hair values are relative to the base colour of each rival.
kinds.update(dict.fromkeys([hair,root,lock,sheen,glint],7))

def paint(code):
    # Thin features on the face keep their painted values through a turn.
    kinds[code]=10
    return code

def joint(name,parent,pivot):
    global active
    active=name
    joints[name]=(parent,V(pivot))

def tri(a,b,c,mat,reverse=False):
    a,b,c=V(a),V(b),V(c)
    if (b-a).cross(c-a).length_squared<1e-15: return
    triangles.append((active,(a,c,b) if reverse else (a,b,c),mat))

def quad(a,b,c,d,mat,reverse=False):
    tri(a,b,c,mat,reverse)
    tri(a,c,d,mat,reverse)

def loft(rows,mat,n=12,caps=True):
    # Horizontal ellipses defined by centre, width and depth. Rows run bottom to top.
    rings=[]
    for x,y,z,w,d in rows:
        rings.append([V((x+w*cos(TAU*i/n),y+d*sin(TAU*i/n),z)) for i in range(n)])
    for j in range(1,len(rings)):
        a,b=rings[j-1],rings[j]
        for i in range(n):quad(a[i-1],a[i],b[i],b[i-1],mat if isinstance(mat,str) else mat[j-1])
    if caps:
        for i in range(n):
            tri(V(rows[0][:3]),rings[0][i],rings[0][i-1],mat if isinstance(mat,str) else mat[0])
            tri(V(rows[-1][:3]),rings[-1][i-1],rings[-1][i],mat if isinstance(mat,str) else mat[-1])

def oval(p,size,mat,n=10,m=5):
    x,y,z=V(p);w,d,h=size
    a=[pi*(k/m-.5) for k in range(m+1)]
    loft([(x,y,z+h*sin(t),w*cos(t),d*cos(t)) for t in a],mat,n,False)

def band(points,widths,mat,n=6,flat=1,axis=(0,0,1)):
    # Sweep a circle or a flattened ribbon along a bent path.
    points=[V(v) for v in points]
    a=None
    last=None
    for k,pt in enumerate(points):
        u=(points[min(k+1,len(points)-1)]-points[max(0,k-1)]).normalized()
        if a is None:
            a=V(axis)
            if abs(a.dot(u))>.94: a=X
        a=(a-u*u.dot(a)).normalized()
        b=u.cross(a)
        w=widths[k] if isinstance(widths,(list,tuple)) else widths
        line=[pt+w*(a*cos(TAU*i/n)+b*sin(TAU*i/n)*flat) for i in range(n)]
        for i in range(n):
            if last: quad(last[i-1],last[i],line[i],line[i-1],mat)
            if k==0: tri(pt,line[i],line[i-1],mat)
            if k==len(points)-1: tri(pt,line[i-1],line[i],mat)
        last=line

def jewel(p,w,h,mat):
    p=V(p)
    tips=[p+w*X,p+h*Z,p-w*X,p-h*Z]
    for i in range(4):
        tri(p-Y*(.35*w),tips[i-1],tips[i],mat)
        tri(p+Y*(.25*w),tips[i],tips[i-1],mat)

def frame(p,w,h,mat,r=.007):
    x,y,z=p
    band([(x-w,y,z-h),(x+w,y,z-h),(x+w,y,z+h),(x-w,y,z+h),(x-w,y,z-h)],r,mat,6)

def panel(rows,mat,reverse=False):
    # Each row runs from the facing to the outer seam.
    for j in range(1,len(rows)):
        a,b=rows[j-1],rows[j]
        for i in range(1,len(a)):
            color=mat if isinstance(mat,str) else mat[i-1]
            quad(a[i-1],a[i],b[i],b[i-1],color,reverse)

def badge(center,width,slope,back=False):
    # Both round embroidered crests use the equipped deck in Unity.
    x,y,z=center
    d=1 if back else -1
    def at(a,b,lift=0):
        return V((x+a,y+b*slope+d*lift,z+b))
    base=-.031 if back else -.055
    for i in range(24):
        a,b=i*TAU/24,(i+1)*TAU/24
        def rim(t,r,h):
            return at(width*r*cos(t),width*r*sin(t),h)
        tri(at(0,0),rim(a,1.05,0),rim(b,1.05,0),ink,back)
        quad(rim(a,1.02,0),rim(a,1.1,.003),rim(b,1.1,.003),rim(b,1.02,0),light,back)
        quad(rim(a,1.1,.003),rim(a,1.15,-.012),rim(b,1.15,-.012),rim(b,1.1,.003),gold,back)
        quad(rim(a,1.15,-.012),rim(a,1.15,base),rim(b,1.15,base),rim(b,1.15,-.012),ink,back)
    quad(at(-width,-width,.004),at(width,-width,.004),
         at(width,width,.004),at(-width,width,.004),sigil,back)

def case():
    # The leather field case rides in front of the right hip, tilted with the belt.
    start=len(triangles)
    def box(x,y,z,w,d,h,mat,r=.009):
        contour=[(w-r,d),(r-w,d),(-w,d-r),(-w,r-d),(r-w,-d),(w-r,-d),(w,r-d),(w,d-r)]
        low,high=[],[]
        for a,b in contour:
            low.append((x+a,y+b,z-h))
            high.append((x+a,y+b,z+h))
        for i in range(8):
            tri((x,y,z-h),low[i],low[i-1],mat)
            tri((x,y,z+h),high[i-1],high[i],mat)
            quad(low[i-1],low[i],high[i],high[i-1],mat)

    box(0,.035,.048,.066,.032,.086,leather)
    box(0,0,-.018,.085,.054,.094,ink)
    box(0,-.004,-.022,.083,.055,.079,leather)
    box(0,-.007,-.091,.086,.057,.01,cognac)
    box(0,-.004,.048,.087,.057,.012,gold)
    box(0,0,.076,.069,.041,.024,bone)
    # Visible front card, beveled corners, upper lip and spring clip.
    box(0,-.043,.081,.068,.004,.027,fold,.002)
    box(0,-.047,.082,.061,.003,.022,flag,.001)
    for i in range(3):
        box(0,-.023+.022*i,.101,.067,.002,.001,linen,.001)
    box(-.048,-.006,.077,.013,.06,.038,cognac)
    box(.048,-.006,.077,.013,.06,.038,cognac)
    for s in (-1,1):
        band([(s*.071,-.06,.039),(s*.071,-.06,-.063),
              (s*.06,-.06,-.077),(s*.034,-.06,-.077)],.003,gold,4)
    quad((-.064,-.068,.044),(.064,-.068,.044),(.076,-.067,.064),(-.076,-.067,.064),leather)
    tri((-.071,-.068,.045),(0,-.074,-.027),(.071,-.068,.045),cognac)
    jewel((0,-.073,-.014),.027,.032,gold)
    jewel((0,-.081,-.014),.018,.022,flag)
    def local(p):
        x,y,z=p
        u=x*.96+z*.28
        return V((.187+.902*u-.431*y,-.156+.431*u+.902*y,1.333+.96*z-.28*x))
    for i in range(start,len(triangles)):
        name,points,mat=triangles[i]
        triangles[i]=(name,tuple(local(p) for p in points),mat)

def torso():
    joint('hips',None,(0,0,1.275))
    loft([(0,0,1.163,.17,.102),(0,.004,1.26,.218,.143),
          (0,0,1.348,.218,.146),(0,0,1.431,.177,.125)],'181e34',16)
    loft([(0,0,1.326,.219,.151),(0,0,1.349,.225,.158),(0,0,1.417,.21,.153),
          (0,0,1.434,.202,.147)],[ink,leather,cognac],20)
    frame((-.021,-.161,1.386),.061,.039,gold,.009)
    band([(-.087,-.171,1.37),(-.036,-.173,1.385),(.006,-.17,1.385)],[.009,.006,.003],light,5)
    for s in (-1,1):
        x=s*.108-.012
        band([(x,-.143,1.33),(x,-.148,1.386),(x,-.134,1.442)],.015,ink,6,.55,X)
        oval((x,-.156,1.397),(.009,.006,.009),gold,7,3)
    case()
    joint('chest','hips',(0,0,1.43))
    loft([(0,0,1.365,.19,.126),(0,-.005,1.457,.192,.135),
          (0,.001,1.557,.177,.124),(0,.002,1.638,.196,.134),
          (0,-.006,1.78,.244,.154),(0,-.006,1.871,.265,.158),
          (0,0,1.966,.286,.139),(0,.008,2.031,.212,.114),
          (0,.005,2.082,.099,.084)],coat,20)
    loft([(0,0,2.017,.121,.097),(0,.019,2.116,.09,.084),
          (0,.021,2.171,.074,.077),(0,.015,2.204,.071,.074),
          (0,.014,2.232,.074,.076),(0,.02,2.285,.08,.075)],
         [skin,skin,skin,'de906c',shade],18)

    # Silk waistcoat and a cravat tucked behind the deck brooch.
    panel([[(-w,y,z),(0,y-.013,z),(w,y,z)] for w,y,z in [
        (.048,-.142,1.436),(.058,-.142,1.56),(.103,-.162,1.756),
        (.14,-.168,1.893),(.13,-.154,2.016)]],[weave,silk])
    for s in (-1,1):
        def p(x,y,z):
            return V((s*x,y,z))
        tri(p(0,-.187,1.598),p(.064,-.186,1.796),p(0,-.193,1.842),fold if s<0 else flag,s<0)
        # Pointed cutaway coat with turned ivory facings.
        lapel=[
            [p(.018,-.155,1.463),p(.071,-.144,1.518),p(.154,-.112,1.724)],
            [p(.095,-.169,1.741),p(.113,-.162,1.754),p(.215,-.13,1.838)],
            [p(.121,-.181,1.914),p(.177,-.155,1.889),p(.231,-.124,1.867)]]
        panel(lapel,[silk,bone],s<0)
        panel([[p(.128,-.17,1.885),p(.184,-.146,1.866),p(.211,-.137,1.907)],
               [p(.131,-.154,1.961),p(.19,-.134,1.977),p(.241,-.101,2.011)],
               [p(.139,-.131,2.026),p(.184,-.1,2.077),p(.221,-.062,2.122)]],
              [linen,bone],s<0)
        band([p(.022,-.155,1.459),p(.061,-.161,1.59),p(.091,-.176,1.737),
              p(.119,-.183,1.911),p(.142,-.169,2.008)],
             [.004,.005,.006,.007,.006],gold,5)
        band([p(.063,-.15,1.524),p(.145,-.149,1.692),p(.233,-.126,1.865)],
             [.002,.006,.003],ink,5)
        # Pressed darts, pocket welt and the lower edge of the jacket.
        panel([[p(.055,-.148,1.439),p(.108,-.13,1.435),p(.197,-.08,1.416)],
               [p(.102,-.131,1.605),p(.148,-.107,1.58),p(.184,-.064,1.614)],
               [p(.19,-.127,1.763),p(.212,-.102,1.785),p(.24,-.061,1.798)]],
              [coat,weave],s<0)
        band([p(.104,-.132,1.505),p(.153,-.117,1.529),p(.192,-.073,1.548)],
             [.008,.012,.008],silk,5)
        for i in (0,1):
            oval(p(.064+.029*i,-.153-.002*i,1.489+i*.097),(.013,.008,.013),gold,8,4)
    badge((0,-.207,1.837),.103,.056)

    # A knotted scarf where the mantle joins the neck.
    loft([(0,-.012,1.967,.125,.117),(0,-.022,2.014,.207,.18),
          (0,-.003,2.1,.196,.156),(0,.009,2.15,.151,.128)],[fold,flag,fold],20)
    band([(-.181,-.061,2.083),(-.139,-.137,2.039),(-.07,-.194,2.009),
          (.028,-.201,1.997),(.136,-.155,2.064),(.173,-.086,2.118)],
         [.017,.038,.036,.045,.032,.019],fold,7,.61)
    band([(-.165,-.084,2.119),(-.093,-.162,2.092),(.005,-.18,2.072),
          (.115,-.154,2.092),(.174,-.084,2.134)],
         [.022,.045,.039,.027,.014],flag,8,.64)
    band([(-.16,-.099,2.106),(-.129,-.153,2.114),(-.096,-.173,2.117),
          (-.038,-.191,2.106),(.006,-.192,2.094),(.09,-.17,2.103),(.147,-.129,2.123)],
         [.005,.011,.011,.009,.007,.006,.002],thread,5)
    jewel((-.157,-.154,2.07),.035,.05,gold)
    jewel((-.157,-.163,2.07),.023,.034,teal)

def legs(side,s):
    x=.138*s
    def p(u,y,z):
        return V((x+u*s,y,z))

    joint(side+'thigh','hips',(x,0,1.24))
    trouser='1c243b'
    loft([(x,-.022,.665,.061,.068),(x,-.026,.72,.082,.086),
          (x,-.02,.772,.087,.092),(x,-.015,.79,.091,.103),
          (x,-.01,.818,.09,.097),(x,0,.872,.102,.112),
          (x,.004,1.021,.119,.129),(x-s*.019,.008,1.194,.131,.14),
          (x-s*.027,.004,1.277,.124,.132),(x-s*.032,0,1.327,.102,.084)],
         [ink,trouser,weave,trouser,trouser,trouser,trouser,trouser,trouser],14)
    band([p(.084,-.023,.771),p(.097,-.021,.863),p(.119,-.016,1.029),
          p(.113,-.014,1.18),p(.087,-.019,1.325)],
         [.004,.007,.008,.01,.005],silk,5)
    tri(p(.074,-.081,.829),p(.032,-.118,.865),p(-.021,-.115,.891),weave,s>0)
    if s<0:
        loft([(x,.002,.965,.117,.128),(x,.002,.975,.12,.13),
              (x,.002,1.024,.124,.135),(x,.002,1.034,.121,.133)],
             [ink,leather,ink],16)
        frame((x,-.135,1),.041,.024,gold,.005)
        for j in (-1,1):
            band([p(.068*j,-.113,.957),p(.07*j,-.115,1.038)],.01,ink,5,.6,X)

    joint(side+'shin',side+'thigh',(x,-.025,.711))
    loft([(x,0,.163,.066,.079),(x,0,.324,.073,.081),
          (x,.018,.528,.09,.104),(x,-.005,.608,.082,.095),
          (x,-.019,.655,.079,.088),(x,-.028,.705,.082,.086),
          (x,-.031,.746,.078,.072)],trouser,14)
    # Turned boot tops, a leather tongue, calf seams and ankle straps.
    loft([(x,0,.152,.074,.085),(x,0,.24,.077,.086),
          (x,.004,.274,.08,.088),(x,0,.308,.072,.079),
          (x,.008,.427,.084,.094),(x,.014,.527,.095,.109),
          (x,.004,.59,.089,.098)],[ink,coat,weave,coat,coat,coat],14)
    loft([(x,.007,.544,.101,.112),(x,.004,.568,.106,.114),
          (x,.001,.622,.1,.109),(x,0,.634,.097,.107)],[ink,weave,gold],14)
    top=[p(.098,-.034,.617),p(.06,-.094,.641),p(0,-.123,.679),
         p(-.059,-.094,.641),p(-.094,-.036,.616)]
    panel([[p(.067,-.042,.269),p(.039,-.088,.248),p(0,-.104,.226),
            p(-.039,-.088,.248),p(-.067,-.042,.269)],
           [p(.088,-.045,.5),p(.054,-.096,.478),p(0,-.115,.463),
            p(-.054,-.096,.478),p(-.088,-.045,.5)],top],
          [coat,silk,weave,coat],s>0)
    band(top,[.005,.006,.009,.006,.005],gold,5)
    band([p(.059,-.063,.218),p(.076,-.048,.347),p(.088,-.045,.508),
          p(.096,-.046,.611)],[.002,.005,.008,.004],edge,5)
    band([p(.096,.049,.54),p(.059,.11,.54),p(0,.124,.49),
          p(-.059,.11,.54),p(-.096,.049,.54)],[.003,.007,.01,.007,.003],cognac,5)
    jewel(p(0,-.118,.585),.026,.047,gold)
    jewel(p(0,-.126,.585),.016,.029,flag)
    loft([(x,-.004,.181,.083,.095),(x,-.006,.193,.086,.096),
          (x,-.003,.224,.084,.099)],[ink,leather],14)
    oval(p(.083,-.029,.207),(.009,.018,.018),gold,7,4)

    joint(side+'boot',side+'shin',(x,0,.161))
    # Separate stacked heel, sole and curved vamp. Ground level stays at .001.
    loft([(x,.05,.001,.069,.064),(x,.052,.034,.078,.071)],[ink],10)
    loft([(x,-.138,.001,.087,.131),(x,-.135,.03,.096,.144)],ink,14)
    loft([(x,-.075,.029,.095,.199),(x,-.077,.045,.099,.204),
          (x,-.078,.054,.098,.202),(x,-.08,.082,.095,.198),
          (x,-.06,.116,.086,.158),(x,-.013,.159,.077,.111),
          (x,.006,.211,.072,.086)],[ink,cognac,coat,coat,coat,coat],16)
    for i,y in enumerate((-.197,-.161,-.127)):
        band([p(.058*u,y+.046*u*u,.127+.017*i) for u in (-1,-.5,0,.5,1)],
             [.004,.006,.006,.006,.004],cognac if i!=2 else gold,5)
    toe=[]
    for y,z,w,d in [(-.078,.054,.102,.208),(-.08,.085,.099,.205),
                    (-.071,.104,.096,.187),(-.061,.119,.092,.166)]:
        toe.append([p(w*sin(i*.26),y-d*cos(i*.26),z) for i in range(-4,5)])
    panel(toe,steel,s<0)
    band(toe[-1],.004,gold,5)

def arms(side,s):
    x=.364*s
    def p(u,y,z):
        return V((x+u*s,y,z))
    joint(side+'arm','chest',(.298*s,0,1.955))
    loft([(x,.008,1.521,.064,.067),(x,0,1.578,.082,.081),
          (x,0,1.628,.087,.092),(x-s*.008,.002,1.652,.085,.085),
          (x-s*.009,.002,1.691,.092,.099),(x-s*.016,0,1.764,.095,.105),
          (x-s*.024,.002,1.871,.109,.123),(x-s*.034,.004,1.944,.112,.126),
          (x-s*.049,.009,2.012,.082,.099),(x-s*.079,.011,2.047,.041,.057)],
         [ink,coat,weave,coat,coat,coat,coat,coat,coat],14)
    band([p(.074,-.038,1.591),p(.074,-.047,1.652),p(.082,-.044,1.716),
          p(.078,-.052,1.754)],[.003,.007,.008,.002],silk,5)
    # The calling arm carries the short enamel guard. A band marks the free arm.
    if s<0:
        loft([(x-s*.022,.001,1.808,.117,.131),(x-s*.024,0,1.834,.123,.137),
              (x-s*.029,0,1.894,.119,.136)],[ink,weave],14)
        loft([(x-s*.026,0,1.863,.124,.141),(x-s*.029,0,1.878,.127,.145),
              (x-s*.034,0,1.943,.122,.143),(x-s*.043,0,1.99,.106,.126),
              (x-s*.066,0,2.038,.068,.085),(x-s*.082,0,2.057,.043,.056)],
             [gold,steel,steel,edge,steel],16)
        band([p(-.116,-.097,1.976),p(-.06,-.136,1.946),p(.008,-.139,1.947),
              p(.065,-.093,1.958),p(.076,.025,1.971),p(.041,.112,1.942)],
             [.003,.009,.008,.006,.008,.004],light,5)
        jewel(p(-.003,-.143,1.914),.031,.053,gold)
        jewel(p(-.003,-.151,1.914),.019,.034,flag)
    else:
        loft([(x-s*.014,0,1.735,.101,.112),(x-s*.015,0,1.75,.105,.116),
              (x-s*.02,.002,1.832,.112,.126),(x-s*.022,.002,1.848,.11,.126)],
             [fold,flag,gold],14)
        for i in (0,1):
            band([p(-.038,-.124,1.753+i*.035),p(.004,-.125,1.779+i*.035),
                  p(.039,-.109,1.793+i*.033),p(.066,-.083,1.799+i*.033)],
                 [.002,.009,.01,.003],bone,6,.51)
        band([p(-.147,-.071,2.009),p(-.082,-.082,2.028),p(-.008,-.064,1.998),
              p(.048,-.015,1.962),p(.042,.067,1.958)],
             [.019,.024,.022,.018,.009],weave,7,.43,Y)
        oval(p(-.012,-.081,2.005),(.018,.012,.015),gold,8,4)

    joint(side+'forearm',side+'arm',(x,0,1.59))
    loft([(x,-.111,1.192,.059,.058),(x,-.1,1.281,.061,.065),
          (x,-.082,1.365,.074,.08),(x,-.053,1.459,.088,.092),
          (x,-.025,1.54,.086,.086),(x,-.006,1.599,.081,.08),
          (x,.001,1.633,.061,.061)],[ink,coat,coat,coat,coat,coat],12)
    # Fold back the cuffs over the gloves, with a single painted facing.
    loft([(x,-.107,1.232,.071,.073),(x,-.103,1.254,.078,.08),
          (x,-.097,1.267,.079,.081),(x,-.078,1.363,.087,.09),
          (x,-.074,1.384,.088,.091)],[bone,gold,weave,ink],14)
    band([p(.044,-.166,1.26),p(.048,-.153,1.372),p(.032,-.144,1.464),
          p(.019,-.13,1.506)],[.013,.032,.022,.002],steel if s<0 else silk,6,.42,X)
    for i in range(2):
        oval(p(.053,-.16+i*.007,1.286+i*.042),(.01,.007,.01),gold,7,3)
    band([p(-.048,-.104,1.577),p(-.007,-.117,1.539),p(.054,-.104,1.524),
          p(.079,-.065,1.529)],[.003,.012,.009,.003],weave,5)

    joint(side+'hand',side+'forearm',(x,-.106,1.227))
    loft([(x,-.122,1.074,.033,.057),(x,-.119,1.109,.046,.072),
          (x,-.113,1.154,.048,.066),(x,-.111,1.194,.044,.057),
          (x,-.111,1.238,.055,.056)],ink,10)
    # Relaxed curled fingers. The thumb leads along the inside of the wrist.
    for i,length in enumerate([.111,.109,.096,.076]):
        y=-.174+i*.035
        z=1.111-.005*abs(i-1)
        bend=[.014,.036,.057,.062][i]
        fan=[-.016,-.004,.005,.011][i]
        band([p(.016,y,z+.017),p(.023,y,z-.022),p(.019,y+fan*.39,z-length*.55),
              p(.016-.46*bend,y+fan*.75,z-length*.85),p(.016-bend,y+fan,z-length),
              p(.009-bend,y+fan,z-length+.004)],
             [.013,.019,.017,.015,.013,.006],'182139' if i%2 else '222e49',6)
        oval(p(.036,y,1.104-.006*abs(i-1)),(.011,.012,.015),steel,6,3)
    band([p(-.009,-.145,1.177),p(-.036,-.169,1.138),p(-.048,-.199,1.109),
          p(-.049,-.22,1.086),p(-.04,-.224,1.073)],
         [.017,.028,.021,.017,.007],'1c253e',7)
    band([p(.036,-.168,1.127),p(.047,-.122,1.154),p(.037,-.072,1.164)],
         [.003,.008,.002],gold,5)

def limbs():
    for side,s in (('l',-1),('r',1)):
        legs(side,s)
        arms(side,s)

def head():
    global active
    joint('head','chest',(0,0,2.154))
    # A flatter plane over the cheekbones lets the eye wrap around the temple.
    # The front and back of the jaw follow different curves in profile.
    jaw=[(2.207,.019,-.116,-.086),(2.215,.044,-.133,-.056),
         (2.234,.073,-.146,-.012),(2.257,.098,-.152,.044),
         (2.294,.126,-.156,.093),(2.334,.145,-.157,.139),
         (2.37,.153,-.157,.161),(2.416,.155,-.159,.17),
         (2.464,.156,-.159,.181),(2.51,.149,-.145,.178),
         (2.559,.122,-.102,.15),(2.604,.071,-.045,.098),
         (2.62,.018,.014,.042)]

    def cheek(row,u):
        z,w,front,back=row
        return (back+front)*.5-(back-front)*.5*sqrt(max(0.,1-u*u))*(1+.146*u*u)

    last=None
    for row in jaw:
        z,w,front,back=row
        line=[]
        for i in range(36):
            a=i*TAU/36
            y=cheek(row,sin(a)) if cos(a)>0 else (back+front-(back-front)*cos(a))*.5
            line.append(V((w*sin(a),y,z)))
        if last:
            for i in range(36):
                quad(last[i-1],last[i],line[i],line[i-1],skin)
        else:
            for i in range(36):
                tri((0,-.102,2.205),line[i],line[i-1],shade)
        last=line

    def at(x,z,offset=0):
        z+=2
        for a,b in zip(jaw,jaw[1:]):
            if z<=b[0]:
                t=(z-a[0])/(b[0]-a[0])
                row=[u+t*(v-u) for u,v in zip(a,b)]
                return V((x,cheek(row,x/row[1])-offset,z))

    # Draw the eyes and their reflections directly on the animated skin.
    def swatch(points,color,offset):
        # Slice at the corners and across wide strokes to hug the cheek.
        xs=sorted(set(x for x,z in points))
        for a,b in zip(xs,xs[1:]):
            if b-a<1e-6: continue
            cuts=[]
            for i,(x,z) in enumerate(points):
                u,v=points[i-1]
                if min(x,u)<(a+b)/2<max(x,u):
                    cuts.append((z+(a-x)*(v-z)/(u-x),z+(b-x)*(v-z)/(u-x)))
            cuts.sort(key=sum)
            for (l,r),(h,k) in zip(cuts[::2],cuts[1::2]):
                count=int((b-a)/.012)+1
                for i in range(count+1):
                    t=i/count
                    x=s*(a+(b-a)*t)
                    bottom=at(x,l+(r-l)*t,offset)
                    top=at(x,h+(k-h)*t,offset)
                    if i: quad(low,bottom,top,high,paint(color),s<0)
                    low,high=bottom,top

    def oval_ink(x,z,w,h,color,offset,n=14):
        swatch([(x+w*cos(i*TAU/n),z+h*sin(i*TAU/n)) for i in range(n)],color,offset)

    for s in (-1,1):
        oval((s*.15,-.004,2.34),(.033,.029,.054),skin,10,6)
        oval((s*.168,-.022,2.339),(.014,.013,.031),shade,8,4)
        band([(s*.155,-.033,2.358),(s*.168,-.031,2.373),
              (s*.178,-.025,2.353),(s*.169,-.032,2.321)],
             [.005,.007,.005,.002],skin,5)
        oval((s*.162,-.03,2.303),(.012,.009,.013),light,8,4)
        if s<0:
            band([(s*.161,-.03,2.3),(s*.171,-.031,2.272),(s*.174,-.036,2.25)],
                 [.004,.007,.004],gold,5)
            jewel((s*.174,-.036,2.244),.015,.031,gold)
            jewel((s*.174,-.041,2.245),.011,.025,teal)

        active='lids'
        swatch([(.025,.369),(.047,.386),(.078,.393),(.106,.392),
                (.119,.389),(.109,.369),(.089,.358),(.054,.355)],'fff8eb',.003)
        swatch([(.026,.37),(.05,.388),(.08,.395),(.118,.391),(.11,.381),
                (.083,.383),(.053,.38)],'c9afb0',.005)
        swatch([(.043,.374),(.046,.387),(.066,.392),(.084,.392),(.089,.378),
                (.087,.368),(.079,.359),(.067,.355),(.054,.357),(.046,.363)],'091528',.006)
        oval_ink(.066,.375,.019,.017,'0d5165',.007)
        swatch([(.048,.374),(.056,.372),(.066,.368),(.078,.372),(.084,.376),
                (.08,.364),(.071,.359),(.059,.36),(.052,.365)],'17bcad',.008)
        oval_ink(.066,.379,.009,.012,'081229',.009)
        oval_ink(.056-s*.005,.382,.0057,.0056,'ffffff',.013,10)
        oval_ink(.073,.363,.004,.0027,'bcffe8',.011,8)
        swatch([(.022,.368),(.044,.387),(.074,.396),(.103,.399),(.132,.402),
                (.116,.391),(.11,.379),(.102,.388),(.073,.387),(.046,.381)],'120f22',.012)
        swatch([(.116,.39),(.127,.392),(.103,.382)],'120f22',.012)
        swatch([(.058,.354),(.087,.357),(.108,.367),(.115,.378),
                (.106,.363),(.089,.355)],'703c42',.01)

        active='head'
        swatch([(.042,.401),(.078,.411),(.108,.411),(.074,.409)],'ae6350',.004)
        h=.007 if s>0 else 0
        swatch([(.018,.408+h),(.025,.417+h),(.073,.433+h),(.103,.434),
                (.129,.419),(.101,.427),(.077,.423+h),(.031,.405+h)],'251628',.005)
        swatch([(.092,.345),(.117,.353),(.113,.347)],'df8b73',.003)

    # The small facets of the bridge share the painted finish of the eyes.
    tip=V((0,-.184,2.311))
    for s in (-1,1):
        a,b=at(0,.374),at(.016*s,.317)
        tri(a,at(.012*s,.351),tip,paint('ffd3a8' if s<0 else 'efa681'),s>0)
        tri(at(.012*s,.351),b,tip,paint('ffd3a8' if s<0 else 'd58664'),s>0)
        tri(tip,b,at(0,.303,.002),paint('c77758'),s>0)
    s=1
    swatch([(-.045,.271),(-.024,.271),(-.008,.269),(.02,.269),(.039,.275),(.048,.28),
            (.041,.272),(.02,.266),(-.008,.265),(-.022,.268)],'64313b',.0035)
    swatch([(-.017,.256),(.015,.256),(.004,.253),(-.008,.253)],'da8560',.002)
    swatch([(-.009,.257),(.011,.258),(.005,.256)],'ffdcad',.003)
    hairstyle()


def hairstyle():
    # A high part sweeps into one long fringe, with a short tucked temple opposite.
    loft([(0,.049,2.264,.095,.081),(0,.064,2.315,.143,.132),
          (0,.058,2.416,.173,.157),(0,.023,2.493,.182,.193),
          (0,.024,2.555,.176,.185),(0,.023,2.618,.139,.145),
          (0,.03,2.653,.083,.091),(0,.033,2.665,.019,.027)],
         [root,root,lock,hair,hair,hair,hair],24)
    scalp=V((0,.024,2.46))
    # Each lock is a curved blade with a bevel catching the light on its leading edge.
    def blade(keys,mat=hair,shine=False):
        points=[V((x,y,z+2)) for x,y,z,w in keys]
        curve=[]
        for i in range(len(keys)-1):
            a,b,c,d=[points[max(0,min(j,len(keys)-1))] for j in (i-1,i,i+1,i+2)]
            r,t=keys[i][3],keys[i+1][3]
            curve.append((b,r))
            curve.append(((b+c)*.5625-(a+d)*.0625,(r+t)*.522))
        curve.append((points[-1],0))
        previous=None
        profile=[(1,0),(.5,.38),(-.3,.52),(-.84,.25),(-1,0),(0,-.47)]
        for i,(point,w) in enumerate(curve):
            along=(curve[min(i+1,len(curve)-1)][0]-curve[max(0,i-1)][0]).normalized()
            side=(point-scalp).cross(along).normalized()
            if previous and side.dot(oldside)<0: side=-side
            outward=along.cross(side)
            ring=[point+w*(x*side+y*outward) for x,y in profile]
            if previous:
                for j in range(6):
                    color=mat
                    if j==0 or j==5: color=root if mat==lock else lock
                    if shine and j==2 and i in (3,4): color=glint
                    if shine and j==1 and i in (4,5): color=sheen
                    quad(previous[j-1],previous[j],ring[j],ring[j-1],color)
            previous,oldside=ring,side

    # Nape and swept crown. Vary the length so the locks break into larger groups.
    def offset(r,d,z,w):
        return (r*cos(a)-d*sin(a),.03+r*sin(a)+d*cos(a),z,w)
    for i,h in enumerate([.294,.239,.2,.257,.234,.179,.214,.254,.204,.228,.233,.28]):
        a=-.06+i*(pi+.12)/11
        blade([offset(.06,.048,.616,.048),offset(.135,.039,.545,.071),
               offset(.183,.021,.441,.057),offset(.172,-.01,.338,.044),
               offset(.153,-.053,h,0)],lock if i%3 else hair)
    for i,h in enumerate([.377,.432,.347,.313,.392,.361,.315,.398,.358]):
        a=i*pi/8
        blade([offset(.019,-.014,.633,.046),offset(.104,.014,.632,.062),
               offset(.175,.034,.545,.066),offset(.198,.045,.466,.046),
               offset(.221,.082,h,0)],hair if i%3 else sheen,i%2==0)
    blade([(.075,.025,.6,.061),(.034,.075,.657,.073),(-.035,.118,.689,.056),
           (-.124,.173,.692,.035),(-.202,.222,.667,0)],hair,True)
    blade([(.076,-.038,.604,.041),(.045,.01,.677,.05),(-.021,.052,.717,.032),
           (-.095,.087,.741,.016),(-.135,.09,.768,0)],hair)
    blade([(.109,-.014,.583,.067),(-.017,-.051,.652,.072),(-.119,-.048,.678,.053),
           (-.204,-.009,.68,.024),(-.257,.037,.702,0)],lock,True)
    blade([(.05,.003,.624,.048),(-.062,-.036,.667,.057),(-.144,-.033,.65,.051),
           (-.22,-.022,.598,.024),(-.283,-.006,.587,0)],hair,True)
    blade([(-.07,.077,.601,.05),(.027,.116,.639,.068),(.109,.143,.609,.059),
           (.187,.147,.552,.042),(.258,.161,.528,0)],lock,True)

    # The longer temple lock frames one cheek, leaving the eye in the light.
    for s in (-1,1):
        blade([(.096*s,-.075,.575,.061),(.165*s,-.095,.505,.057),
               (.171*s,-.091,.424,.049),(.157*s,-.094,.363,.029),
               (.136*s,-.098,.315 if s>0 else .257,0)],lock)
        blade([(.109*s,-.025,.596,.053),(.173*s,-.057,.538,.055),
               (.188*s,-.044,.463,.04),(.175*s,-.051,.406,.032),
               (.19*s,-.052,.332,0)],hair,True)
    blade([(.111,-.029,.608,.049),(.04,-.096,.633,.067),(-.058,-.144,.588,.071),
           (-.147,-.138,.51,.055),(-.209,-.097,.408,0)],hair,True)
    blade([(.072,-.035,.612,.043),(.032,-.121,.613,.06),(-.048,-.181,.553,.067),
           (-.119,-.171,.452,.041),(-.16,-.142,.317,0)],sheen,True)
    blade([(.056,-.058,.592,.049),(.023,-.142,.565,.065),(-.047,-.179,.486,.057),
           (-.084,-.186,.433,.026),(-.121,-.176,.381,0)],lock)
    blade([(.083,-.069,.597,.043),(.046,-.146,.568,.057),(-.011,-.188,.509,.052),
           (-.03,-.196,.454,.032),(-.026,-.182,.373,0)],hair,True)
    blade([(.077,-.129,.555,.022),(.061,-.173,.515,.031),(.012,-.195,.477,.024),
           (-.002,-.203,.424,0)],sheen)
    blade([(.062,-.067,.608,.03),(.083,-.13,.554,.048),(.1,-.149,.498,.036),
           (.087,-.175,.444,0)],lock)
    blade([(.022,-.015,.615,.058),(.09,-.077,.604,.071),(.129,-.121,.552,.062),
           (.132,-.133,.489,.045),(.117,-.142,.399,0)],hair,True)
    blade([(.025,.003,.633,.049),(.103,-.028,.616,.057),(.174,-.055,.559,.046),
           (.196,-.085,.487,.026),(.198,-.095,.414,0)],sheen)
    for i in (0,1):
        band([(.127,-.156-.005*i,2.448+i*.019),(.14,-.151-.008*i,2.454+i*.019),
              (.159,-.139,2.47+i*.019),(.184,-.12,2.501+i*.019),(.201,-.089,2.516+i*.019)],
             [.002,.005,.006,.005,.002],light if i else gold,6)

def cloth():
    # Two independent coat skirts open over the stride.
    for name,s in [('l',-1),('r',1)]:
        joint(name+'tail','hips',(s*.12,.13,1.39))
        rows=[]
        for t,(x,y,z,w,d) in enumerate([
            (.104,.144,1.407,.119,.171),(.143,.17,1.248,.129,.168),
            (.206,.226,1.041,.172,.133),(.258,.301,.807,.187,.105),
            (.314,.393,.569,.199,.096),(.354,.499,.388,.198,.085)]):
            row=[]
            for i,u in enumerate([-1,-.48,0,.61,.9,1]):
                drop=[.195,.081,0,.123,.184,.196][i]*(t/5)**3
                pleat=[0,.039,-.016,.024,.005,0][i]
                row.append(V((s*(x+u*w),y+pleat-d*max(0,u)**2,z+drop)))
            rows.append(row)
        panel(rows,[ink,coat,weave,coat,silk],s<0)
        band([row[-1] for row in rows],.007,gold,5)
        band(rows[-1],.008,light,5)
        band([row[3] for row in rows[1:]],[.002,.006,.008,.012,.005],silk,5)

    # Leave a flat area between the folds for the sewn crest.
    joint('mantle','chest',(0,.112,2.046))
    slope=-.284
    def depth(z):
        return .325+slope*(z-1.494)
    rows=[]
    for j,(w,h,shift) in enumerate([
            (.165,2.126,0),(.277,2.032,0),(.361,1.961,0),(.355,1.804,0),
            (.391,1.687,0),(.413,1.494,0),(.435,1.255,0),
            (.482,1.042,.022),(.539,.781,.076)]):
        row=[]
        for i,u in enumerate([-1,-.941,-.836,-.742,-.648,-.432,0,.432,.648,.742,.836,.941,1]):
            k=abs(i-6)
            hem=max(0,(j-6)/2)**2
            shoulder=max(0,1-j/3)
            z=h+hem*[0,.122,.205,.228,.188,.158,.12][k]-.039*shoulder*u*u-.075*hem*u
            y=depth(z)-shoulder*(.026+.045*u*u)
            y+=[0,0,0,-.026,.005,-.058,-.1][k]*(1-.69*shoulder)
            y+=hem*(.084*sin(7*u-.6)+.075)
            row.append(V((u*w+shift,y,z)))
        rows.append(row)
    panel(rows,[coat,flag,fold,flag,flag,flag,flag,flag,flag,fold,flag,coat])
    # Dark lining, bound edges and an inset hem follow the same folds.
    lining=[[v-.015*Y for v in line] for line in rows]
    panel(lining,[gold,fold,fold,fold,fold,fold,fold,fold,fold,fold,fold,gold],True)
    panel([rows[-1],lining[-1]],gold)
    for i in (0,12):
        panel([[a[i],b[i]] for a,b in zip(rows,lining)],coat,i==12)
        band([line[i] for line in rows],.009,gold,5)
        band([line[1 if i==0 else 11] for line in rows],.004,light,4)
    band(rows[-1],.011,gold,6)
    band([a.lerp(b,.14)+Y*.006 for a,b in zip(rows[-1],rows[-2])],.006,light,5)
    badge((0,depth(1.494)+.018,1.494),.194,slope,True)
    for s in (-1,1):
        # Short folded wings echo the shape of the coat facings.
        def p(x,z):
            return V((s*x,depth(z)+.009,z))
        for j in range(2):
            a=p(.199+j*.013,1.575-.064*j)
            b=p(.237+j*.009,1.594-.068*j)
            c=p(.262+j*.007,1.684-.095*j)
            d=p(.19+j*.02,1.548-.071*j)
            tri(a,b,c,light,s<0)
            tri(a,d,b,gold,s<0)
        band([p(.048,1.285),p(.023,1.216),p(0,1.167)],
             [.005,.012,.001],gold,4,.5,X)
    # The scarf overlaps a turned yoke fastened to both shoulders.
    yoke=[]
    for width,y,z,dip in [(.135,.117,2.127,0),(.224,.177,2.087,.041),
                           (.262,.208,2.053,.085),(.293,.227,2.012,.096),
                           (.287,.214,2.003,.114)]:
        yoke.append([V((width*u,y-.107*u*u,z-dip*(1-abs(u)))) for u in (-1,-.61,0,.61,1)])
    panel(yoke[:4],flag)
    panel(yoke[3:],fold)
    for i in (0,4):
        band([row[i] for row in yoke],[.015,.012,.009,.009,.004],fold,6)
    band(yoke[2],[.003,.005,.006,.005,.003],thread,5)
    joint('ribbon','chest',(-.148,.083,2.041))
    loft([(-.161,.096,2.013,.059,.055),(-.183,.105,2.079,.073,.08),
          (-.161,.115,2.149,.039,.048)],[fold,flag],10)
    def streamer(keys,colors,split):
        lines=[]
        for i,(x,y,z,w,twist) in enumerate(keys):
            row=[]
            for u in (-1,-.66,0,.76,1):
                slit=split*(1-abs(u)) if i==len(keys)-1 else 0
                row.append(V((x+slit,y+twist*u+.014*(1-u*u)-slit,z+u*w)))
            lines.append(row)
        inner=[[p-.009*Y for p in row] for row in lines]
        panel(lines,colors,True)
        panel(inner,colors)
        panel([inner[-1],lines[-1]],fold)
        for i in (0,4):
            panel([[a[i],b[i]] for a,b in zip(inner,lines)],colors[i-1],i==4)
        band([row[-1] for row in lines],.005,thread,5)
    streamer([(-.156,.108,2.081,.038,.013),(-.241,.164,2.13,.063,.012),
              (-.323,.225,2.17,.074,.019),(-.409,.287,2.186,.082,.025),
              (-.49,.342,2.174,.082,.031),(-.564,.389,2.141,.078,.045),
              (-.633,.441,2.093,.072,.054),(-.703,.498,2.049,.067,.047),
              (-.782,.566,2.025,.066,.026),(-.856,.634,2.016,.071,.009),
              (-.929,.697,2.027,.077,-.009),(-1.02,.77,2.06,.076,-.017)],
             [fold,flag,flag,thread],.054)
    streamer([(-.178,.119,2.068,.041,.017),(-.312,.242,2.08,.052,.025),
              (-.411,.31,2.061,.048,.012),(-.502,.383,2.006,.046,-.008),
              (-.61,.482,1.916,.043,-.019),(-.692,.571,1.874,.039,-.011),
              (-.801,.657,1.856,.047,.002)],[fold,fold,flag,flag],.043)


torso()
head()
limbs()
cloth()
joint('lids','head',(0,-.16,2.348))

def rgb(code):
    return tuple(int(code[i:i+2],16) for i in (0,2,4))

def save():
    names=list(joints)
    vertices=[]
    ids={}
    faces=[]
    colors=[]
    groups=[]
    for name,corners,code in triangles:
        indices=[]
        for point in corners:
            key=(name,point.to_tuple(6))
            if key not in ids:
                ids[key]=len(vertices)
                vertices.append(tuple(point))
                groups.append(names.index(name))
            indices.append(ids[key])
        if len(set(indices))==3:
            faces.append(indices)
            colors.append(code)
    mesh=bpy.data.meshes.new('Wayfarer')
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    obj=bpy.data.objects.new('Wayfarer',mesh)
    bpy.context.scene.collection.objects.link(obj)
    palette=list(dict.fromkeys(colors))
    for code in palette:
        mat=bpy.data.materials.new({flag:'Cloak',fold:'Cloak folds',thread:'Scarf'}.get(code,code))
        mat.diffuse_color=(*( (v/255.)**2.2 for v in rgb(code)),1)
        mesh.materials.append(mat)
    for f,code in zip(mesh.polygons,colors):
        f.material_index=palette.index(code)
    rig=bpy.data.armatures.new('Traveller')
    actor=bpy.data.objects.new('Traveller',rig)
    bpy.context.scene.collection.objects.link(actor)
    bpy.context.view_layer.objects.active=actor
    actor.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for i,(name,(parent,pivot)) in enumerate(joints.items()):
        b=rig.edit_bones.new(name)
        b.head=pivot
        kids=[v for q,v in joints.values() if q==name]
        b.tail=kids[0] if kids else pivot+Z*.15
        if parent: b.parent=rig.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for i,name in enumerate(names):
        g=obj.vertex_groups.new(name=name)
        g.add([j for j,q in enumerate(groups) if q==i],1.0,'REPLACE')
    obj.modifiers.new('Armature','ARMATURE').object=actor
    obj.parent=actor
    actor.hide_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
                space.region_3d.view_location=(0,0,1.38)
                space.region_3d.view_distance=4.25
                space.region_3d.view_rotation=V((-.32,1,-.12)).to_track_quat('-Z','Y')
    bpy.ops.object.camera_add(location=(1.4,-6,2.32))
    cam=bpy.context.object
    cam.rotation_euler=(Z*1.38-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=3.21
    bpy.context.scene.camera=cam
    bpy.ops.object.light_add(type='SUN',location=(-4,-3,6))
    bpy.context.object.rotation_euler=(.44,-.61,-.28)
    bpy.context.object.data.energy=2.1
    (ROOT/'build').mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'build/Wayfarer.blend'),compress=True)
    assert len(vertices)<65535
    with OUTPUT.open('wb') as f,gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as archive:
        archive.write(struct.pack('<BHI',len(names),len(vertices),len(faces)))
        for name,(parent,pivot) in joints.items():
            archive.write(struct.pack('<Bb3f',len(name),names.index(parent) if parent else -1,*pivot))
            archive.write(name.encode('ascii'))
        for v,b in zip(mesh.vertices,groups):
            archive.write(struct.pack('<3f3hB',*v.co,*(round(q*32767) for q in v.normal),b))
        for indices,code in zip(faces,colors):
            kind=kinds.get(code,0)
            archive.write(struct.pack('<3H4B',*indices,*rgb(code),kind))
    print('WAYFARER',len(vertices),'vertices',len(faces),'faces',len(names),'bones',OUTPUT.stat().st_size,'bytes')

save()
