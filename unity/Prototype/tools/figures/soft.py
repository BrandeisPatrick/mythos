"""Takes capes, coat tails, scarves and the ponytail out of the figures that run and stand, and writes them as grids for the live movement.
   blender -b -P soft.py -- K out_dir   ->  run_K.blend, stand_K.blend without the soft parts, soft_K.bytes with them"""
import sys,os,json,gzip,struct
HERE_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE_); K_,OUT=sys.argv[sys.argv.index('--')+1:][:2]
import numpy as np
GRID={('D',23,17):('skirt',9,5,.016),('R',23,17):('skirt',9,5,.016),('D',24,21):('cape',10,6,.045),('X',21,16):('tail',9,5,.02),('X',31,5):('band',14,3,.03),('R',31,5):('band',12,3,.03)}
def front(ns,v):
    """What the figures wear in front: a covered face for the ruler, a worked chest for everybody."""
    from math import sin,cos,pi
    back,head,B=v['back'],v['head'],v['B']; K=ns['K']; pipe,cloth,oval,tab,add,steps,V=[ns[k] for k in ('pipe','cloth','oval','tab','add','steps','V')]; g=lambda k:ns[k]
    f=lambda a,z,l=.010:back(pi-a,z,l) # a to the figure's right, z up the chest
    ring=lambda c,r,m,w=.006:pipe([c+B@V((r*sin(a),.004,r*cos(a))) for a in [2*pi*j/18 for j in range(19)]],w,m,.0008)
    if K=='D':
        oval(add(head,0,.010,-.006),(.100,.110,.127),g('dark'),.002); pipe([add(head,0,.010+.113*cos(a),-.006+.129*sin(a)) for a in [-1.15+2.1*u for u in steps(14)]],.0048,g('gold'),.0006)
        for k in (-1,1): pipe([add(head,k*.100*sin(b),.010+.113*cos(b),.030-.010*b) for b in [.12+.85*u for u in steps(8)]],.0032,g('gold'),.0005)
        cloth([[f(-.98+1.62*v_+u,.475-.345*v_,.013) for u in (-.15,-.05,.05,.15)] for v_ in steps(16)],lambda a,b:g('gold') if b%4 in (0,2) else g('purple'),.0015)
        pipe([f(.16*(1-u)**2,.13+.37*u,.009) for u in steps(12)],.0035,g('gold'),.0006)
        for z in (.19,.27,.35): 
            for k in (-.34,.20): oval(f(k,z,.016),(.0115,.0115,.0115),g('gold'),.0008)
        oval(f(.52,.40,.018),(.024,.014,.024),g('gold'),.001); oval(f(.52,.40,.026),(.012,.012,.012),g('purple'),.0006)
    if K=='F':
        pipe([f(0,.12+.38*u,.007) for u in steps(12)],.0035,g('dark'),.0005)
        for k in (-1,1):
            pipe([f(k*(.05+.95*u),.285+.135*u,.010) for u in steps(10)],.011,g('jade'),.0012); pipe([f(k*(.05+1.0*u),.235+.135*u,.009) for u in steps(10)],.0055,g('lime'),.0008)
            pipe([f(k*(.55+.12*sin(pi*u)),.10+.17*u,.008) for u in steps(8)],.004,g('grey'),.0005)
    if K=='R':
        for k in (-1,1):
            pipe([f(k*(.04+.80*u**1.2),.30+.185*u,.011) for u in steps(10)],.0065,g('gold'),.0008); cloth([[f(k*(.06+.55*u+w*(1-.3*u)),.115+.16*(1-u)+.20*u,.011) for w in (0,.14,.28)] for u in steps(8)],g('white'),.0015)
        c=f(0,.315,.020); oval(c,(.026,.014,.026),g('blue'),.001,B); ring(c,.034,g('gold'),.0065)
        for j in range(8): a=2*pi*j/8; pipe([c+B@V((r*sin(a),.002,r*cos(a))) for r in (.040,.058 if j%2 else .074)],[.0055,.0012],g('gold'),.0006)
    if K=='X':
        for k in (-1,1): cloth([[f(k*(-.72+1.44*u)+w,.455-.315*u,.013+.003*(k>0)) for w in (-.075,0,.075)] for u in steps(14)],g('black') if k<0 else g('coat'),.002)
        tab(f(0,.298,.024),B,.022,.006,.022,g('steel')); tab(f(0,.298,.029),B,.013,.006,.013,g('black'))
        for k in (-1,1):
            for z in (.20,.36): pipe([f(k*.42-.05,z,.012),f(k*.42+.05,z,.012)],.0035,g('trim'),.0005)
        tab(f(-.50,.385,.016),B,.030,.008,.022,g('purple'))

