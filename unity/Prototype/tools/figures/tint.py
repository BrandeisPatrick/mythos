"""One colour change for everything: figures, worlds, creatures. TINT = (faction, option)."""
import bpy, numpy as np
from math import atan2,degrees,cos,sin,radians,hypot
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]); M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]]); I1,I2=np.linalg.inv(M1),np.linalg.inv(M2)
def lch(c): l=M2@np.cbrt(np.maximum(M1@np.array(c[:3],float),0)); return l[0],hypot(l[1],l[2]),degrees(atan2(l[2],l[1]))%360
def rgb(L,C,h):
    for _ in range(24):
        a=I1@(I2@np.array([L,C*cos(radians(h)),C*sin(radians(h))]))**3
        if a.min()>-.002 and a.max()<1.01: break
        C*=.93
    return tuple(np.clip(a,0,1))+(1,)
def lin(h): h=h.lstrip('#'); return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in [int(h[i:i+2],16)/255 for i in (0,2,4)])+(1,)
LOOT={'lmint':0,'rm1':0,'lm':0,'lflare':1,'ro1':1,'lo':1,'dor':1,'lsky':2,'rs1':2,'dsk':2}; LOOTC=[('#ffffff','#c9d3dc','#77838f'),('#3b3440','#1a161f','#09070b'),('#6db8ff','#2f78e0','#153f9c')]
def f_D(L,C,h,o,n,w,gl):
    if (h>288 or h<15) and C>.018: return L,C*1.12,301
    if o==2 and 55<h<102 and C>.045: return min(1,L*1.02),.014,290
    return L,C,h
def f_F(L,C,h,o,n,w,gl):
    teal=138<h<235; 
    if not teal and not(100<h<=138): return L,C,h
    if gl and L>.75: return [(L,C,h),((.80,.16,350) if teal else (.90,.13,92)),(.93,.22,122)][o]
    if 100<h<=138: return [(L,C,h),(L*.98,C*.8,88),(L,C,h)][o]
    if w and not n.startswith('fwh'): L2=.86+.12*L if n=='fF' else .74+.26*L if L>.33 else .40+.4*L; return L2,C*(.20,.22,.0)[o],(200,300,200)[o]
    if L<.47: return L*(1,1,.8)[o],C*(.5,.9,.0)[o],(215,292,200)[o]
    if C<.12: return L,C*(.35,.5,.0)[o],(205,300,200)[o]
    return [(L,C,h),(.80,.15,350),(.93,.22,122)][o]
def f_X(L,C,h,o,n,w,gl):
    if (288<h or h<12) and C>.05: return L*.8,C*1.1,301      # the invader stays purple
    if n=='xg': return L,C,h
    acc=lambda L,C: [(L,C,h),(L*.92,C*1.15,303),(L*.84,C*1.05,23)][o]
    if gl and n not in('xsg',): return acc(L,C) if C>.03 else (L,C,h)
    if n in('flare','xf','xsg','paint') : return acc(L,C)
    if n in('chalk','xc'): return L,C*.6,h
    if n in('rust','xr','rx2'): return acc(L*.62,C*.75)
    if w: return .07+.40*L,C*.20,(30,300,20)[o]
    return L*.66,C*.28,(20,300,15)[o]
def f_R(L,C,h,o,n,w,gl):
    if n in('pearl','sskin','shair'): return L,C,h
    if 45<h<105 and C>.045: return [(L,C,h),(L,C*1.05,h),(min(1,L*1.03),.012,240)][o]
    if gl: return L,C,h
    cl=n in('s5','s6','cl')
    if L>.86 and C<.055: return [(L-(.02 if cl else .065),.02 if cl else .058,243),(L-(.16 if cl else .24),.07 if cl else .115,258),(L,C*.6,225)][o]
    if 195<h<295 and C>.02: return [(L*.93,min(C*1.25,.2),250),(L*.60,min(C*1.35,.2),265),(min(1,L*1.05),C*.5,228)][o]
    return L,C,h
