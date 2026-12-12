import bpy,numpy as np,math,os
from mathutils import Vector
W=os.path.abspath('weave')
def mats():
    M=[]
    for k in range(5):
        n='Cord%d'%k;m=bpy.data.materials.get(n)
        if not m:
            m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(W+'/Cord%d.png'%k);i.image.alpha_mode='CHANNEL_PACKED';j=t.nodes.new('ShaderNodeTexImage');j.image=bpy.data.images.load(W+'/Cord%d_N.png'%k);j.image.colorspace_settings.name='Non-Color'
            v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='Col';x=t.nodes.new('ShaderNodeVectorMath');x.operation='MULTIPLY';y=t.nodes.new('ShaderNodeVectorMath');y.operation='SCALE';y.inputs['Scale'].default_value=4.2;nm=t.nodes.new('ShaderNodeNormalMap');l=t.links.new
            l(i.outputs['Color'],x.inputs[0]);l(v.outputs['Color'],x.inputs[1]);l(x.outputs[0],y.inputs[0]);l(y.outputs[0],b.inputs['Base Color']);l(j.outputs['Color'],nm.inputs['Color']);l(nm.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=.85
            g=t.nodes.new('ShaderNodeMath');g.operation='MULTIPLY';g.inputs[1].default_value=3.;l(v.outputs['Alpha'],g.inputs[0]);l(g.outputs[0],b.inputs['Emission Strength']);l(v.outputs['Color'],b.inputs['Emission Color'])
        M.append(m)
    return M
def load(name,npz,coll=None):
    d=np.load(npz);P=d['P'][:,[0,2,1]];T=d['T'][:,::-1];me=bpy.data.meshes.new(name);me.vertices.add(len(P));me.vertices.foreach_set('co',P.ravel());me.loops.add(T.size);me.loops.foreach_set('vertex_index',T.ravel().astype('i4'));me.polygons.add(len(T));me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype='i4'))
    me.update(calc_edges=True)
    I=np.empty(T.size,'i4');me.loops.foreach_get('vertex_index',I)
    for n,k in(('UVMap','U'),('Surface','L')): u=me.uv_layers.new(name=n);u.data.foreach_set('uv',d[k][I].ravel())
    c=me.color_attributes.new('Col','FLOAT_COLOR','POINT');s=d['C'].copy();s[:,:3]=np.where(s[:,:3]<=.04045,s[:,:3]/12.92,((s[:,:3]+.055)/1.055)**2.4);c.data.foreach_set('color',s.ravel())
    for m in mats():me.materials.append(m)
    me.polygons.foreach_set('material_index',d['L'][T[:,0],0].round().astype('i4'));me.polygons.foreach_set('use_smooth',np.ones(len(T),bool));me.normals_split_custom_set_from_vertices(d['N'][:,[0,2,1]].tolist())
    o=bpy.data.objects.new(name,me);(coll or bpy.context.scene.collection).objects.link(o);return o
def stage(sun=(.5,-.6,.65),sky=(.5,.62,.7)):
    s=bpy.context.scene;s.render.engine=next(e for e in('BLENDER_EEVEE','BLENDER_EEVEE_NEXT') if e in [i.identifier for i in s.render.bl_rna.properties['engine'].enum_items] or e=='BLENDER_EEVEE')
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=next(q for q in w.node_tree.nodes if q.type=='BACKGROUND');b.inputs[0].default_value=(*sky,1);b.inputs[1].default_value=.7
    l=bpy.data.lights.new('s','SUN');l.energy=3.2;l.color=(1,.86,.7);o=bpy.data.objects.new('s',l);s.collection.objects.link(o);o.rotation_euler=Vector(sun).to_track_quat('Z','Y').to_euler();s.view_settings.view_transform='Standard'
def shot(f,p,t,fov=60,w=1400,h=850):
    s=bpy.context.scene;c=bpy.data.objects.get('cam') or bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))
    if c.name not in s.collection.objects:s.collection.objects.link(c)
    c.data.angle=math.radians(fov);c.data.clip_end=3000;c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();s.camera=c;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=os.path.abspath(f);bpy.ops.render.render(write_still=True)
