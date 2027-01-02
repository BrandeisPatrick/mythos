"""Contact sheets: python3 sheets.py people_folder F  -> writes the job for view.py. People: front, side, back. Walk: six frames in a row from the side. Loops: idle and the third movement."""
import json,sys,os,math
P,l=sys.argv[1:3]; W=1.0; H=2.30; S=P+'/out/sheets/'; os.makedirs(S,exist_ok=True); jobs=[]
def f(i,lp): return P+'/out/fig/man_%s_%d_%s.bytes'%(l,i,lp)
third=[next((x for x in ('talk','work','sit') if os.path.exists(f(i,x))),None) for i in range(6)]
def sheet(name,rows,px=250,wide=W):
    n=len(rows); m=max(len(r) for r in rows); T=[]; z0=0
    for j,r in enumerate(rows):
        for i,(file,fr,turn) in enumerate(r):
            if file and os.path.exists(file): T.append(dict(file=file,frame=fr,at=[(i-(m-1)/2)*wide,0,(n-1-j)*H],turn=turn))
    h=n*H; jobs.append(dict(out=S+name,w=int(m*px),h=int(h/(m*wide)*m*px),cam=[0,-30,h/2-.10],at=[0,0,h/2-.10],ortho=h,key=[-.45,-.66,.62],things=T))
sheet('%s_people.png'%l,[[(f(i+o,'walk'),2,t) for i in range(3) for t in (165,90,-15)] for o in (0,3)],250)
sheet('%s_walk.png'%l,[[(f(2*j+i,'walk'),x,90) for i in (0,1) for x in (0,3,6,8,11,14)] for j in range(3)],190,.98)
sheet('%s_loops.png'%l,[[(f(i,'idle'),x,155) for i in range(6) for x in (3,9)],[(f(i,third[i]) if third[i] else None,x,155) for i in range(6) for x in ((3,9) if third[i]=='sit' else (4,11))]],190,1.05)
json.dump(jobs,open(P+'/work/sheets_%s.json'%l,'w'))
