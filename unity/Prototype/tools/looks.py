"""The looks of the aces. Whole parts change; the painting stays."""
wing=lambda n:n.startswith(('wing','f0','f1','f2','f3')) ; horn=lambda n:n in('head','jaw','mouth','shout','eye.L','eye.R','halo','halo.L','halo.R'); tail=lambda n:n.startswith('tail'); pads=lambda n:n.startswith(('pad','fore','shin')); sword=lambda n:n=='sword'
RED=(32,34,.05)        # family: red to orange
IVORY=[(0,'#3a2026'),(.15,'#8a6650'),(.38,'#d9b987'),(.68,'#f8e6c2'),(1,'#fffaf0')]; BLACKP=[(0,'#08050c'),(.4,'#1d1424'),(.75,'#3a2b44'),(1,'#6d5878')]; PURPLE=[(0,'#1c0630'),(.4,'#4f1784'),(.75,'#8a33c8'),(1,'#c98cff')]; GOLD=[(0,'#3a1c0c'),(.35,'#9a5f1c'),(.7,'#e6ab3e'),(1,'#fff0b8')]; PLUM=[(0,'#0c0614'),(.5,'#2a1638'),(1,'#57346f')]
WINE=[(0,'#1a0418'),(.3,'#5a0f3c'),(.6,'#a81c3c'),(.85,'#e8622e'),(1,'#ffc868')]
LD=dict(sh=((.22,.13,.30),(.63,.50,.66)),spec=dict(metal=('#fff3c8',.28,.45),bone=('#ffe9c8',.30,.62)),rim=('#ffd9a0',(.9,.35,.45),.30,.55))
REG=[('wing',wing),('head',horn),('tail',tail),('sword',sword)]
DRAGON=dict(
 own=dict(regions=REG,rules={},light=LD,fx='#ff9a3a'),
 ivory=dict(regions=REG,rules={'bone':[(RED,IVORY)],'skin':[(None,PLUM)],'cloth':[(RED,PURPLE)],'cloth@wing':[],'bone@wing':[(RED,GOLD)],'skin@wing':[(RED,GOLD)],'bone@tail':[],'bone@head':[(RED,IVORY)],'bone@sword':[(RED,PURPLE)]},light=LD,fx='#ff9a3a'),
 black=dict(regions=REG,rules={'bone':[(RED,BLACKP)],'skin':[(None,PLUM)],'cloth':[(RED,PURPLE)],'cloth@wing':[],'bone@wing':[(RED,BLACKP)],'skin@wing':[(RED,BLACKP)],'bone@tail':[(RED,BLACKP)],'bone@head':[(RED,IVORY)],'bone@sword':[(RED,IVORY)]},light=LD,fx='#ff9a3a'),
 royal=dict(regions=REG,rules={'bone':[(RED,IVORY)],'skin':[(None,PLUM)],'cloth':[(RED,PURPLE)],'cloth@wing':[(RED,WINE)],'bone@wing':[(RED,IVORY)],'skin@wing':[(RED,IVORY)],'bone@tail':[(RED,IVORY)],'bone@sword':[(RED,GOLD)]},light=LD,fx='#ff9a3a'))

body=lambda n:n in('hips','chest','mantle1','mantle2','neck1','neck2')
WHITE=[(0,'#5d7680'),(.12,'#a9bfc5'),(.35,'#dfeaec'),(.7,'#f7fbfb'),(1,'#ffffff')]; MINT=[(0,'#04372f'),(.4,'#12967a'),(.75,'#35efbc'),(1,'#c8fff0')]; NAVY=[(0,'#0a1230'),(.4,'#1d3170'),(.75,'#3a59b0'),(1,'#8fb0f2')]
BLACK=[(0,'#050406'),(.35,'#17131a'),(.7,'#352d36'),(1,'#6a5d66')]; EMBER=[(0,'#120727'),(.35,'#331a72'),(.7,'#6c3be0'),(1,'#c4a6ff')]; BONEW=[(0,'#2c201c'),(.4,'#8f7a66'),(.75,'#e2d0b4'),(1,'#fff4de')]
SKY=[(0,'#123a86'),(.25,'#2f74cf'),(.5,'#6db4f6'),(.78,'#bfe2ff'),(1,'#ffffff')]; SKYW=[(0,'#4a7fc8'),(.35,'#9cccf8'),(.7,'#e2f2ff'),(1,'#ffffff')]
LF=dict(sh=((.34,.44,.56),(.76,.84,.92)),spec=dict(metal=('#e8fff8',.26,.5),bone=('#ffffff',.28,.72)),rim=('#7dffdc',(-.8,.3,.4),.34,.6))
LX=dict(sh=((.17,.15,.25),(.58,.53,.66)),spec=dict(metal=('#d8ccff',.3,.40),bone=('#f4ecff',.32,.6)),rim=('#8a5cff',(.9,.3,-.1),.42,.6),val=1.08)
LR=dict(sh=((.30,.38,.66),(.70,.78,.96)),spec=dict(bone=('#fffbe0',.28,.55)),rim=('#fff0b8',(.8,.4,.5),.32,.7))
OR=(68,30,.05); BL=(275,45,.02); GRN=(140,32,.03); YEL=(92,24,.03)
ACES=dict(
 F=('dawnkeel',dict(own=dict(rules={},light=LF,fx='#35efbc'),
   new=dict(rules={'bone':[(None,WHITE),(OR,MINT)],'metal':[(None,NAVY)],'glow':[(None,MINT)]},light=LF,fx='#35efbc'))),
 X=('kondorath',dict(own=dict(rules={},light=LX,fx='#a983ff'),
   new=dict(regions=[('wing',wing),('head',lambda n:n in('head','jaw'))],rules={'hair':[(None,BLACK),((25,30,.05),EMBER)],'hair@wing':[((275,45,.02,0,.52),BLACK),((280,60,.01,.52,1),dict(hue=-25,sat=1.2,val=1.02))],'metal':[(None,BLACK),(OR,EMBER)],'metal@wing':[(None,EMBER)],'metal@head':[(None,BLACK),(OR,EMBER)],'bone':[(None,BONEW)],'glow':[(None,EMBER)]},light=LX,fx='#a983ff'))),
 R=('sylvagrand',dict(own=dict(rules={},light=LR,fx='#ffe08a'),
   new=dict(regions=[('mouth',lambda n:n in('head','jaw','eye.L','eye.R'))],rules={'cloth@mouth':[(YEL,GOLD)],'cloth':[((30,34,.05),SKY),(YEL,GOLD)],'bone':[(None,GOLD)]},light=LR,fx='#ffe08a'))))
