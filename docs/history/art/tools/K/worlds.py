"""worlds.py out.json free=.85 seeds=1,2 steps=6 names...   jobs for the worlds from their layouts"""
import sys, json, pics
K=dict(x.split('=') for x in sys.argv[2:] if '=' in x); N=[x for x in sys.argv[2:] if '=' not in x] or list(pics.PIC); J=[]
for n in N:
    P=pics.PIC[n]; w,h=P['size']; k={'960':.4,'1056':440/1056,'1600':.44}[str(w)]
    for f in K.get('free','.85').split(','):
        for s in K.get('seeds','1,2').split(','):
            o=f"{n}_{s}_{int(float(f)*100)}"; J.append(dict(name=o,out=f'build/art/work_K/{K.get('dir','w3')}/{o}.png',src=f'build/art/work_K/layout/{n}.png',free=float(f),prompt=P['place']+', '+pics.PLACE,w=round(w*k),h=round(h*k),steps=int(K.get('steps',6)),seed=int(s),guide=float(K.get('guide',8))))
json.dump(J,open(sys.argv[1],'w'),indent=1); print(len(J))
