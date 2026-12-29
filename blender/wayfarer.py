"""Create the original rigged player model and portable Unity mesh for The Last Shore.
From the repository root run blender -b -t 2 --python-exit-code 1 -P blender/wayfarer.py.
"""
from pathlib import Path
from math import pi, sin, cos, sqrt, exp
import bpy
import gzip
import random
import struct
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'unity/Mythos/Assets/Mythos/Resources/Wayfarer.bytes'
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(4518)
V=Vector
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
TAU=2*pi
joints={}
triangles=[]
ink='101325'
steel='435474'
edge='879cbe'
bone='ebe6d5'
gold='e9af51'
light='ffe599'
leather='633e36'
skin='edb184'
shade='bc7256'
hair='19243f'
teal='5be4d6'
coat='212f49'
# The accent material takes its colour from the player's current deck.
flag='c43732'
fold='80262e'
thread='ef6341'
sigil='e5d696'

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

def torso():
    joint('hips',None,(0,0,1.275))
    loft([(0,0,1.159,.192,.116),(0,0,1.28,.231,.146),(0,0,1.42,.199,.119)],coat,16)
    loft([(0,0,1.33,.238,.165),(0,0,1.348,.24,.166),(0,0,1.432,.22,.154),(0,0,1.443,.216,.153)],[gold,leather,gold],16)
    frame((0,-.161,1.385),.072,.042,light,.009)
    jewel((0,-.166,1.385),.039,.033,gold)
    for s in (-1,1):
        for i in range(4):
            a=.43+i*.64
            oval((s*.23*sin(a),-.159*cos(a),1.39),(.012,.012,.012),gold,6,3)
        x=s*.23
        loft([(x,-.059,1.14,.065,.051),(x,-.059,1.164,.087,.083),
              (x,-.059,1.298,.087,.082),(x,-.059,1.326,.076,.07)],[ink,leather,'88503a'],8)
        band([(x,-.12,1.33),(x,-.146,1.258),(x,-.144,1.22)],[.059,.062,.024],'a26040',6,.2,(1,0,0))
        oval((x,-.154,1.238),(.015,.009,.015),light,7,3)
    # Sheathed sabre on a slant across the far hip.
    a=V((.318,-.181,1.55)); d=V((.16,.68,-.713)).normalized()
    band([a,a+d*.16,a+d*1.00,a+d*1.205],[.054,.053,.041,.008],ink,8,.56)
    for f in (.0,.13,.91,1.01):
        band([a+d*f,a+d*(f+.033)],.058 if f<.3 else .042,gold,8,.62)
    band([a-d*.326,a],[.034,.039],leather,9)
    for i in range(6):
        q=a-d*(.068+.042*i)
        band([q,q+d*.014],.04,ink,8)
    band([a+X*(-.135),a,a+X*.135],[.018,.03,.018],gold,7)
    oval(a-d*.342,(.052,.05,.066),gold,9,4)
    jewel(a-d*.342-Y*.05,.022,.036,teal)
    joint('chest','hips',(0,0,1.43))
    loft([(0,0,1.385,.207,.14),(0,0,1.53,.196,.135),(0,-.012,1.79,.267,.172),
          (0,0,1.95,.299,.15),(0,0,2.04,.216,.124),(0,0,2.069,.105,.097)],coat,16)
    loft([(0,0,1.98,.119,.106),(0,.006,2.13,.095,.082),(0,.013,2.26,.104,.094)],skin,14)
    # Two enamelled chest plates, a linen placket and an off-centre cross belt.
    quad((-.07,-.158,1.51),(.061,-.158,1.51),(.116,-.158,1.945),(-.104,-.158,1.945),bone)
    for s in [-1,1]:
        pts=[(s*.016,-.198,1.818),(s*.187,-.176,1.78),(s*.283,-.097,1.877),
             (s*.244,-.119,2.013),(s*.069,-.167,1.982)]
        for i in range(5): tri((s*.123,-.21,1.914),pts[i-1],pts[i],steel,s<0)
        band(pts[:3],.012,edge)
        band(pts[2:]+pts[:1],.01,gold)
        # An engraved wing sits proud of the breastplate.
        for j in range(3):
            p=V((s*(.075+j*.019),-.219+j*.004,1.892-j*.021))
            q=V((s*(.204+j*.017),-.18+j*.008,1.986-j*.026))
            tri(p,q,p+X*s*.043-Z*.013,light if j==0 else gold,s>0)
        for i in range(3):
            a=V((s*.041,-.175-i*.008,1.531+i*.083))
            b=V((s*(.192+i*.022),-.087,1.543+i*.085))
            band([a,(a+b)*.5-Y*.02,b],[.041,.049,.041],steel,5,.49)
            oval(a-Y*.021,(.01,.009,.011),gold,6,3)
    strap=[(-.202,-.138,1.42),(-.125,-.188,1.58),(.012,-.218,1.784),(.166,-.213,1.953),(.222,-.117,2.024)]
    band(strap,.041,leather,6,.38,(1,0,0))
    for q in [-1,1]:band([V(t)+X*.026*q-Y*.012 for t in strap],.004,'d29357',4)
    frame((.05,-.237,1.827),.039,.034,gold,.007)
    # Stitching and two rows of rivets follow the leather, even as the torso turns.
    for a,b in zip(strap,strap[1:]):
        for i in (1,3,5):
            q=V(a).lerp(V(b),i/6)-Y*.018
            oval(q,(.006,.006,.006),light,5,2)
    loft([(0,-.009,1.994,.188,.168),(0,-.022,2.042,.226,.19),
          (0,-.012,2.095,.184,.155),(0,.007,2.145,.16,.13)],[fold,flag,thread],16)
    for i in range(2):
        band([(-.185,-.11,2.063+i*.044),(-.041,-.214,2.005+i*.036),(.175,-.133,2.069+i*.036)],
             [.023,.021,.025],flag if i else fold,6,.53)
    jewel((-.132,-.199,2.046),.063,.076,gold)
    jewel((-.132,-.224,2.046),.041,.051,teal)

