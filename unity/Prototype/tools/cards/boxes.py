"""Deck boxes in the colours of their faction, the ace steps out of the front: blender -b -P boxes.py -- figures_dir places_dir out_dir [width [scale]]
width 632 is the box alone; 800 leaves room for wings and guns beside it, for the large boxes of the duel screen."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../figures')
from lib import *
a_=sys.argv[sys.argv.index('--')+1:]; FIG,BK,OUT=a_[:3]; WIDE=int(a_[3]) if len(a_)>3 else 632; K=float(a_[4]) if len(a_)>4 else 1; os.makedirs(OUT,exist_ok=True)
FONT=HERE+'/../../../Mythos/Assets/Mythos/Generated/Resources/Oxanium-800.ttf'
# body, side, band, letters, line
LOOK=dict(F=('#f5f9f8','#cfe0de','#0e3038','#f5f9f8','#2fe3b0'),D=('#f6ecd6','#dcc9a0','#4b2390','#fbf3e2','#e6b64a'),X=('#1b1722','#0f0c14','#7136d8','#ffffff','#a070ff'),R=('#7cbcf7','#4f93dd','#ffffff','#2a62b4','#f0c860'),W=('#fffcf5','#e3ddcf','#1e2f4a','#fffcf5','#d3a252'))
DECK=dict(dragon=('D','ashkarion','curtain_00','DRAGON',1.28,0,.02),topology=('D','nodurath','opera_04','TOPOLOGY',1.1,0,0),racer=('F','torquebull','city_12','RACER',1.1,0,0),starship=('F','dawnkeel','city_13','STARSHIP',1.12,0,-.1),bird=('X','kondorath','camp_08','BIRD',1.08,0,0),trooper=('X','bastigon','lane_09','TROOPER',1.05,0,0),garden=('R','sylvagrand','isle_18','PLANT',1.1,0,0),magician=('R','folianix','isle_20','MAGICIAN',1.04,0,0),surprise=('W',None,None,'SURPRISE',1,0,0)) # the last one is closed: nobody knows what is inside
def flat(name,h,k=1): m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); e=n.new('ShaderNodeEmission'); o=n.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=srgb(h); e.inputs[1].default_value=k; m.node_tree.links.new(e.outputs[0],o.inputs[0]); return m
def pict(name,path,dim=1,alpha=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); t.extension='CLIP'; e=n.new('ShaderNodeEmission'); e.inputs[1].default_value=dim; o=n.new('ShaderNodeOutputMaterial'); l.new(t.outputs[0],e.inputs[0])
    if alpha: x=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); l.new(t.outputs[1],mx.inputs[0]); l.new(x.outputs[0],mx.inputs[1]); l.new(e.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'
    else: l.new(e.outputs[0],o.inputs[0])
    return m
def quad(name,pts,mat,uv=((0,0),(1,0),(1,1),(0,1))):
    me=bpy.data.meshes.new(name); me.from_pydata(pts,[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[i],'uv',uv[i]) for i in range(4)]; o=bpy.data.objects.new(name,me); me.materials.append(mat); bpy.context.scene.collection.objects.link(o); return o
def text(s,mat,at,size,rot=(pi/2,0,0),fit=None,align='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=bpy.data.fonts.load(FONT,check_existing=True); c.size=size; c.align_x=align; c.align_y='CENTER'; o=bpy.data.objects.new('t',c); o.location=at; o.rotation_euler=rot; c.materials.append(mat); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); w=o.dimensions.x
    if fit and w>fit: o.scale.x=fit/w
    return o
Wd,Hh,Dp=1.0,1.46,.42
for d,(f,ace,bk,name,z,dx,dy) in DECK.items():
    fresh(); MATS.clear(); body,side,band,ink_,line=LOOK[f]; B_,S_,N_,I_,L_=[flat(n,h) for n,h in zip('BSNIL',(body,side,band,ink_,line))]; K_=flat('K','#0b0a10'); x=Wd/2; y0=-Dp/2; y1=Dp/2
    quad('front',[(-x,y0,0),(x,y0,0),(x,y0,Hh),(-x,y0,Hh)],B_); quad('side',[(x,y0,0),(x,y1,0),(x,y1,Hh),(x,y0,Hh)],S_); quad('top',[(-x,y0,Hh),(x,y0,Hh),(x,y1,Hh),(-x,y1,Hh)],L_)
    e=y0-.002; p0,p1=.30,1.20; cv=Wd*.93/2; pw=cv*2; ph=p1-p0; k=pw/ph/(768/1020); v0=(1-1/ (1020/768*pw/ph))/2 if 1020/768*pw/ph>1 else 0
    if ace: im=pict('bk',f'{BK}/{bk}.png',.9 if f!='X' else 1.4); r=ph/pw*(768/1020); quad('pic',[(-cv,e,p0),(cv,e,p0),(cv,e,p1),(-cv,e,p1)],im,((0,.995-r),(1,.995-r),(1,.995),(0,.995)))
    else: quad('pic',[(-cv,e,p0),(cv,e,p0),(cv,e,p1),(-cv,e,p1)],flat('pale','#d5e6f2')); quad('dia',[(0,e-.002,p0+.05),(cv-.05,e-.002,(p0+p1)/2),(0,e-.002,p1-.05),(-cv+.05,e-.002,(p0+p1)/2)],flat('pale2','#bcd6ea')); text('?',N_,(0,e-.02,(p0+p1)/2),.98)
    for a,b in (((-cv,p0-.014),(cv,p0)),((-cv,p1),(cv,p1+.014))): quad('ln',[(a[0],e-.001,a[1]),(b[0],e-.001,a[1]),(b[0],e-.001,b[1]),(a[0],e-.001,b[1])],L_)
    # a slanted band for the name, as on the hero page
    quad('band',[(-x-.03,e-.05,.035),(x+.03,e-.05,.01),(x+.03,e-.05,.245),(-x-.03,e-.05,.27)],N_); t=text(name,I_,(0,e-.056,.140),.20,fit=.86); t.rotation_euler=(pi/2,radians(1.4),0)
    text('MYTHOS',flat('m',band if f!='X' else line),(-cv+.02,e-.004,1.325),.105,align='LEFT'); quad('flap',[(-x,e-.003,1.235),(x,e-.003,1.235),(x,e-.003,1.243),(-x,e-.003,1.243)],flat('fl',side))
    if ace:
     fg=pict('fig',f'{FIG}/{ace}.png',1,True); s_=z*pw/100; fw,fh=128*s_,170*s_; cxx,czz=dx,(p0+p1)/2+.02+dy
     quad('fig',[(cxx-fw/2,e-.03,czz-fh/2),(cxx+fw/2,e-.03,czz-fh/2),(cxx+fw/2,e-.03,czz+fh/2),(cxx-fw/2,e-.03,czz+fh/2)],fg)
    hull=[(-x,y0,0),(x,y0,0),(x,y1,0),(-x,y1,0),(-x,y0,Hh),(x,y0,Hh),(x,y1,Hh),(-x,y1,Hh)]; me=bpy.data.meshes.new('hull'); me.from_pydata(hull,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); o=bpy.data.objects.new('hull',me); bpy.context.scene.collection.objects.link(o); me.materials.append(K_); o.scale=(1.016,1.03,1.011); o.location=(0,.0,-.008); K_.use_backface_culling=True; me.flip_normals()
    for a,b in (((x,y0,0),(x,y0,Hh)),((-x,y0,Hh),(x,y0,Hh)),((x,y0,Hh),(x,y1,Hh))): tube('ed',[a,b],.0045,K_)
    camera((1.15,-4.6,1.62),(.03,0,.73),lens=88); render(f'{OUT}/{d}.png',w=int(WIDE*K),h=int(880*K),samples=32,trans=True); print('BOX',d,flush=True)