INDIGO=(285,45,.04); ROSE=[(0,'#2e0820'),(.35,'#7d1f4e'),(.7,'#cf4b86'),(1,'#ffb0d2')]; DBLUE=[(0,'#081a40'),(.4,'#1750a8'),(.75,'#3f92ea'),(1,'#bfe2ff')]; SLATE=[(0,'#182129'),(.4,'#4a6070'),(.75,'#8da4b2'),(1,'#dfe9ef')]; EGY=[(0,'#0a1240'),(.4,'#22349c'),(.75,'#4a63da'),(1,'#a9bcff')]
ACES.update(
 koh=('kohakura',dict(new=dict(regions=[('tail',lambda n:n[0]=='t' and '_' in n)],rules={'cloth@tail':[(None,WHITE),((45,35,.06),MINT)],'cloth':[((40,40,.06),MINT)],'skin':[((40,40,.06),MINT)],'metal':[(None,MINT)],'glow':[(None,MINT)]},light=LF,fx='#35efbc'))),
 tor=('torteron',dict(new=dict(rules={'bone':[((30,26,.05),IVORY)],'skin':[((30,26,.05),ROSE)],'gem':[(None,PURPLE)]},light=LD,fx='#ff9ad0'))),
 tqb=('torquebull',dict(new=dict(rules={'bone':[(None,WHITE)],'metal':[(None,MINT)]},light=LF,fx='#35efbc'))),
 meg=('megalorn',dict(new=dict(regions=[('mouth',lambda n:n in('gum','maelstrom'))],rules={'skin':[((290,80,.0,0,.40),BLACK),((290,80,.0,.40,1),DBLUE)],'skin@mouth':[(None,EMBER)],'bone':[(None,BONEW)],'glow':[(None,EMBER)]},light=LX,fx='#a983ff'))),
 bas=('bastigon',dict(new=dict(regions=[('hull',lambda n:n.startswith(('hull','spade','wheel')))],rules={'stone@hull':[(None,BLACK),((60,32,.03,.62,1),EMBER)],'metal@hull':[(None,BLACK)],'stone':[(None,dict(sat=1.9,val=1.12)),((55,32,.085),EMBER)],'metal':[(None,dict(sat=1.5,val=1.1)),((60,32,.06),EMBER),((18,26,.08),EMBER)],'paint':[((18,26,.08),EMBER)],'glow':[(None,EMBER)]},light=LX,fx='#a983ff'))),
 khe=('khepharon',dict(new=dict(regions=[('side',lambda n:n.startswith(('side','low')))],rules={'bone':[(None,EGY),((70,40,.06),GOLD),((130,20,.04),SKYW)],'bone@side':[(None,SKY),((70,40,.06),GOLD)],'metal':[(None,GOLD)]},light={k:v for k,v in LR.items() if k!='spec'},fx='#ffe08a'))),
 dra=('drakhavn',dict(new=dict(rules={'stone':[(None,SLATE),((85,30,.07),GOLD)],'bone':[(None,GOLD)],'cloth':[(None,SKY),((100,25,.06,.62,1),GOLD)]},light=LR,fx='#ffe08a'))))
