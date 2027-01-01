"""Saves pictures without see-through parts as fine JPEG under their old name: blender -b -P thin.py -- in_dir out_dir [quality]   (Unity looks at the content, not at the name)
Card prints are JPEG already, stored as .bytes: they are written again at the quality given."""
import bpy, sys, os, shutil
import numpy as np
SRC, OUT, Q = (sys.argv[sys.argv.index('--') + 1:] + ['93'])[:3]; os.makedirs(OUT, exist_ok=True); was = now = n = 0
S = bpy.context.scene; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = int(Q); S.render.image_settings.color_mode = 'RGB'; S.view_settings.view_transform = 'Standard'
for f in sorted(os.listdir(SRC)):
    if f.endswith('.meta') or f.startswith('.'): continue
    a, b = f'{SRC}/{f}', f'{OUT}/{f}'; shutil.copyfile(a, b); size = os.path.getsize(a); was += size
    if (f.endswith('.png') or open(a, 'rb').read(2) == b'\xff\xd8') and size > 40000 and not f.endswith('_rh.png'):
        im = bpy.data.images.load(a); im.colorspace_settings.name = 'sRGB'; px = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(px)
        if px[3::4].min() > .995:
            im.save_render(b + '.jpg', scene=S)
            if os.path.getsize(b + '.jpg') < size * .75: os.replace(b + '.jpg', b); n += 1
            else: os.remove(b + '.jpg')
        bpy.data.images.remove(im)
    now += os.path.getsize(b)
print('THIN %d pictures, %.1f -> %.1f MB' % (n, was / 1e6, now / 1e6))
