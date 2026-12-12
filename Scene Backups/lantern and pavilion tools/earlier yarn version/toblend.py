import sys,os,bpy
sys.path.insert(0,'weave')
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
from load import *
s=bpy.context.scene
for n,parts,loc in(('Lace Lantern',('lan_frame','lan_lace'),(-314,134,13.7406)),('Net Pavilion',('pav_frame','pav_net'),(-203,154,5.18099))):
    for k in range(3):
        c=bpy.data.collections.new(f'{n} LOD{k}');s.collection.children.link(c)
        for p in parts: load(p+' LOD%d'%k,f'weave/{p}{k}.npz',c).location=loc
        if k:s.view_layers[0].layer_collection.children[c.name].exclude=True
c=bpy.data.collections.new('Lantern cloth and floor');s.collection.children.link(c)
load('lan_floor','weave/lan_floor.npz',c).location=(-314,134,13.7406);o=load('lan_cloth','weave/lan_cloth.npz',c);o.location=(-314,134,13.7406)
m=bpy.data.materials.new('LanternCloth');m.use_nodes=True;t=m.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(W+'/LanternCloth.png');t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.5;b.inputs['Base Color'].default_value=(0,0,0,1)
o.data.materials.clear();o.data.materials.append(m);o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=True);print('OBJS',[(o.name,len(o.data.polygons)) for o in bpy.data.objects if o.type=='MESH'])
stage();shot('weave/blend.png',(-178,126,2.65),(-250,143,20))
