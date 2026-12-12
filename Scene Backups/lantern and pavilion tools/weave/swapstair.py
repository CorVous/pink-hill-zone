# Puts new stair, deck, bulb and collider meshes into an existing LaceLanternAndPavilion.blend, leaving the rest alone.
# blender --background <in.blend> --python weave/swapstair.py -- <out.blend>
import sys,bpy
sys.path.insert(0,'weave')
from load import load
for n in('stair_main','stair_deck','stair_bulb','stair_leaf','stair_colwalk','stair_colrail'):
    o=bpy.data.objects[n];old=o.data;M=list(old.materials);t=load('tmp','weave/%s.npz'%n);me=t.data
    if len(M)<8:
        me.materials.clear()
        for m in M:me.materials.append(m)
        me.polygons.foreach_set('material_index',[0]*len(me.polygons))
    o.data=me;bpy.data.objects.remove(t);bpy.data.meshes.remove(old);me.name=n
i=next(i for i in bpy.data.images if i.name.startswith('LanternBulb'));i.unpack(method='REMOVE') if i.packed_file else None;i.filepath='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Lantern/Textures/LanternBulb.png';i.reload()
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=True)
print('DONE',[(o.name,len(o.data.polygons),[m.name for m in o.data.materials][:1]) for o in bpy.data.objects if o.name.startswith('stair')],[(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images])
import load as L
L.stage()
for n in('lan_cloth','lan_frame LOD0','lan_lace LOD0'):bpy.data.objects[n].hide_render=True
L.shot('weave/blend.png',(-250,90,50),(-314,134,55))
