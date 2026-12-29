import sys; from ink import *
S=Sheet(720,1080,.75); S.lay(cv2.cvtColor(cv2.resize(cv2.imread('place/crater_70_3.png'),(720,1080),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB).astype(f32)/255)
import time; t=time.time()
v,u=tongue(S,[(420,260),(480,420),(420,640),(180,900),(-100,1050)],(40,150,330,560,640),3,(.10,1.0)); print('tongue',time.time()-t)
bands(S,v,(-.02,'#5a1020'),(.05,'#d8341c'),(.22,'#ff7a1e'),(.42,'#ffc23c'),(.66,'#fff3b8'))
S.lay('#ffe9b0',rays(S,(420,260),40,.35,seed=4)*.6)
r=np.random.RandomState(2); L=[(560+r.normal(0,90),200-k*6+r.normal(0,50),60*np.exp(r.normal(0,.35))) for k in range(26)]
puffs(S,L,'#ffb27a','#a83c30','#4a1624','#2a0c16')
pieces(S,chips(S,30,(0,0,1,1),(6,26),5),'#ffb060','#5a1c22','#22090f')
finish(S,glow=.35); S.save('fx1.png',480)
S=Sheet(720,1080,.75); im=cv2.cvtColor(cv2.resize(cv2.imread('place/crater_80_7.png'),(720,1080),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB).astype(f32)/255
S.lay(im); S.save('fx2.png',480)
t=time.time(); b=brush(im,6*.75); print('brush',time.time()-t); S.lay(tones(b,7,.8)); S.save('fx3.png',480)