def take(file,tail):
    src=open(HERE_+'/'+file).read().split("if __name__=='__main__'")[0]; mark='    oval(head,(.098,.109,.128),skin)\n'; assert src.count(mark)==1; src=src.replace(mark,mark+'    FRONT(locals())\n'); ns={'__file__':HERE_+'/'+file,'__name__':'figure'}; exec(compile(src,file,'exec'),ns)
    cloth,pipe,limb,loft,oval,pose,store=[ns[k] for k in ('cloth','pipe','limb','loft','oval','pose','store_pose')]; rec=[]; cur={}
    def same(points,P): return any(len(points)==len(P) and all((a-row[c]).length<1e-7 for a,row in zip(points,P)) for c in range(len(P[0])))
    def cloth2(P,m,w=.0025):
        g=GRID.get((ns['K'],len(P),len(P[0])))
        if not g: return cloth(P,m,w)
        mat=[[(m(i,j) if callable(m) else m) for j in range(len(P[0])-1)] for i in range(len(P)-1)]; cur['soft'].append(dict(kind=g[0],nu=g[1],nv=g[2],off=g[3],P=[[list(p) for p in r] for r in P],mat=mat,w=w,line=cur.pop('line',None),V=P))
    def pipe2(points,r,m,w=.0009,n=7,axis=None):
        if ns['K']=='F' and len(points)==19 and n==9: cur['hair'].append((points,r,m,w)); return
        if ns['K']=='R' and len(points)==31: cur['line']=m; return
        if any('V' in s and same(points,s['V']) for s in cur['soft']): cur['soft'][-1]['rim']=m; return
        return pipe(points,r,m,w,n,axis) if axis is not None else pipe(points,r,m,w,n)
    def limb2(p,q,prof,m,w=.003,n=14):
        if w==.003 and (round(prof[0][0],3),round(prof[0][1],3)) in ((-.065,.078),(0,.062),(-.026,.074)): cur['cap'].append([*p,*q,dict([(.078,.092),(.062,.078),(.074,.070)])[round(prof[0][1],3)]])
        return limb(p,q,prof,m,w,n)
    patch=ns['patch']
    def patch2(P,m,w=.003,closed=True,cap=True):
        if w==.0035 and len(P)==8 and len(P[0])==24: mid=lambda r:sum(r,ns['V']((0,0,0)))/24; cur['cap'].append([*mid(P[1]),*mid(P[5]),.145])
        return patch(P,m,w,closed,cap)
    def oval2(p,r,m,w=.002,R=None):
        if abs(r[0]-.098)<1e-6 and abs(r[2]-.128)<1e-6: cur['cap'].append([*p,p.x,p.y-.03,p.z+.02,.155])
        return oval(p,r,m,w,R)
    def pose2(i):
        cur.update(soft=[],hair=[],cap=[]); cur.pop('line',None); pose(i)
        if cur['hair']:
            h=cur['hair']; cur['soft'].append(dict(kind='hair',nu=10,nv=len(h),off=.03,P=[[list(h[c][0][r]) for c in range(len(h))] for r in range(19)],mat=[[x[2] for x in h]],rad=h[0][1],w=h[0][3]))
        rec.append(dict(soft=list(cur['soft']),cap=list(cur['cap'])))
    ns['FRONT']=lambda v:front(ns,v)
    ns.update(cloth=cloth2,pipe=pipe2,limb=limb2,patch=patch2,oval=oval2,pose=pose2,HERE=OUT); 
    if 'check' in ns: ns['check']=lambda s:None
    ns['build'](K_); return rec,ns
os.makedirs(OUT,exist_ok=True)
run,_=take('runners.py',0); stand,ns=take('standing.py',0); print('SOFT',K_,[(s['kind'],len(s['P']),len(s['P'][0])) for s in stand[0]['soft']],'caps',len(run[0]['cap']),len(stand[0]['cap']))
assert [s['kind'] for s in run[0]['soft']]==[s['kind'] for s in stand[0]['soft']]
# the colours the way figures.py writes them
fs=open(os.environ['FIGS']).read(); i=fs.index('lin=lambda'); j=fs.index('def gather'); f2={'bpy':ns['bpy'],'np':np}; exec(fs[i:j],f2); k=fs.index('def INK_'); k2=fs.index('for job in'); exec(fs[k:k2],f2)
pal=[];idx={}
def PAL(m):
    if m.name not in idx: idx[m.name]=len(pal); pal.append(f2['steps'](m))
    return idx[m.name]
r4=lambda p:[round(float(p[0]),4),round(float(p[2]),4),round(float(p[1]),4)]
parts=[]
for s in stand[0]['soft']: parts.append(dict(kind=s['kind'],nu=s['nu'],nv=s['nv'],off=s['off'],ink=s['w'],rows=len(s['P']),cols=len(s['P'][0]),rest=[x for r in s['P'] for p in r for x in r4(p)],mat=[PAL(m) for r in s['mat'] for m in r],rim=PAL(s['rim']) if s.get('rim') else -1,line=PAL(s['line']) if s.get('line') else -1,rad=[round(x,4) for x in s.get('rad',[])]))
def frames(rec): return [dict(root=[[x for p in s['P'][0] for x in r4(p)] for s in f['soft']],cap=[r4(c[:3])+r4(c[3:6])+[round(c[6],3)] for c in f['cap']]) for f in rec]
H=dict(name='soft_'+K_,parts=parts,run=frames(run),stand=frames(stand),pal=pal,ink=f2['INK_']()); j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*((-len(j))%4)
open(OUT+'/soft_%s.bytes'%K_,'wb').write(gzip.compress(struct.pack('<4sI',b'MYF1',len(j))+j,9)); print('WROTE soft',K_,os.path.getsize(OUT+'/soft_%s.bytes'%K_)//1024,'kB',len(pal),'colours')
