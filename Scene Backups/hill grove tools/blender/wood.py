# throwaway: low-poly wood for the prototype trees, from their own curves
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix,noise
SP={ # name: (location x, wood curves, voxel, LOD tris, mode)
 'Parasol':(0,['P01_Branches'],.04,(3600,1200,420),'smooth',.06),
 'LaceParasol':(70,['P06_Branches'],.04,(3200,1100,400),'smooth',.065),
 'NetCanopy':(126,['P10_Frame'],.04,(2600,1000,380),'smooth',0),
 'Bristlecone':(14,['P02_Fibre','P02_Bark','P02_Core'],.04,(4200,1500,500),'cord',0),
 'SkeinParasol':(56,['P05_Fibre','P05_Bark','P05_Core'],.045,(4600,1600,550),'cord',0),
 'YarnColumn':(98,['P08_Cords%d'%i for i in range(7)]+['P08_Band0.9', 'P08_Band1.8', 'P08_Band2.55'],.04,(5600,2000,700),'cord',0),
 'KnotTree':(112,['P09_Indigo_c','P09_Black_c','P09_Jute_c','P09_Core'],.035,(3800,1400,480),'cord',0),
 'LoomBanyan':(156,['P12_Trunk','P12_Core','P12_Threads'],.05,(4800,1700,600),'cord',.05)}
def coll(n):
    c=bpy.data.collections.get(n)
    if not c: c=bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c
def curve_mesh(src,loc,minr=0,maxr=9,sides=None):
    o=bpy.data.objects[src]; d=o.data.copy()
    for s in list(d.splines):
        r=max(p.radius for p in s.points)
        if r<minr or r>=maxr: d.splines.remove(s)
    if not len(d.splines): return None
    if sides is not None: d.bevel_resolution=sides; d.resolution_u=1
    t=bpy.data.objects.new('tmpc',d); bpy.context.scene.collection.objects.link(t); t.matrix_world=o.matrix_world
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); me.transform(Matrix.Translation((-loc,0,0))@o.matrix_world)
    bpy.data.objects.remove(t); bpy.data.curves.remove(d); return me
def join(ms,name,col):
    obs=[]
    for m in ms:
        o=bpy.data.objects.new('j',m); col.objects.link(o); obs.append(o)
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name; o.data.name=name; return o
def apply(o,t,**k):
    m=o.modifiers.new('m',t)
    for a,b in k.items(): setattr(m,a,b)
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=m.name)
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def hollow(lo):
    """remove the inside walls, which nobody can see"""
    from mathutils.bvhtree import BVHTree
    apply(lo,'DECIMATE',ratio=min(1,40000/tris(lo))); me=lo.data; bv=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]); D=[]
    for i in range(48):
        z=1-2*(i+.5)/48; a=i*2.39996; r=math.sqrt(1-z*z); D.append(Vector((r*math.cos(a),r*math.sin(a),z)))
    inn=[]
    for p in me.polygons:
        o=p.center+p.normal*.004; n_=p.normal; f=0
        for d in D:
            if d.dot(n_)>.1 and bv.ray_cast(o,d,30)[0] is None: f+=1
            if f>0: break
        inn.append(f<1)
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i,x in enumerate(inn) if x],context='FACES')
    # drop leftover scraps
    seen=set(); dead=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); P=[]
        while st:
            x=st.pop(); P.append(x)
            for e in x.link_edges:
                w=e.other_vert(x)
                if w not in seen: seen.add(w); st.append(w)
        if len(P)<120: dead+=P
    bmesh.ops.delete(bm,geom=dead,context='VERTS'); bm.to_mesh(me); bm.free(); print('inside faces removed',sum(inn),'of',len(inn))
def build(n):
    loc,srcs,vox,T,mode,minr=SP[n]; col=coll('V_'+n)
    for o in list(col.objects): bpy.data.objects.remove(o)
    hi=join([m for m in (curve_mesh(s,loc,minr) for s in srcs) if m],n+'_High',col)
    # remeshed shell
    lo=hi.copy(); lo.data=hi.data.copy(); lo.name=n+'_Shell'; col.objects.link(lo); apply(lo,'REMESH',mode='VOXEL',voxel_size=vox,adaptivity=0)
    if mode=='smooth':
        # soften joints, flare the foot, and give the surface slow bark swells; this becomes the bake source too
        apply(lo,'SMOOTH',factor=.5,iterations=14)
        me=lo.data; zc=np.array([v.co.z for v in me.vertices]); base=[v for v in me.vertices]
        nrm=[v.normal.copy() for v in me.vertices]
        for v,q in zip(me.vertices,nrm):
            p=v.co; r=math.hypot(p.x,p.y); a=math.atan2(p.y,p.x); big=min(1,r/.25) if p.z<2.6 else .35
            fl=math.exp(-max(p.z,0)/.42) if r<1.2 else 0; ridge=.5+.5*math.sin(a*6+1.3*math.sin(a*2)+p.z*.7)
            d=noise.fractal(Vector((p.x*1.6,p.y*1.6,p.z*.7)),1,2,4)*.05*big+noise.fractal(Vector((p.x*7,p.y*7,p.z*1.8)),1,2,3)*.012
            v.co=p+q*d+Vector((p.x,p.y,0))*fl*(.18+.4*ridge)
        m=hi.data.materials[0]; bpy.data.objects.remove(hi); hi=lo.copy(); hi.data=lo.data.copy(); hi.name=n+'_High'; col.objects.link(hi); hi.data.materials.clear(); hi.data.materials.append(m)
    else: apply(lo,'SMOOTH',factor=.5,iterations=5)
    # keep only pieces that matter
    bm=bmesh.new(); bm.from_mesh(lo.data); seen=set(); parts=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); P=[]
        while st:
            x=st.pop(); P.append(x)
            for e in x.link_edges:
                w=e.other_vert(x)
                if w not in seen: seen.add(w); st.append(w)
        parts.append(P)
    big=max(len(p) for p in parts); dead=[v for p in parts if len(p)<60 for v in p]; bmesh.ops.delete(bm,geom=dead,context='VERTS'); bm.to_mesh(lo.data); bm.free()
    k=tris(lo)
    if n in('YarnColumn','KnotTree'): hollow(lo)
    apply(lo,'DECIMATE',ratio=T[0]/tris(lo)); lo.name=n+'_LOD0'
    for p in lo.data.polygons: p.use_smooth=True
    for p in hi.data.polygons: p.use_smooth=True
    for o in col.objects: o.location=(loc,-40,0)
    print(n,'high',tris(hi),'shell',k,'pieces',len(parts),'LOD0',tris(lo),'z',min(v.co.z for v in lo.data.vertices),max(v.co.z for v in lo.data.vertices))
