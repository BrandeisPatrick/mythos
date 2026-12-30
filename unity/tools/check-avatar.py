"""Check the Blender rig before loading it on each platform."""
import gzip
import math
from pathlib import Path
import struct

source=Path('unity/Mythos/Assets/Mythos/Resources/Wayfarer.bytes')
names=('hips chest head lthigh lshin lboot larm lforearm lhand '
       'rthigh rshin rboot rarm rforearm rhand ltail rtail mantle ribbon lids').split()
parents=[-1,0,1,0,3,4,1,6,7,0,9,10,1,12,13,0,0,1,1,2]

with gzip.open(source,'rb') as archive:
    def read(fmt):
        s=struct.Struct('<'+fmt)
        return s.unpack(archive.read(s.size))
    joints,n,t=read('BHI')
    assert joints==len(names) and n>0 and t>0
    for i in range(joints):
        length,parent,*pivot=read('Bb3f')
        assert archive.read(length).decode()==names[i] and parent==parents[i]
        assert all(map(math.isfinite,pivot))
    points=[read('3f3hB') for _ in range(n)]
    assert all(all(map(math.isfinite,v[:3])) for v in points)
    assert set(p[-1] for p in points)==set(range(joints))
    top=max(p[2] for p in points)
    for side in ('lboot','rboot'):
        sole=min(p[2] for p in points if p[-1]==names.index(side))
        assert -.015<sole<.015 and abs(top-sole-2.768)<.02, (side,sole,top)
    badges=set()
    faces=set()
    palette=set()
    splits=set()
    for _ in range(t):
        a,b,c,*paint=read('3H4B')
        tri=tuple(sorted((a,b,c)))
        assert tri[-1]<n and a!=b and b!=c and a!=c and tri not in faces
        faces.add(tri)
        for k in tri:
            splits.add((k,*paint))
        if paint[-1]==8:
            badges.add(tuple(points[k][1]<0 for k in tri))
        palette.add(paint[-1])
    assert not archive.read(1)
    assert len(splits)<65536, 'Unity color seams exceed the 16-bit mesh budget'
    assert badges=={(False,)*3,(True,)*3},'Check the lapel and cape badges'
    assert {1,2,3,4,7,8,9,10}.issubset(palette)
    print('Avatar verified',n,'vertices,',len(splits),'after seams,',t,'triangles,',joints,'joints and two crests')
