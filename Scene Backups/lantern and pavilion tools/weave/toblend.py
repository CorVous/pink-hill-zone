import sys,os,bpy
sys.path.insert(0,'weave')
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
from load import *
s=bpy.context.scene;LL=(-314,134,13.7406);PV=(-203,154,5.18099)
for n,parts,loc in(('Lace Lantern',('lan_frame','lan_lace'),LL),('Net Pavilion',('pav_frame','pav_net'),PV)):
    for k in range(3):
        c=bpy.data.collections.new(f'{n} LOD{k}');s.collection.children.link(c)
        for p in parts: load(p+' LOD%d'%k,f'weave/{p}{k}.npz',c).location=loc
        if k:s.view_layers[0].layer_collection.children[c.name].exclude=True
def one(o,m): o.data.materials.clear();o.data.materials.append(m);o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
def glow(n,f,e):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(W+'/'+f);t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=e;b.inputs['Base Color'].default_value=(0,0,0,1);return m
c=bpy.data.collections.new('Lantern cloth, floor and bulb');s.collection.children.link(c)
load('lan_floor','weave/lan_floor.npz',c).location=LL
for n,f,e in(('lan_cloth','LanternCloth.png',1.5),('stair_bulb','LanternBulb.png',3.)): o=load(n,'weave/%s.npz'%n,c);o.location=LL;one(o,glow(f[:-4],f,e))
c=bpy.data.collections.new('Spiral stair and lookout deck');s.collection.children.link(c)
for n in('stair_main','stair_deck'):load(n,'weave/%s.npz'%n,c).location=LL
m=bpy.data.materials.new('Grove_Leaves');m.use_nodes=True;t=m.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load('D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Forest/Game/Textures/Grove_Leaves.png');t.links.new(i.outputs[0],b.inputs['Base Color']);t.links.new(i.outputs[1],b.inputs['Alpha'])
c=bpy.data.collections.new('Leaves');s.collection.children.link(c)
for n,l in(('lan_leaf',LL),('stair_leaf',LL),('pav_leaf',PV)):o=load(n,'weave/%s.npz'%n,c);o.location=l;one(o,m)
c=bpy.data.collections.new('Smooth colliders');s.collection.children.link(c)
for n in('stair_colwalk','stair_colrail'):o=load(n,'weave/%s.npz'%n,c);o.location=LL;o.data.materials.clear();o.display_type='WIRE'
s.view_layers[0].layer_collection.children[c.name].exclude=True
for im in list(bpy.data.images):
    if not im.users: bpy.data.images.remove(im)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=True);print('OBJS',[(o.name,len(o.data.polygons)) for o in bpy.data.objects if o.type=='MESH'])
stage();shot('weave/blend.png',(-178,126,2.65),(-250,143,20))
