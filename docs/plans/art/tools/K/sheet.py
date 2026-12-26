"""sheet.py out.jpg h cols file ...   contact sheet with names"""
import sys, os
from PIL import Image, ImageDraw, ImageOps
o,h,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]; g=0
I=[]
for f in F:
    a=Image.open(f).convert('RGB'); a=a.resize((round(a.width*h/a.height),h),Image.LANCZOS); d=ImageDraw.Draw(a); d.rectangle((0,0,8*len(os.path.basename(f)),12),fill='black'); d.text((2,1),os.path.basename(f),fill='white'); I.append(a)
R=[I[i:i+c] for i in range(0,len(I),c)]; W=max(sum(a.width+4 for a in r) for r in R); S=Image.new('RGB',(W,len(R)*(h+4)))
for y,r in enumerate(R):
    x=0
    for a in r: S.paste(a,(x,y*(h+4))); x+=a.width+4
S.save(o,quality=88); print(o,S.size)