ST=[dict(a=('#d9d5de','#98929f','#4a4552'),b=('#f1eef4','#bcb6c4','#6b6575'),c=('#8d8796','#5a5562','#2b2732'),far=('#cfc9d8','#a59eb0','#7a7386')),dict(a=('#eadcc4','#b8a489','#665468'),b=('#fbf0dc','#d6c2a2','#8a7480'),c=('#c4b094','#8c7864','#4b3c46'),far=('#f0e4cc','#d3c0a2','#a8947c')),dict(a=('#b9bdca','#7c8194','#3d4050'),b=('#dfe2ea','#a4a9b9','#5c6072'),c=('#7f8496','#525667','#272a36'),far=('#d3d7e0','#abb0c0','#82879a'))]
CLOTH=[{'cloak':('#37323f','#1d1a23','#0b090e'),'sc':('#3f3a48','#221f29','#0e0c12'),'sd':('#6a2cc4','#3c1580','#1c0a40')},{'cloak':('#f3e4c6','#c9b08a','#6d5866'),'sc':('#ecdab8','#bfa680','#665262'),'sd':('#5f2ab4','#381677','#1b0a3e')},{'cloak':('#8f95a8','#5b6073','#2a2d3b'),'sc':('#9aa0b3','#646a7e','#2e3240'),'sd':('#5f2ab4','#381677','#1b0a3e')}]
for c in CLOTH: c.update({k:('#fff6e8','#cdbfb8','#75696c') for k in('ivory','glove','si','div')})
DW={'ds':'a','ds2':'b','df':'far','df2':'far','dfl':'c','fD':'c','p0':'a','p2':'c','pedD':'b'}
FN=dict(D=f_D,F=f_F,X=f_X,R=f_R)
COL={**{k:'D' for k in('p0','p1','p2','gd','iv','av')},**{k:'F' for k in('t0','t1','wh','n1','n2','gl')},**{k:'X' for k in('r0','r1','r2','st','win','fire','smk')},**{k:'R' for k in('s0','s1','cl','srk')}}
COL.update({'rm1':'D','ro1':'D','rs1':'D','rw1':'F','rn1':'F','rl1':'F','rx1':'X','rx2':'X','rr1':'R','rr2':'R','rr3':'R'})
PRISM=['#ff9ac8','#ffc98a','#fff2a0','#a9f5c0','#a8d8ff','#d2b4ff']; CHROME=['#cdfc3a','#ffffff','#d5dade','#8d959c','#2a2d31']
def apply(f,o=0,fig=()):
    for m in bpy.data.materials:
        n=m.name.split('.')[0]; g=COL.get(n,'') if f=='C' else f
        if m.get('t') or not m.node_tree or n.startswith('ink') or not g: continue
        m['t']=1; gl=not any(x.type=='BSDF_DIFFUSE' for x in m.node_tree.nodes); w=not m.get('fig'); T=lambda c: rgb(*FN[g](*lch(c),o,n,w,gl))
        if n in LOOT and g=='D':
            C=[lin(x) for x in LOOTC[LOOT[n]]]; r=next(x for x in m.node_tree.nodes if x.type=='VALTORGB' and len(x.color_ramp.elements)==3).color_ramp.elements; r[0].color,r[1].color,r[2].color=C[2],C[1],C[0]; continue
        if g=='D' and (n in DW or n in CLOTH[o]):
            C=[lin(x) for x in (CLOTH[o].get(n) or ST[o][DW[n]])]; [setattr(x.inputs[7],'default_value',lin('#a45cff')) for x in m.node_tree.nodes if x.type=='MIX' and not x.inputs[7].is_linked]; r=next(x for x in m.node_tree.nodes if x.type=='VALTORGB' and len(x.color_ramp.elements)==3).color_ramp.elements; r[0].color,r[1].color,r[2].color=C[2],C[1],C[0]; continue
        if n=='dth': next(x for x in m.node_tree.nodes if x.type=='EMISSION').inputs[0].default_value=lin('#8a3dff'); continue
        if n=='dmint': next(x for x in m.node_tree.nodes if x.type=='EMISSION').inputs[0].default_value=lin('#8fa3b5'); continue
        for x in m.node_tree.nodes:
            if x.type=='VALTORGB':
                E=x.color_ramp.elements
                if g=='F' and o and x.color_ramp.interpolation!='CONSTANT' and n not in('jk','pt') : 
                    P=PRISM if o==1 else CHROME
                    for i,e in enumerate(E): q=(i/(len(E)-1))*(len(P)-1); a=int(min(q,len(P)-2)); e.color=tuple(np.array(lin(P[a]))*(1-q+a)+np.array(lin(P[a+1]))*(q-a))
                    continue
                for e in E: e.color=T(e.color)
            elif x.type=='EMISSION' and not x.inputs[0].is_linked: x.inputs[0].default_value=T(x.inputs[0].default_value)
            elif x.type=='MIX' and x.data_type=='RGBA':
                for i in (6,7):
                    if not x.inputs[i].is_linked: x.inputs[i].default_value=T(x.inputs[i].default_value)
