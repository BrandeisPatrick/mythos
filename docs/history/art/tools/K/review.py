"""review.py out.jpg [names]   today (B) and ours (K): opened size, hand size (enlarged twice so that one sees what is left), hand size in grey"""
import sys; from PIL import Image, ImageDraw, ImageOps
N=sys.argv[2:] or ['cindermaw','megalorn','dravenna','fluxara','cuculore','trileon','smite','mirror']; D='/home/user/mythos/build/lab/build/art/dir/'; C=[]
for n in N:
    c=Image.new('RGB',(300,1080),(24,24,30))
    for j,d in enumerate('KB'):
        try: a=Image.open(D+d+f'/{n}.png').convert('RGB')
        except FileNotFoundError: continue
        w=250; h=round(w*a.height/a.width); c.paste(a.resize((w,h),3),(20,8+j*560)); t=(74,round(74*a.height/a.width)); s=a.resize(t,3); c.paste(s.resize((148,t[1]*2),0),(0,8+j*560+h+6)); c.paste(ImageOps.grayscale(s).convert('RGB').resize((148,t[1]*2),0),(152,8+j*560+h+6)) if j==0 else c.paste(s,(20,8+j*560+h+6))
    C.append(c)
S=Image.new('RGB',(300*len(C),1080)); [S.paste(c,(i*300,0)) for i,c in enumerate(C)]; S.save(sys.argv[1],quality=88); print(S.size)
