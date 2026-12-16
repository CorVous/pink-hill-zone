# Throwaway: opens each saved model in a fresh Blender, renders its three scenes and compares them with the published mockups.
import bpy, os, sys, re, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
DIR, TMP, *NS = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(TMP, exist_ok=True)
NS = NS or sorted({os.path.basename(p)[:2] for p in glob.glob(os.path.join(DIR, '*.blend'))})

def px(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a = a.reshape(h, w, 4)
    return np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], 2)

cp = bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type = 'OPTIX'
cp.get_devices()
for d in cp.devices:
    d.use = d.type == 'OPTIX'
for n in NS:
    f = glob.glob(os.path.join(DIR, f'{int(n):02d}_*.blend'))
    assert len(f) == 1, (n, f)
    bpy.ops.wm.open_mainfile(filepath=f[0], load_ui=False)
    paths = [i.filepath for i in bpy.data.images if i.source == 'FILE']
    missing = [p for p in paths if not os.path.isfile(bpy.path.abspath(p))]
    absolute = [p for p in paths if not p.startswith('//')]
    meshes = [o for o in bpy.data.scenes['Mockup'].objects if o.type == 'MESH' and ' House ' in o.name]
    tris = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
    errs = {}
    for scene, view in (('Mockup', 'hero'), ('Cutaway', 'cut'), ('Plan', 'plan')):
        s = bpy.data.scenes[scene]
        out = os.path.join(TMP, f'{int(n)}_{view}.png')
        s.render.filepath = out
        bpy.ops.render.render(write_still=True, scene=scene)
        errs[view] = round(float(np.abs(px(out) - px(os.path.join(HERE, 'out', f'{int(n)}_{view}.png'))).mean()) * 100, 2)
    print('CHECK', int(n), 'tris', tris, 'textures', len(paths), 'missing', missing, 'absolute', absolute,
          'labels', sum(o.type == 'EMPTY' for o in bpy.data.scenes['Mockup'].objects), 'diff%', errs, flush=True)
