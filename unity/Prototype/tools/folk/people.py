"""Puts out/parts together to out/people.json."""
import json,sys,glob,os
O=sys.argv[1]; D={}
for f in sorted(glob.glob(O+'/parts/man_*.json')):
    d=json.load(open(f)); k=os.path.basename(f)[:-5]; L=d.pop('loops'); D[k]=dict(name=d['name'],land=d['land'],height=d['height'],metres_per_walk_cycle=d.get('metres'),loops={n:dict(file='%s_%s.bytes'%(k,n),**v) for n,v in L.items()},triangles=d['triangles'],kB=d['kB'],**({'seat_height':d['seat']} if 'seat' in d else {}))
json.dump(D,open(O+'/people.json','w'),indent=1); print(len(D),'people')
