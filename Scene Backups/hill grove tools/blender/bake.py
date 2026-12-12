import bpy,time
OUT=r'C:\Users\qsjjt\AppData\Local\Temp\claude\s\547030442664\scratchpad\bl\bake'+'\\'
def only(act,others=()):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in others: o.hide_set(False); o.select_set(True)
    act.select_set(True); bpy.context.view_layer.objects.active=act
def unwrap(n):
    o=bpy.data.objects[n+'_LOD0']; only(o)
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.003,area_weight=.6,correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT')
def bake(n,size=2048,ext=.1):
    sc=bpy.context.scene; lo,hi=bpy.data.objects[n+'_LOD0'],bpy.data.objects[n+'_High']; eng=sc.render.engine
    m=bpy.data.materials.get(n+'_Trunk') or bpy.data.materials.new(n+'_Trunk'); m.use_nodes=True; nt=m.node_tree
    for x in [x for x in nt.nodes if x.type=='TEX_IMAGE']: nt.nodes.remove(x)
    t=nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active=t; lo.data.materials.clear(); lo.data.materials.append(m)
    sc.render.engine='CYCLES'; sc.cycles.samples=24; st={o.name:o.hide_render for o in sc.objects}
    for o in sc.objects: o.hide_render=o not in(lo,hi)
    cs={c.name:c.hide_render for c in bpy.data.collections}
    for c in bpy.data.collections: c.hide_render=False
    hi.hide_set(False); only(lo,[hi]); b=sc.render.bake; T=time.time()
    for kind,k in (('NORMAL',{}),('DIFFUSE',dict(pass_filter={'COLOR'})),('AO',{})):
        nm=f'{n}_{kind}'; im=bpy.data.images.get(nm)
        if im: bpy.data.images.remove(im)
        im=bpy.data.images.new(nm,size,size,float_buffer=False); im.colorspace_settings.name='sRGB' if kind=='DIFFUSE' else 'Non-Color'; t.image=im
        bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=ext,max_ray_distance=ext*2.2,margin=12,**k); im.filepath_raw=OUT+nm+'.png'; im.file_format='PNG'; im.save()
    sc.render.engine=eng; hi.hide_set(True)
    for o in sc.objects: o.hide_render=st[o.name]
    for c in bpy.data.collections: c.hide_render=cs[c.name]
    print(n,'baked',round(time.time()-T,1),'s')
def boost(n,zt,k):
    """more texture for the trunk people stand next to, less for the branches overhead"""
    import bmesh
    o=bpy.data.objects[n+'_LOD0']; bm=bmesh.new(); bm.from_mesh(o.data); uv=bm.loops.layers.uv[0]; seen=set(); c=0
    for f in bm.faces:
        if f in seen: continue
        st=[f]; seen.add(f); I=[]
        while st:
            x=st.pop(); I.append(x)
            for l in x.loops:
                for m in l.edge.link_loops:
                    if m.face in seen: continue
                    if (m.link_loop_next[uv].uv-l[uv].uv).length<1e-5 and (m[uv].uv-l.link_loop_next[uv].uv).length<1e-5: seen.add(m.face); st.append(m.face)
        A=sum(x.calc_area() for x in I); z=sum(x.calc_area()*x.calc_center_median().z for x in I)/max(A,1e-9); s=k if z<zt else 1
        if A<.012: s*=.5
        for x in I:
            for l in x.loops: l[uv].uv*=s
        c+=1
    bm.to_mesh(o.data); bm.free(); only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0025,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); print(n,'islands',c)
def outward(n):
    h=bpy.data.objects[n+'_High']; h.hide_set(False); only(h); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); h.hide_set(True)
