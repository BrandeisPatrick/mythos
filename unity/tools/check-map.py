"""Check the exported collision grid and time the walk from the original start."""
import collections
import gzip
import math
from pathlib import Path
import re
import struct

view = Path('unity/Mythos/Assets/Mythos/Runtime/IslandView.cs').read_text()
jog = float(re.search(r'const float Jog\s*=\s*([.\d]+)f',view)[1])
assert jog>0
def reader(stream):
    def read(fmt):
        return struct.unpack(fmt,stream.read(struct.calcsize(fmt)))
    return read

source = 'unity/Mythos/Assets/Mythos/Resources/LastShore.bytes'
with gzip.open(source,'rb') as stream:
    read=reader(stream)
    tiles=read('<I')[0]
    assert 1<=tiles<=100
    triangles=0
    treads=[]
    for _ in range(tiles):
        faces=read('<I')[0]
        assert 0<faces<50000
        data=stream.read(faces*40)
        assert len(data)==faces*40
        for offset in range(0,len(data),40):
            if data[offset+39]==177:
                treads.append(struct.unpack_from('<9f',data,offset))
        triangles+=faces
    centers=[read('<2f') for i in range(7)]
    outposts=[read('<2f') for i in range(7)]
    pivots=[read('<3f') for i in range(4)]
    assert len(set(pivots))==4 and all(0<p[2]<12 for p in pivots)
    width=read('<I')[0]
    grid=[read('<fB') for i in range(width*width)]
    angles=stream.read(width*width)
    assert len(angles)==len(grid)
    assert all(25<=angles[i]<=83 for i,(_,free) in enumerate(grid) if free)
    assert not stream.read(1)

def index(x,y):
    return round(x*4)+width//2+(round(y*4)+width//2)*width

def xy(i):
    return (i%width-width//2)/4,(i//width-width//2)/4

def nearest(p):
    n=index(*p)
    if grid[n][1]:return n
    return min(seen,key=lambda i:math.dist(xy(i),p))

start=index(3.75,-7.25)
assert grid[start][1]
seen={start:0.}
queue=collections.deque([start])
while queue:
    i=queue.popleft()
    for j in (i+1,i-1,i+width,i-width):
        if grid[j][1] and j not in seen:
            seen[j]=seen[i]+.25
            queue.append(j)
assert len(seen)==sum(g[1] for g in grid),'Disconnected path on the island'
assert len(seen)>3*17123,'The new coast should more than triple the old accessible land'
assert all(math.isfinite(z) for z,free in grid if free)
assert all(0<i%width<width-1 and 0<i//width<width-1 for i in seen)
street=Path('unity/Mythos/Assets/Mythos/Runtime/Encounter.cs').read_text()
sx,sz=map(float,re.search(r'Street=new\(([-.\d]+)f,0,([-.\d]+)f\)',street).groups())
road=index(sx,sz)
assert road in seen and seen[road]/jog<25,'The duel station should be reachable on the first day'
for x in range(-10,11):
    for z in range(-8,9):
        i=road+x+z*width
        assert i in seen and abs(grid[i][0]-grid[road][0])<.01,('Uneven station',xy(i))
print('Station reached in',round(seen[road]/jog,2),'seconds with 357 level samples across the table')
# Every walkable quarter-unit in the main landing should meet the actual
# basalt. Marks painted on the terrain under this mesh cannot be seen.
slabs=[f for f in treads if max(f[::3])-min(f[::3])>.35]
assert len(slabs)>=60
top=max(f[2] for f in slabs)
for y in (-20.25,-20):
    for x in range(-1,10):
        i=index(x/4,y)
        assert i in seen and abs(grid[i][0]-top)<.005,('Uneven shrine',xy(i))
print('Ember Peak reached with 22 level samples across the top step')
for radius in [43,33.5,24,14.5,5]:
    for (x,y),camp in zip(centers,[11.5,30,31,16,33,13.5,29]):
        t=min(camp,radius*.77)/math.hypot(x,y)
        goal=(x*t,y*t)
        at=nearest(goal)
        assert at in seen and math.hypot(*xy(at))<radius,(radius,xy(at))
        assert math.dist(xy(at),goal)<3.4,(goal,xy(at))
        assert seen[at]/jog<75
for name,sites in [('Landmark',centers),('Outer path',outposts)]:
    trips=[]
    for site in sites:
        at=nearest(site)
        assert math.dist(xy(at),site)<5.3,(site,xy(at))
        assert seen[at]/jog<75
        trips.append(round(seen[at]/jog,1))
    print(name,'travel time in seconds from spawn, without diagonals',trips)
# Read the actual Blender archive the Unity player will use. Its mesh indices
# restart for each region and the fourth colour byte selects a shader finish.
prop_count=0
with gzip.open(Path(source).with_name('ShoreProps.bytes'),'rb') as stream:
    read=reader(stream)
    assert read('<4sB')==(b'MSP1',7)
    for _ in centers:
        point_count,face_count=read('<HH')
        assert point_count>0 and face_count>0
        points=[read('<3h3b4B') for _ in range(point_count)]
        for point in points:
            assert all(abs(v)<=5000 for v in point[:3])
            assert 126**2<=sum(v*v for v in point[3:6])<=128**2
            assert point[9] in (0,5,6,9,10)
        assert max(max(a)-min(a) for a in list(zip(*points))[:3])==10000
        for _ in range(face_count):
            ids=read('<3H')
            assert max(ids)<point_count and len({points[i][:3] for i in ids})==3
        prop_count+=face_count
    assert not stream.read(1)
print('Seven keepsakes,',prop_count,'triangles')
print(tiles,'tiles',triangles,'triangles',len(seen),'connected walking cells, 35 safe spawns and 14 reachable destinations')
