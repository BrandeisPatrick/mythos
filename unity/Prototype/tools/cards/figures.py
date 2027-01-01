"""Draws the monsters for cards, boxes and screens: blender -b -P figures.py -- out_dir scale job ...
The canvas is 128 x 170 card units with the card itself at 14,12; what lies outside may later reach over the frame.
job = slug:action:frame:side:height:roll[:size[:x:y]]     the camera frames the figure by itself ("hit" = the moment the blow lands)
   or slug:action:frame:x:y:z:look-at:lens:roll:sx:sy      a camera set by hand, for the aces"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,paint,looks; from paint import *
D=json.load(open(ROOT+'unity/Mythos/Assets/Mythos/Resources/mythos-data.json')); INFO={m['slug']:m for m in D['monsters'] if not m.get('old')}
HOME=dict(Racer='F',Starship='F',Dragon='D',Topology='D',Bird='X',Trooper='X',Garden='R',Magician='R'); LIGHT=dict(F=looks.LF,D=looks.LD,X=looks.LX,R=looks.LR); INKS=dict(D='#1a0d14',F='#0c2a33',X='#0a0710',R='#1d3f7c')
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; k=float(a[1]); os.makedirs(out,exist_ok=True)
for job in a[2:]:
    q=job.split(':'); slug,act,fr=q[:3]; hand=len(q)>9; dx,dz,roll=map(float,q[3:6]); size=float(q[6]) if len(q)>6 else 1; cx,cy=(float(q[7]),float(q[8])) if len(q)==9 else (50,71); fresh(); paint.ARR.clear(); lib.MATS.clear(); f=HOME[INFO[slug]['deck']]
    if fr=='hit': fr=round(INFO[slug]['clips']['attack'].get('hit',1)*24)
    look=looks.DRAGON['ivory'] if slug=='ashkarion' else looks.BY[slug][1]['new'] if slug in looks.BY else dict(rules={},light={**LIGHT[f],'val':1.0},fx=INFO[slug].get('accent','#ffffff'))
    try: e=paint.load(slug,3.1,3.6,look,w=.016,inkc=INKS[f],act=act,frame=int(fr))
    except Exception as x: print('FAIL',slug,repr(x)[:200],flush=True); continue
    dg=bpy.context.evaluated_depsgraph_get(); pts=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        if '_fx' in o.name or 'Icosphere' in o.name: o.hide_render=True; continue
        ev=o.evaluated_get(dg); me=ev.to_mesh(); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); mw=np.array(ev.matrix_world); pts.append(c.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]); ev.to_mesh_clear()
    sun((-.55,.75,-.9))
    if hand: x,y,z,tz,lens,roll,sx,sy=map(float,q[3:11]); cam=camera((x,y,z),(0,0,tz),lens=lens,roll=roll); cam.data.shift_x,cam.data.shift_y=sx,sy; lib.render(f'{out}/{slug}.png',w=int(128*k),h=int(170*k),samples=16 if k<4 else 48,trans=True); print('FIG',slug,flush=True); continue
    P=np.concatenate(pts); lo,hi=np.percentile(P,.3,0),np.percentile(P,99.7,0); mid=(lo+hi)/2; span=np.linalg.norm(hi-lo); d=V((dx,-1,dz)).normalized()*span*1.05; cam=camera(V(mid)+d,mid,lens=35,roll=roll); bpy.context.view_layer.update(); W_,H_=int(128*k),int(170*k)
    R=np.array(cam.matrix_world.inverted()); C=P@R[:3,:3].T+R[:3,3]; C=C[C[:,2]<-.05]; s=cam.data.sensor_width; px=C[:,0]/-C[:,2]*35/s*170; py=C[:,1]/-C[:,2]*35/s*170; x0,x1=np.percentile(px,(.3,99.7)); y0,y1=np.percentile(py,(.3,99.7)); g=min(112/(x1-x0),118/(y1-y0))*size
    cam.data.lens=35*g; cam.data.shift_x=((x0+x1)/2*g-(cx-50))/170; cam.data.shift_y=((y0+y1)/2*g+(cy-73))/170; lib.render(f'{out}/{slug}.png',w=W_,h=H_,samples=16 if k<4 else 48,trans=True); print('FIG',slug,round(g,2),flush=True)
