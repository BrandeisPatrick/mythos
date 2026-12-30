"""Keep the permanent skin separate from clip-only fragments in the same mesh."""
from .studio import *
from .studio import place
from .shot import refresh
import bmesh
import art
import json
from pathlib import Path
from struct import pack,unpack_from
from tempfile import NamedTemporaryFile
from unittest.mock import patch


def posed_copy(key,*args):
    # The importer reads a mesh with no primitives as a point cloud. These two birds have
    # an unused, empty effects mesh. Omit just that mesh in a temporary shot copy.
    if key not in ('balaenor','rondivane'):return pose(key,*args)
    data=Path(art.figure(key)).read_bytes()
    end=20+unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:end])
    if doc['meshes'][-1]['primitives']:return pose(key,*args)
    unused=len(doc['meshes'])-1
    doc['meshes'].pop()
    for node in doc['nodes']:
        if node.get('mesh')==unused:
            node.pop('mesh')
            node.pop('skin',None)
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    rest=pack('<I',len(header))+b'JSON'+header+data[end:]
    with NamedTemporaryFile(suffix='.glb',dir='build/Atelier') as tmp:
        tmp.write(data[:8]+pack('<I',12+len(rest))+rest)
        tmp.flush()
        with patch.object(art,'figure',return_value=tmp.name):return pose(key,*args)


def actor(key,clip,t,yaw,xyz=(0,0,0),scale=1,tilt=(0,0),angles=(),anchor=None):
    h=posed_copy(key,clip,t,yaw,scale,tilt)
    skin=[]
    # The posed clone may include a thrown weapon or a copy of a petal destined for the other lane.
    for obj in h['body']:
        groups={g.index for g in obj.vertex_groups if g.name.startswith('fx_')}
        indices=[v.index for v in obj.data.vertices if any(g.group in groups and g.weight>.5 for g in v.groups)]
        if indices:
            edit=bmesh.new()
            edit.from_mesh(obj.data)
            edit.verts.ensure_lookup_table()
            bmesh.ops.delete(edit,geom=[edit.verts[n] for n in indices],context='VERTS')
            edit.to_mesh(obj.data)
            edit.free()
        if len(obj.data.polygons):skin.append(obj)
    h['body']=skin
    refresh()
    for name,x,y,z in angles:turn(h,name,x,y,z)
    ink(h,'#161c32',.78)
    return place(h,*xyz,anchor=anchor)

def blue_back(center,width,angles=(0,0,0)):
    # Use the actual card back. Its four corners and face belong to one rigid object.
    card=solid('#203868',.429,.16)
    nt,N,L=nodes(card)
    shader=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    image=N('ShaderNodeTexImage')
    image.image=bpy.data.images.load(str(Path.cwd()/'assets/cards/back.webp'),check_existing=True)
    L(image.outputs['Color'],shader.inputs['Base Color'])
    L(image.outputs['Color'],shader.inputs['Emission Color'])
    shader.inputs['Emission Strength'].default_value=.32
    w=width*.5
    h=w*image.image.size[1]/image.image.size[0]
    pts=[(-w,-h,.0),(w,-h,.0),(w,h,.0),(-w,h,.0)]
    face=detail(mesh(pts,[(0,1,2,3)],card,False,'Card back'))
    uv=face.data.uv_layers.new(name='Printed face')
    for loop in face.data.loops:
        a=face.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=(a.x/(2*w)+.5,a.y/(2*h)+.5)
    rim=detail(block((0,0,-width*.012),(width,h*2,width*.021),metal('#be903e'),width*.008,'Card edge'))
    root=group([face,rim],(0,0,0),angles,'Card')
    root.location=V(center)
    refresh()
    return root
