"""The moon and a soft ring of light as pictures: blender -b -P discs.py -- out_dir"""
import bpy,sys,numpy as np
out=sys.argv[sys.argv.index('--')+1]; n=512; y,x=np.mgrid[0:n,0:n]; u,v=(x+.5)/n*2-1,(y+.5)/n*2-1; r=np.hypot(u,v); rg=np.random.default_rng(4)
def save(name,rgb,a): i=bpy.data.images.new(name,n,n,alpha=True); i.pixels.foreach_set(np.concatenate([np.clip(rgb,0,1),np.clip(a,0,1)[...,None]],-1).astype('f').ravel()); i.filepath_raw=out+'/'+name+'.png'; i.file_format='PNG'; i.save()
sea=np.zeros((n,n))
for _ in range(46): cx,cy=rg.uniform(-.8,.8,2); s=rg.uniform(.05,.26); sea=np.maximum(sea,np.clip(1.25-np.hypot((u-cx)*rg.uniform(.7,1.3),v-cy)/s,0,1)*rg.uniform(.3,1))
k=np.floor(np.clip(sea,0,1)*3.999)/3; col=np.array((.97,.95,1.0))*(1-k[...,None])+np.array((.74,.71,.84))*k[...,None]; save('c_moon',col*(1-.10*r[...,None]**4),np.clip((.985-r)*n/3,0,1))
save('c_halo',np.ones((n,n,3)),np.clip(1-r,0,1)**2.2)