def limbs():
    for side,s in (('l',-1),('r',1)):
        x=.138*s
        joint(side+'thigh','hips',(x,0,1.24))
        loft([(x,-.025,.695,.101,.098),(x,-.01,.78,.119,.115),(x,.01,1.015,.135,.143),
              (x,0,1.224,.14,.137),(x,0,1.311,.111,.10)],'292b40',12)
        loft([(x,0,.905,.131,.143),(x,0,.96,.136,.148)],leather,12)
        frame((x,-.149,.932),.052,.027,gold,.005)
        for j in (-1,1):
            band([(x+j*.107,-.094,.93),(x+j*.124,-.077,1.04),(x+j*.118,-.09,1.17)],
                 [.003,.009,.004],steel,5)
        joint(side+'shin',side+'thigh',(x,-.025,.711))
        loft([(x,.006,.132,.088,.102),(x,0,.249,.086,.091),(x,0,.54,.104,.122),
              (x,-.025,.68,.106,.10),(x,-.027,.758,.098,.109)],[ink,'503936',leather,ink],10)
        loft([(x,-.021,.23,.094,.089),(x,-.019,.49,.108,.111),(x,-.043,.604,.116,.103)],[steel,steel],9)
        for z in (.267,.55):loft([(x,-.019,z,.115,.131),(x,-.018,z+.036,.116,.132)],leather,10)
        band([(x,-.117,.222),(x,-.147,.54),(x,-.14,.642)],[.012,.025,.01],edge,5,.4,(1,0,0))
        oval((x,-.103,.708),(.118,.079,.13),steel,9,5)
        jewel((x,-.181,.701),.064,.088,gold)
        jewel((x,-.192,.712),.045,.061,ink)
        jewel((x,-.204,.712),.023,.034,flag)
        for sign in (-1,1):
            band([(x+sign*.029,-.156,.315),(x+sign*.078,-.126,.56),
                  (x+sign*.09,-.132,.611)],[.002,.008,.002],gold,4)
        joint(side+'boot',side+'shin',(x,0,.161))
        loft([(x,-.062,.001,.106,.183),(x,-.078,.052,.116,.204),(x,-.079,.107,.111,.202),
              (x,-.038,.168,.092,.146),(x,0,.212,.087,.102)],[ink,'392736',leather,leather],12)
        loft([(x,-.139,.063,.117,.151),(x,-.141,.106,.113,.149),(x,-.127,.138,.086,.115)],
             [steel,edge],12)
        band([(x-.095,-.189,.118),(x,-.206,.164),(x+.095,-.189,.118)],.011,gold)
        x=.364*s
        joint(side+'arm','chest',(.298*s,0,1.955))
        loft([(x,0,1.545,.087,.088),(x*.964,0,1.762,.111,.113),(x*.91,0,1.95,.122,.122)],coat,11)
        loft([(x*.949,0,1.796,.141,.141),(x*.949,0,1.826,.15,.156),
              (x*.929,0,1.968,.144,.174),(x*.91,0,2.028,.098,.122),
              (x*.867,0,2.066,.048,.059)],[gold,steel,edge,steel],11)
        for i in range(2):
            band([(x*1.26,-.015,1.844+i*.065),(x*1.21,-.099,1.861+i*.063),(x*.967,-.165,1.852+i*.058)],.009,gold,5)
        jewel((x,-.169,1.913),.042,.067,gold)
        jewel((x,-.183,1.916),.026,.044,flag)
        band([(x*.61,-.109,1.94),(x*.86,-.177,1.978),(x*1.16,-.16,1.967),
              (x*1.31,-.062,1.927)],[.008,.011,.009,.006],light,5)
        for u in (-1,1):
            oval((x+.062*u,-.158,1.855),(.011,.011,.011),gold,7,3)
        # A separate lower lame wraps the sleeve below the pauldrons.
        loft([(x*.978,0,1.704,.126,.121),(x*.969,0,1.729,.136,.132),
              (x*.955,0,1.811,.117,.118)],[edge,steel],12)
        joint(side+'forearm',side+'arm',(x,0,1.59))
        loft([(x,-.113,1.198,.071,.071),(x,-.098,1.292,.079,.084),(x,-.05,1.49,.099,.094),
              (x,-.019,1.595,.094,.092),(x,-.003,1.661,.075,.07)],[ink,steel,leather,coat],10)
        for z,y in [(1.221,-.108),(1.46,-.056)]:
            loft([(x,y,z,.096,.091),(x,y,z+.032,.096,.091)],gold,10)
        band([(x,-.19,1.24),(x,-.18,1.365),(x,-.14,1.485)],[.023,.047,.024],edge,5,.45,(1,0,0))
        joint(side+'hand',side+'forearm',(x,-.106,1.227))
        oval((x,-.112,1.154),(.071,.068,.098),ink)
        for j in range(4):
            xx=x+(j-1.5)*.029
            oval((xx,-.171,1.161),(.015,.013,.026),steel,6,3)
            band([(xx,-.166,1.17),(xx,-.179,1.106),(xx,-.147,1.063),(xx,-.11,1.07)],
                 [.018,.019,.017,.014],'624139',6)
        band([(x-.056*s,-.116,1.183),(x-.077*s,-.154,1.149),(x-.056*s,-.19,1.125)],.024,leather)

