import sys
from PIL import Image
out,h,*fs=sys.argv[1:]
h=int(h); ims=[Image.open(f).convert('RGB') for f in fs]
ims=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in ims]
W=sum(i.width for i in ims)+6*(len(ims)-1); c=Image.new('RGB',(W,h),'#888'); x=0
for i in ims: c.paste(i,(x,0)); x+=i.width+6
c.save(out,quality=90)
