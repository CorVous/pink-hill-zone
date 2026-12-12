# Makes IslandBuildings.blend. blender --background --factory-startup --python toblend.py -- <out.blend>
import sys,os,json,math,bpy,numpy as np
sys.path.insert(0,'weave')
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
import load as L
from load import load
s=bpy.context.scene
B=[('BundleHall','Bundle Hall'),('RugHouse','Lifted Rug House'),('RootTower','Root-Lattice Tower'),('GiantBanyan','Giant Loom Banyan'),('CarpetLoom','Carpet Loom'),('HoopLoom','Hoop Loom'),('WeightedLoom','Weighted Loom'),('PierLoom','Pier Loom'),('SpindleTowers','Spindle Towers')]
def plant():
    M=[]
    for m in L.mats():
        n=m.name.replace('Cord','Plant');p=bpy.data.materials.get(n)
        if not p:
            p=m.copy();p.name=n
            for i in p.node_tree.nodes:
                if i.type=='TEX_IMAGE':
                    nrm=i.image.name.split('.')[0].endswith('_N');i.image=bpy.data.images.load(L.W+'/'+n+('_N.png' if nrm else '.png'),check_existing=True)
                    if nrm:i.image.colorspace_settings.name='Non-Color'
                    else:i.image.alpha_mode='CHANNEL_PACKED'
        M.append(p)
    return M
def swap(o,M):                                       # keeps the surface number on each face
    k=np.empty(len(o.data.polygons),'i4');o.data.polygons.foreach_get('material_index',k);o.data.materials.clear()
    for m in M:o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index',np.minimum(k,len(M)-1))
lf=bpy.data.materials.new('Grove_Leaves');lf.use_nodes=True;t=lf.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load('D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Forest/Game/Textures/Grove_Leaves.png');t.links.new(i.outputs[0],b.inputs['Base Color']);t.links.new(i.outputs[1],b.inputs['Alpha'])
rug=bpy.data.materials.new('Rug cloth (stand-in for the island rug shader)');rug.use_nodes=True;next(q for q in rug.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.55,.16,.22,1)
for f,n in B:
    top=bpy.data.collections.new(n);s.collection.children.link(top);top_l=s.view_layers[0].layer_collection.children[n];J=json.load(open(f'bin/{f}.json'))
    def add(part,coll):
        o=load(f'{n} {part}',f'bin/{f}_{part}.npz',coll);o.location=(J['x'],J['z'],J['y']);o.rotation_euler=(0,0,-math.radians(J['yaw']));return o
    for k in range(3):
        c=bpy.data.collections.new(f'{n} LOD{k}');top.children.link(c)
        for p in('wood','plant'):
            if os.path.exists(f'bin/{f}_{p}{k}.npz'):
                o=add(f'{p}{k}',c)
                if p=='plant':swap(o,plant())
        if k:top_l.children[c.name].exclude=True
    if os.path.exists(f'bin/{f}_leaf0.npz'):swap(add('leaf0',top),[lf])
    if os.path.exists(f'bin/{f}_sheet.npz'):          # these are part of the ground mesh in Unity, already in world positions
        P=np.load(f'bin/{f}_sheet.npz')['P'];h,w=P.shape[:2];q=[(r*w+x,r*w+x+1,(r+1)*w+x+1,(r+1)*w+x) for r in range(h-1) for x in range(w-1)];me=bpy.data.meshes.new(n+' rug cloth');me.from_pydata(P.reshape(-1,3)[:,[0,2,1]].tolist(),[],q);me.shade_smooth();me.materials.append(rug);top.objects.link(bpy.data.objects.new(me.name,me))
    c=bpy.data.collections.new(f'{n} collider');top.children.link(c);o=add('col',c);o.data.materials.clear();o.display_type='WIRE';top_l.children[c.name].exclude=True
for im in list(bpy.data.images):
    if not im.users:bpy.data.images.remove(im)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=True)
print('OBJS',len([o for o in bpy.data.objects if o.type=='MESH']),'IMAGES',[(i.name,bool(i.packed_file)) for i in bpy.data.images])
