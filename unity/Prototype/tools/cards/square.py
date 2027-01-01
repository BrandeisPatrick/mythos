"""Cuts a figure free and sets it in a square: blender -b -P square.py -- in.png out.png"""
import bpy,sys,numpy as np
i,o=sys.argv[sys.argv.index('--')+1:]
im=bpy.data.images.load(i); w,h=im.size; p=np.empty(w*h*4,'f'); im.pixels.foreach_get(p); p=p.reshape(h,w,4); ys,xs=np.nonzero(p[:,:,3]>.02); q=p[ys.min():ys.max()+1,xs.min():xs.max()+1]; n=int(max(q.shape[:2])*1.02); c=np.zeros((n,n,4),'f'); y=int(n*.01); x=(n-q.shape[1])//2; c[y:y+q.shape[0],x:x+q.shape[1]]=q
t=bpy.data.images.new('t',n,n,alpha=True); t.pixels.foreach_set(c.ravel()); t.filepath_raw=o; t.file_format='PNG'; t.save()
