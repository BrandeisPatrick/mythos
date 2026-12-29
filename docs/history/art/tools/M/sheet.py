"""sheet.py out.jpg h=360 a.png b.png ... : pictures side by side; under each its card size (74x108) in colour and grey"""
import sys; from PIL import Image
o=sys.argv[1]; h=int(sys.argv[2][2:]); L=[]
for p in sys.argv[3:]:
    im=Image.open(p).convert('RGB'); a=im.resize((round(im.width*h/im.height),h),Image.LANCZOS); s=im.resize((round(108*im.width/im.height),108),Image.LANCZOS); t=Image.new('RGB',(max(a.width,s.width*2+4),h+114),'#222'); t.paste(a,(0,0)); t.paste(s,(0,h+4)); t.paste(s.convert('L').convert('RGB'),(s.width+4,h+4)); L.append(t)
W=Image.new('RGB',(sum(t.width+6 for t in L),h+114),'#222'); x=0
for t in L: W.paste(t,(x,0)); x+=t.width+6
W.save(o,quality=90); print(W.size)
