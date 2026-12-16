import bpy,numpy as np,struct,os,math,random
P='C:/pinkhill_work/'
T='D:/VRChat Worlds/PinkHillZone/Assets/PinkHillZone/Forest/Game/Textures/'
def load(n):
    b=open(P+f'data/tree_{n}.bin','rb');nv,ns=struct.unpack('<ii',b.read(8));V=np.frombuffer(b.read(nv*48),'<f4').reshape(nv,12);S=[]
    for s in range(ns):
        k,=struct.unpack('<i',b.read(4));S.append(np.frombuffer(b.read(4*k),'<i4').reshape(-1,3))
    return V,S
def scene():
    s=bpy.data.scenes.get('Tree Rework') or bpy.data.scenes.new('Tree Rework')
    bpy.context.window.scene=s;return s
def mat(name,img,cut=False,tint=(1,1,1)):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED');t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img,check_existing=True)
    L.new(t.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9
    if cut:
        g=N.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.45
        L.new(t.outputs['Alpha'],g.inputs[0]);L.new(g.outputs[0],b.inputs['Alpha'])
    return m
def put(name,V,S,mats,x=0):
    """V,S in Unity space; shown in Blender as x,z,y with winding reversed"""
    old=bpy.data.objects.get(name)
    me=bpy.data.meshes.new(name)
    F=np.concatenate(S)[:,::-1]
    me.from_pydata(V[:,[0,2,1]].tolist(),[],F.tolist())
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.repeat(np.arange(len(S)),[len(s) for s in S]).astype('i4'))
    i=F.ravel();u=me.uv_layers.new(name='UVMap');u.data.foreach_set('uv',V[i,6:8].ravel())
    c=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');c.data.foreach_set('color',V[i,8:12].ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(F));me.update()
    if old:
        p=old.data;old.data=me;o=old
        if not p.users:bpy.data.meshes.remove(p)
    else:
        o=bpy.data.objects.new(name,me);scene().collection.objects.link(o)
    o.location.x=x;return o
def setup():
    s=scene()
    if not s.world:
        w=bpy.data.worlds.new('Tree Rework Sky');w.use_nodes=True
        b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(.55,.72,.75,1);b.inputs[1].default_value=.9;s.world=w
        l=bpy.data.lights.new('Tree Rework Sun','SUN');l.energy=2.6;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.rotation_euler=(.9,.2,.6)
        s.view_settings.view_transform='Standard'
    return s

def export(name,lods,orders,mn):
    old=bpy.context.window.scene
    t=bpy.data.scenes.get('Tree FBX') or bpy.data.scenes.new('Tree FBX')
    for o in list(t.objects):
        d=o.data;bpy.data.objects.remove(o)
        if d and not d.users:bpy.data.meshes.remove(d)
    bpy.context.window.scene=t
    e=bpy.data.objects.new(name,None);t.collection.objects.link(e)
    ms=[bpy.data.materials.get(m) or bpy.data.materials.new(m) for m in mn]
    for i,(V,S) in enumerate(lods):
        n=f'{name}_LOD{i}';F=np.concatenate(S)[:,::-1];me=bpy.data.meshes.new(n)
        me.from_pydata(np.stack([-V[:,0],-V[:,2],V[:,1]],1).tolist(),[],F.tolist())
        for m in ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.repeat(orders[i],[len(s) for s in S]).astype('i4'))
        me.polygons.foreach_set('use_smooth',[True]*len(F))
        j=F.ravel();me.uv_layers.new(name='UVMap').data.foreach_set('uv',V[j,6:8].astype('f4').ravel())
        me.color_attributes.new('Col','BYTE_COLOR','CORNER').data.foreach_set('color_srgb',np.clip(V[j,8:12],0,1).astype('f4').ravel())
        N=np.stack([-V[:,3],-V[:,5],V[:,4]],1);N=N/np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None]
        me.normals_split_custom_set_from_vertices(N.tolist());me.update()
        o=bpy.data.objects.new(n,me);t.collection.objects.link(o);o.parent=e;assert o.name==n,o.name
    assert e.name==name,e.name
    bpy.ops.object.select_all(action='DESELECT')
    for o in t.objects:o.select_set(True)
    out=P+f'data/{name}.fbx'
    bpy.ops.export_scene.fbx(filepath=out,use_selection=True,object_types={'EMPTY','MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',bake_space_transform=True,mesh_smooth_type='OFF',use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,colors_type='SRGB')
    bpy.context.window.scene=old
    return out
