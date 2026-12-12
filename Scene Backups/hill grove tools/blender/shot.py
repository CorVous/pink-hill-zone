import bpy,math
from mathutils import Vector
def shot(objs,file,views=((.35,-1,.15),),size=700,light=True,engine=None):
    """render only these objects, one tile per (object set, view)"""
    sc=bpy.context.scene; allo=[o for o in sc.objects]; st={o.name:o.hide_render for o in allo}; cs={c.name:c.hide_render for c in bpy.data.collections}
    old=(sc.camera,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath,sc.render.resolution_percentage,sc.render.film_transparent)
    for c in bpy.data.collections: c.hide_render=False
    keep=[o for o in allo if o.type=='LIGHT']
    cd=bpy.data.cameras.new('tmpC'); co=bpy.data.objects.new('tmpC',cd); sc.collection.objects.link(co); cd.lens=60; cd.clip_end=800; sc.camera=co; sc.render.resolution_x=size; sc.render.resolution_y=size; sc.render.resolution_percentage=100; files=[]
    for gi,g in enumerate(objs):
        g=[bpy.data.objects[n] for n in g]
        for o in allo: o.hide_render=o.type!='LIGHT' and o not in g
        P=[o.matrix_world@Vector(b) for o in g for b in o.bound_box]; mn=Vector([min(p[i] for p in P) for i in range(3)]); mx=Vector([max(p[i] for p in P) for i in range(3)]); t=(mn+mx)/2; s=(mx-mn).length
        for vi,v in enumerate(views):
            z=1.
            if len(v)==4: z=v[3]
            d=Vector(v[:3]).normalized(); co.location=t+d*s*1.45*z; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); f=f'{file}_{gi}_{vi}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); files.append(f)
    for o in allo: o.hide_render=st[o.name]
    for c in bpy.data.collections: c.hide_render=cs[c.name]
    bpy.data.objects.remove(co); bpy.data.cameras.remove(cd)
    sc.camera,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath,sc.render.resolution_percentage,sc.render.film_transparent=old
    return files