SKYB=dict(D=[[(0,'#4a4453'),(.26,'#9c94a6'),(.44,'#ece6ef'),(.66,'#8c8496'),(1,'#2a2631')],[(0,'#a3927c'),(.26,'#e8d9bd'),(.44,'#fff4de'),(.66,'#cdb994'),(1,'#6b5a48')],[(0,'#4c5060'),(.26,'#9a9fb0'),(.44,'#e3e6ee'),(.66,'#868c9e'),(1,'#2d303c')]],
 F=[[(0,'#ffffff'),(.22,'#eefff8'),(.40,'#bff3e0'),(.68,'#cfe3e8'),(1,'#9dbac6')],[(0,'#fff6e8'),(.20,'#ffd9e6'),(.40,'#e6d3ff'),(.62,'#cfe4ff'),(1,'#a99ad6')],[(0,'#ffffff'),(.25,'#f2f4f5'),(.5,'#cfd5d9'),(.75,'#98a1a8'),(1,'#5b646b')]],
 X=[[(0,'#ffb057'),(.20,'#ff6a1f'),(.42,'#9c2a12'),(.68,'#2a0f10'),(1,'#070406')],[(0,'#d9a2ff'),(.20,'#8f3df0'),(.42,'#3f1680'),(.68,'#150a2a'),(1,'#060309')],[(0,'#ffd0b0'),(.20,'#e0243a'),(.42,'#7a0f1e'),(.68,'#200a10'),(1,'#070405')]],
 R=[[(0,'#f2faff'),(.28,'#cfeaff'),(.45,'#8ccdfb'),(.70,'#3f9bec'),(1,'#1c67cf')],[(0,'#ffe3a0'),(.20,'#8fb6ff'),(.42,'#2f62d0'),(.70,'#12307e'),(1,'#060f34')],[(0,'#ffffff'),(.30,'#f0fafe'),(.5,'#d3eef9'),(.75,'#a9d6ea'),(1,'#7fb7d3')]])
PALS=dict(D=[[(0,'#100e14'),(.115,'#2e2a35'),(.215,'#7434e0'),(.285,'#3d8ae8'),(.32,'#f3f1f6'),(.58,'#f0b64c')],[(0,'#22182c'),(.11,'#4b22a0'),(.20,'#8d55e6'),(.285,'#cbb59a'),(.39,'#f6ead6'),(.58,'#f0b64c')],[(0,'#15131c'),(.11,'#3f2590'),(.20,'#7d5bd0'),(.285,'#878a9c'),(.39,'#c6c9d6'),(.58,'#f6f7fb')]],
 F=[[(0,'#2b3d46'),(.07,'#8ba3ab'),(.16,'#c9d8dc'),(.28,'#35efbc'),(.34,'#eef5f5'),(.52,'#ffffff')],[(0,'#3a3358'),(.045,'#a79fd0'),(.12,'#ffb9de'),(.22,'#ffe08a'),(.30,'#f3effc'),(.44,'#ffffff')],[(0,'#15171a'),(.045,'#5e646b'),(.12,'#b3bac0'),(.24,'#cdfc3a'),(.31,'#eceff1'),(.44,'#ffffff')]],
 X=[[(0,'#040305'),(.18,'#151217'),(.34,'#2b262c'),(.48,'#4d464c'),(.60,'#ff5a1a'),(.76,'#fff1dc')],[(0,'#040206'),(.18,'#140f1d'),(.34,'#281f38'),(.48,'#493c60'),(.60,'#9d3dff'),(.76,'#f3e6ff')],[(0,'#050304'),(.18,'#170f11'),(.34,'#2c2124'),(.48,'#4f4145'),(.60,'#dc1530'),(.76,'#f6ead8')]],
 R=[[(0,'#123585'),(.15,'#2a6ad4'),(.30,'#5aa9f6'),(.44,'#b9e0ff'),(.54,'#ffd76e'),(.70,'#ffffff')],[(0,'#060f3a'),(.15,'#102a7a'),(.30,'#2450c0'),(.44,'#5a96f5'),(.54,'#ffcf5a'),(.70,'#eaf4ff')],[(0,'#4a78a8'),(.15,'#86b4d8'),(.30,'#b9dcf2'),(.44,'#dff2fb'),(.60,'#d9dee6'),(.74,'#ffffff')]])
INKS=dict(D=['#0c0a10','#1c1220','#0c0c14'],F=['#22343c','#2b2542','#0c0d0f'],X=['#000000']*3,R=['#1f4aa0','#050c2c','#5a88b0']); GLOWS=dict(D=['#a45cff','#a45cff','#a45cff'],F=['#2bffc4','#ff9ad5','#cdfc3a'],X=['#ff7a1e','#b45cff','#ff2a40'],R=['#fff3c4','#ffe08a','#ffffff'])

# ivory and gold first
for _l in (PALS['D'],SKYB['D'],INKS['D'],GLOWS['D'],ST,CLOTH): _l[0],_l[1]=_l[1],_l[0]