def head():
    global active
    joint('head','chest',(0,0,2.154))
    profile=[
        (0,-.078,2.161,.045,.047),(0,-.04,2.19,.088,.104),
        (0,-.009,2.24,.135,.149),(0,0,2.32,.171,.165),(0,.01,2.4,.181,.172),
        (0,.016,2.49,.19,.176),(0,.024,2.558,.167,.152),(0,.02,2.61,.107,.099),
        (0,.019,2.623,.035,.044)]
    loft(profile,skin,36)
    for s in [-1,1]:
        oval((s*.163,-.006,2.303),(.039,.034,.067),skin)
        oval((s*.183,-.03,2.301),(.014,.014,.039),shade,7,4)
        oval((s*.179,-.028,2.25),(.014,.013,.018),gold,8,4)
        if s<0:
            jewel((s*.18,-.033,2.21),.019,.04,teal)
            band([(s*.18,-.034,2.252),(s*.18,-.034,2.177)],.004,gold,5)
            jewel((s*.18,-.036,2.173),.009,.015,light)
        # A slight warm shadow below the fringe, plus a reflected cheek light.
        for j in range(3):
            x=.099+.011*j
            band([(s*x,-.171+.42*x*x/.18,2.321),
                  (s*(x+.007),-.17+.42*x*x/.18,2.329)],[.0016,.0006],'cd876c',4)
        # Eyes painted over a curved mask, with raised eyelid, lash and catch light.
        active='lids'
        def eye(x,z,t=0):
            return V((s*x,-.170+.43*x*x/.18-t,z))
        def lens(cx,cz,rx,rz,t,mat,n=14):
            edge=[eye(cx+rx*cos(i*TAU/n),cz+rz*sin(i*TAU/n),t) for i in range(n)]
            for i in range(n):
                tri(eye(cx,cz,t),edge[i-1],edge[i],mat,s<0)
        outer=[(.024,2.353),(.056,2.376),(.1,2.383),(.137,2.387),
               (.122,2.348),(.089,2.337),(.055,2.337)]
        for i in range(len(outer)):
            tri(eye(.081,2.355,.004),eye(*outer[i-1],.004),eye(*outer[i],.004),'fff5d9',s>0)
        lens(.078,2.358,.027,.025,.008,ink)
        lens(.078,2.357,.024,.023,.009,'1f6068')
        lens(.077,2.35,.020,.014,.011,'46c4ad')
        lens(.079,2.361,.012,.018,.013,'0c1928')
        lens(.068,2.367,.008,.007,.016,'fff9ec',10)
        lens(.089,2.348,.004,.003,.016,'b4ffdd',8)
        band([eye(x,z,.014) for x,z in [(.023,2.352),(.052,2.374),(.091,2.381),(.123,2.38),(.147,2.395)]],
             [.002,.006,.008,.009,.0008],ink,5,.7)
        band([eye(.055,2.337,.011),eye(.102,2.341,.011),eye(.127,2.353,.01)],[.001,.002,.004],'6d3832',5)
        active='head'
        band([eye(.024,2.394,.008),eye(.078,2.413,.009),eye(.112,2.421,.011),eye(.137,2.411,.009)],
             [.006,.012,.009,.001],hair,5,.69)
    # Nose, lip and chin shadows.
    for s in (-1,1):
        tri((0,-.169,2.344),(s*.025,-.163,2.295),(0,-.202,2.292),'ffd098' if s<0 else 'd58c63',s<0)
        tri((0,-.202,2.292),(s*.023,-.164,2.294),(0,-.171,2.281),shade,s<0)
    band([(-.048,-.154,2.254),(-.008,-.164,2.249),(.019,-.161,2.25),(.044,-.156,2.256)],
         [.001,.004,.003,.001],'713e39',5)
    band([(-.017,-.16,2.235),(.015,-.159,2.235)],[.002,.001],'ffcf9e',5)
    # A travel mask follows the jaw rather than the scarf joint.
    for s in (-1,1):
        a=V((0,-.206,2.299))
        b=V((s*.102,-.150,2.279))
        c=V((s*.173,-.041,2.31))
        d=V((s*.124,-.071,2.191))
        e=V((0,-.153,2.135))
        f=V((s*.067,-.174,2.223))
        tri(a,b,f,coat,s>0)
        tri(a,f,e,steel,s>0)
        tri(b,c,f,ink,s>0)
        tri(c,d,f,coat,s>0)
        tri(d,e,f,ink,s>0)
        band([a,b,c],[.004,.005,.002],edge,4)
        band([b,f,e],[.004,.006,.002],gold,4)
        for j in range(3):
            u=a.lerp(e,.29+j*.106)-Y*.007
            v=f.lerp(b,.48-j*.149)-Y*.011
            band([u,v],[.003,.005],ink,4)
    # A short back, temple locks and a swept forelock, each formed by tapered blades.
    loft([(0,.076,2.267,.157,.111),(0,.07,2.394,.208,.155),(0,.031,2.477,.219,.205),
          (0,.04,2.581,.19,.18),(0,.044,2.652,.131,.123),(0,.039,2.679,.044,.059)],hair,20)
    for i in range(21):
        a=-.08+i*(pi+.16)/20
        direction=V((cos(a),sin(a),0))
        side=V((-sin(a),cos(a),0))
        p=V((0,.039,2.615))+direction*.081
        end=V((0,.029,rng.uniform(2.142,2.29)))+direction*rng.uniform(.18,.237)+side*.035
        band([p,p+direction*.121-Z*.10,p+direction*.134-Z*.22,end],
             [.041,.078,.058,.001],rng.choice([ink,hair,'233454','1d2946']),5,.66,side)
    for s in [-1,1]:
        for i in range(3):
            y=-.077+i*.044
            band([(s*.133,y,2.594),(s*.185,y-.015,2.474),(s*.16,y-.016,2.365),(s*(.138+i*.019),y-.02,2.273-i*.023)],
                 [.055,.056,.032,.001],hair,6,.75,(0,1,0))
    for i in range(9):
        x=-.175+i*.042
        last=(.327,.411,.354,.417,.312,.401,.383,.328,.439)[i]
        root=V((x*.43+.067,-.032,2.631))
        mid=V((x+.015,-.162+abs(x)*.18,2.567+.02*cos(i)))
        bend=V((x-.031,-.197+.29*abs(x),2.473))
        tip=V((x-.071 if i<5 else x+.022,-.204+.29*abs(x),2+last))
        if i==0: tip=V((-.212,-.096,2.279))
        if i==8: tip=V((.198,-.106,2.323))
        band([root,mid,bend,tip],[.047,.06,.044,.0007],rng.choice([hair,'24385b','192641','19233e']),6,.54,(1,0,0))
        if i%2:
            band([mid-Y*.035,bend-Y*.023,tip.lerp(bend,.46)-Y*.013],[.001,.007,.0006],'3b6189',4,.44,(1,0,0))
    for i in range(7):
        s=(-1 if i%2 else 1)
        x=rng.uniform(.03,.175)*s
        p=V((x*.44,.021,2.608))
        q=V((x,.105,2.696+abs(x)*.21))
        end=V((x*1.54,.198,2.684+abs(x)*.17))
        band([p,q,end],[.066,.047,.001],rng.choice([hair,'1d3255',ink]),5,.73,(1,0,0))
    # Loose swept strands and a fine highlight crossing the crown.
    for i in range(6):
        x=-.126+i*.054
        a=V((x*.42+.04,-.073,2.623))
        b=V((x,-.186+abs(x)*.17,2.566+.012*cos(4*i)))
        q=V((x-.022,-.215+.21*abs(x),2.506))
        ribbon=[a,b,q]
        band(ribbon,[.001,.009,.0006],'42658d' if i%2 else '365882',5,.43,(1,0,0))
    for i in range(2):
        band([(.024,.032,2.643),(-.039,.012,2.743+i*.013),(-.117,.003,2.753),
              (-.164-i*.043,.013,2.719-i*.073)],[.02,.018,.011,.001],hair,5,.55,(0,1,0))
    for i in (0,1):
        q=V((.171,-.15,2.461+i*.032))
        band([q-X*.045-Z*.014,q,q+X*.027+Z*.041],[.003,.006,.003],gold,6)