DN=[(0,'#050d1a'),(.25,'#14304f'),(.55,'#27567f'),(.8,'#4f86ad'),(1,'#9cc8e0')]; REDS=(25,38,.05)   # Starship: night navy and ivory for the whole fleet
for q,s in (('vig','vigilette'),('vel','velocyne'),('rem','remendra')): ACES[q]=(s,dict(new=dict(rules={m:[(REDS,DN)] for m in ('bone','metal','stone','skin','cloth')},light=LF,fx='#35efbc')))
BY={v[0]:(k,v[1]) for k,v in ACES.items()}
BY['ashkarion']=('D',dict(new=DRAGON['ivory'],own=DRAGON['own']))
# Second coat of four aces that broke the rule "one third deck, two thirds faction" (1 January)
ROSEC=[(0,'#5a1838'),(.3,'#b3427c'),(.65,'#f08cb8'),(1,'#ffe0ee')]; NIGHT=[(0,'#050406'),(.45,'#1b1821'),(.8,'#383043'),(1,'#75698a')]; SKYB=[(0,'#123a78'),(.22,'#3f86dc'),(.55,'#9fd0fb'),(.85,'#e6f4ff'),(1,'#ffffff')]; WHITEV=[(0,'#3a2f86'),(.10,'#8e9cc8'),(.28,'#d6e6ea'),(.6,'#f5fafa'),(1,'#ffffff')]
KEEP=dict(sat=1.0)
NEW4=dict(
 tor=dict(regions=[('wing',lambda n:n.startswith('wing'))],rules={'skin':[(None,IVORY),((0,32,.07,.60,1),ROSEC)],'skin@wing':[],'bone':[(None,GOLD)],'bone@wing':[(None,GOLD)]},light=LD,fx='#ff9ad0'),
 koh=dict(regions=[('tail',lambda n:n[0]=='t' and '_' in n),('leg',lambda n:n[:2] in('b2','b3','b4','f2','f3','f4') or n.startswith('ear'))],rules={'cloth@tail':[(None,WHITE),((45,35,.06),MINT)],'cloth@leg':[((40,40,.06),MINT)],'cloth':[(None,WHITEV),((40,40,.06),MINT)],'skin':[((40,40,.06),MINT)],'metal':[(None,MINT)],'glow':[(None,MINT)]},light=LF,fx='#35efbc'),
 bas=dict(regions=[('hull',lambda n:n.startswith(('hull','spade','wheel')))],rules={'stone@hull':[(None,BLACK),((60,32,.03,.62,1),EMBER)],'metal@hull':[(None,BLACK)],'stone':[(None,NIGHT),((60,32,.05),EMBER),((145,45,.03),dict(sat=1.5,val=.95))],'metal':[(None,BLACK),((60,32,.06),EMBER),((18,26,.08),EMBER)],'glow':[(None,EMBER)]},light=LX,fx='#a983ff'),
 dra=dict(regions=[('leg',lambda n:n[:2] in('fb','fc','hb','hc'))],rules={'stone':[(None,SKYB),((85,40,.05),GOLD)],'stone@leg':[(None,SLATE),((85,30,.07),GOLD)],'bone':[(None,GOLD)],'cloth':[(None,SKY),((100,25,.06,.62,1),GOLD)]},light=LR,fx='#ffe08a'))
IVORYL=[(0,'#7d5a48'),(.16,'#cfae80'),(.38,'#f0dcb0'),(.68,'#fff2d6'),(1,'#fffdf6')]; OLIVE=[(0,'#12180a'),(.35,'#36451a'),(.7,'#7f9138'),(1,'#dfe6ae')]; NIGHT=[(0,'#050406'),(.45,'#17141c'),(.8,'#2c2634'),(1,'#64597a')]; ANY=lambda l0,l1=1:(0,200,-.1,l0,l1)
NEW4['tor']['rules'].update({'skin':[(None,IVORYL),((-12,34,.045,.62,1),ROSEC)]})
NEW4['bas']['rules'].update({'stone':[(None,NIGHT),((60,32,.05),EMBER),((158,48,.012,0,.62),OLIVE)]})
NEW4['dra']['rules'].update({'stone':[(None,SKYB),(ANY(.74),GOLD)],'stone@leg':[(None,SLATE),(ANY(.74),GOLD)]})
for q,lk in NEW4.items(): ACES[q]=(ACES[q][0],dict(new=lk,old=ACES[q][1]['new'] if 'old' not in ACES[q][1] else ACES[q][1]['old'])); BY[ACES[q][0]]=(next(f for f,v in dict(D='tor',F='koh',X='bas',R='dra').items() if v==q),ACES[q][1])
GILT=[(0,'#6b3a12'),(.25,'#c98a2a'),(.6,'#f5cf62'),(1,'#fff6cf')]
NEW4['dra']['regions'].insert(0,('head',lambda n:n in('head','jaw','neck5'))); NEW4['dra']['rules']['stone@head']=[(None,GILT)]
