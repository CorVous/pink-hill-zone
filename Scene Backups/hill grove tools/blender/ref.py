# flat pictures of the prototypes' lace fans and net canopy, to cut the cards from
import bpy
from mathutils import Vector,Matrix
OUT='C:/Users/qsjjt/AppData/Local/Temp/claude/s/547030442664/scratchpad/bl/ref/'
def flat(src,name,rgb=None):
    """same alpha, but shown as a plain colour (or its own pattern colour)"""
    m=bpy.data.materials[src].copy(); m.name='tmpflat_'+name; nt=m.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); e=p.inputs['Emission Color']; b=p.inputs['Base Color']
    if rgb is None and b.is_linked: nt.links.new(b.links[0].from_socket,e)
    else: e.default_value=(rgb or b.default_value[:3])[:3]+(1,) if not isinstance(rgb,tuple) else rgb+(1,)
    p.inputs['Emission Strength'].default_value=1
    if b.is_linked: nt.links.remove(b.links[0])
    b.default_value=(0,0,0,1); p.inputs['Specular IOR Level'].default_value=0; return m
def snap(jobs):
    """jobs: object, matrix to place it, camera box (cx,cz,size) looking along +Y in that placement, file, px, {slot:material}"""
    sc=bpy.data.scenes.new('tmpS'); sc.render.engine=bpy.context.scene.render.engine; sc.render.film_transparent=True; sc.view_settings.view_transform='Raw'; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    cd=bpy.data.cameras.new('tmpC'); cd.type='ORTHO'; co=bpy.data.objects.new('tmpC',cd); sc.collection.objects.link(co); sc.camera=co; cd.clip_end=100
    for o,M,(cx,cz,s),f,px,mats in jobs:
        me=o.data.copy(); [me.materials.__setitem__(i,m) for i,m in enumerate(mats)]; t=bpy.data.objects.new('tmpO',me); sc.collection.objects.link(t); t.matrix_world=M; cd.ortho_scale=s; co.location=(cx,-30,cz); co.rotation_euler=(1.5707963,0,0); sc.render.resolution_x=sc.render.resolution_y=px; sc.render.filepath=OUT+f; bpy.ops.render.render(write_still=True,scene=sc.name); bpy.data.objects.remove(t); bpy.data.meshes.remove(me)
    bpy.data.objects.remove(co); bpy.data.cameras.remove(cd); bpy.data.scenes.remove(sc)