def cloth():
    # Two articulated coat tails and a narrower second layer behind the shoulders.
    for name,sign in [('l',-1),('r',1)]:
        joint(name+'tail','hips',(sign*.12,.13,1.39))
        tails=[(.118,.111,1.394,.122),(.161,.169,1.199,.16),(.214,.273,.9,.205),(.246,.374,.516,.206)]
        ends=[]
        for k,(x,y,z,w) in enumerate(tails):
            ends.append([V(((x+u*w)*sign,y-.14*u*u+.045*cos(u*7),z+(.123*abs(u) if k==3 else 0))) for u in [-1,-.4,.0,.4,1]])
        for k in range(3):
            a,b=ends[k],ends[k+1]
            for i in range(1,len(a)):
                quad(a[i-1],a[i],b[i],b[i-1],coat if i%2 else ink,sign<0)
        band([row[4] for row in ends],.015,gold,5)
        band(ends[-1],.014,gold,5)
    joint('mantle','chest',(0,.112,2.046))
    rows=[]
    for scale,y,z in [(.26,.13,2.079),(.364,.195,1.946),(.331,.249,1.713),(.368,.352,1.28),(.431,.431,.903)]:
        row=[]
        for i in range(11):
            u=(i-5)/5
            row.append(V((u*scale,y+.039*sin(3*pi*u)-.077*u*u,z+.13*u*u+(.078*sin(i*1.92) if z<1 else 0))))
        rows.append(row)
    for j in range(1,len(rows)):
        for i in range(1,11):
            a,b=rows[j-1],rows[j]
            quad(a[i-1],a[i],b[i],b[i-1],fold if i in [2,6,9] else flag)
    for side in [0,10]:band([r[side] for r in rows],.012,gold,5)
    band(rows[-1],.015,gold,5)
    # A deck badge sewn into a gold sun on the back of the travelling cloak.
    q=V((0,.379,1.494))
    for i in range(4):
        for j in range(4):
            def at(a,b):
                x=(a-2)*.097
                z=(b-2)*.097
                return q+V((x,.011-.245*z+.018*sin(18*x)-.22*x*x,z))
            quad(at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1),sigil,True)
    for i in range(8):
        a=i*TAU/8
        axis=X*cos(a)+Z*sin(a)-Y*(.28*sin(a))
        band([q+axis*.183,q+axis*.211,q+axis*(.311 if i%2==0 else .253)],[.003,.029,.001],light,4,.57,(sin(a),0,-cos(a)))
    joint('ribbon','chest',(-.148,.083,2.041))
    band([(-.142,.081,2.058),(-.304,.246,2.111),(-.412,.481,2.031),(-.506,.622,1.843),(-.603,.87,1.814)],
         [.043,.076,.064,.063,.011],flag,5,.24)
    band([(-.143,.099,2.048),(-.312,.238,2.056),(-.499,.418,1.932),(-.587,.514,1.943)],
         [.026,.044,.045,.001],thread,5,.29)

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
            kind={flag:1,fold:2,thread:3,skin:4,teal:5,gold:6,light:6,hair:7,'24385b':7,'233454':7,'1d3255':7,sigil:8,steel:9,edge:9}.get(code,0)
            archive.write(struct.pack('<3H4B',*indices,*rgb(code),kind))
    print('WAYFARER',len(vertices),'vertices',len(faces),'faces',len(names),'bones',OUTPUT.stat().st_size,'bytes')

save()
