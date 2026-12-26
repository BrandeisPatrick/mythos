import sys,json
from PIL import Image, ImageDraw
F=sys.argv[2:]; I=[]
for f in F:
    a=Image.open(f'fig/{f}.png').convert('RGBA'); b=Image.new('RGBA',a.size,(96,110,128,255)); b.alpha_composite(a); b=b.convert('RGB').resize((round(a.width*420/a.height),420),Image.LANCZOS); d=ImageDraw.Draw(b); t=open(f'fig/{f}.json').read(); j=json.loads(t) if t.endswith('}') else dict(horizon=0,mon=[dict(head=None)]); y=j['horizon']*420; d.line((0,y,b.width,y),fill='yellow'); d.text((3,3),f,fill='white')
    h=j['mon'][0]['head']; h and d.ellipse((h[0]*b.width-4,h[1]*420-4,h[0]*b.width+4,h[1]*420+4),outline='lime'); I.append(b)
S=Image.new('RGB',(sum(i.width+4 for i in I),420)); x=0
for i in I: S.paste(i,(x,0)); x+=i.width+4
S.save(sys.argv[1],quality=88); print(S.size)
