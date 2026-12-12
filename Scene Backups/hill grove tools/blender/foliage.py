# throwaway: light card foliage on the prototype's own leaf positions, then one mesh per LOD (trunk + cards)
import bpy,bmesh,json,math,random,numpy as np
from mathutils import Vector,Matrix
B='C:/Users/qsjjt/AppData/Local/Temp/claude/s/547030442664/scratchpad/bl/'; D=json.load(open(B+'place.json'))
class M:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.c=[];s.n=[]
    def quadgrid(s,P,UV,R,seed,N,faces):
        b=len(s.v); s.v+=[Vector(p) for p in P]; s.f+=[tuple(b+i for i in f) for f in faces]; s.uv+=UV; s.c+=[(r,seed,0,1) for r in R]; s.n+=[Vector(n).normalized() for n in N]
def cell(i,j,x,y): return ((i+x)/4,1-(j+1-y)/4)          # cell column i, row j from the top of the sheet; x,y inside it from bottom left
def soft(n,p,C,k=.55): return n*(1-k)+(p-C).normalized()*k
def rosette(m,mx,ti,tj,si,sj,R,H,seed,C,lod,up=.0):
    """mx places it; R radius, H height; a cupped top view plus crossed side views"""
    P=[mx@Vector(p) for p in((0,0,.1*H),(-R,-R,.3*H),(R,-R,.3*H),(R,R,.3*H),(-R,R,.3*H))]; n=(mx.to_3x3()@Vector((0,0,1))).normalized()
    m.quadgrid(P,[cell(ti,tj,*q) for q in((.5,.5),(0,0),(1,0),(1,1),(0,1))],[.2,.6,.6,.6,.6],seed,[soft(n,p,C) for p in P],[(0,1,2),(0,2,3),(0,3,4),(0,4,1)])
    for k in range(2 if lod<2 else 1 if lod==2 else 1):
        a=seed*6.28+k*math.pi/2; d=Vector((math.cos(a),math.sin(a),0)); q=[mx@(d*x*R*1.02+Vector((0,0,z*H*1.35-.09*H))) for x,z in((-1,0),(1,0),(1,1),(-1,1))]; nn=(mx.to_3x3()@Vector((-d.y,d.x,.0))).normalized()
        m.quadgrid(q,[cell(si,sj,*u) for u in((0,0),(1,0),(1,1),(0,1))],[.15,.15,.7,.7],seed,[soft(nn*.4+n*.6,p,C,.5) for p in q],[(0,1,2,3)])
def thin(L,keep,grow,key=lambda m:m.translation):
    """merge neighbouring tufts into fewer, bigger ones"""
    P=np.array([key(m)[:] for m in L]); left=list(range(len(L))); random.Random(3).shuffle(left); n=max(1,round(len(L)*keep)); idx=[left[0]]; d=((P-P[idx[0]])**2).sum(1)
    while len(idx)<n: i=int(d.argmax()); idx.append(i); d=np.minimum(d,((P-P[i])**2).sum(1))
    own=((P[:,None]-P[idx][None])**2).sum(-1).argmin(1); out=[]
    for k,i in enumerate(idx):
        mm=L[i].copy(); c=P[own==k].mean(0); q=P[i]*.5+c*.5; C0=P.mean(0); w=SHR*(grow-1); q=C0+(q-C0)*(1-np.array([w,w,w*.6])); mm.translation=Vector(q); out.append((i,mm@Matrix.Scale(grow,4)))
    return out
SHR=.17
def crown(n,m,lod):
    global SHR; SHR=.05 if n=='Bristlecone' else .1 if n=='LoomBanyan' else .17
    R=random.Random(7); L=[Matrix(d['m']) for d in D.get(n,[])]; keep,grow=((1,1.),(.5,1.36),(.22,2.0))[lod]
    if n in('Parasol','SkeinParasol','LoomBanyan','Bristlecone'):
        C=sum((x.translation for x in L),Vector())/len(L)-Vector((0,0,1.5 if n!='Bristlecone' else .3)); 
        for i,mx in thin(L,keep,grow):
            d=D[n][i]; r=.5*(d['mx'][0]-d['mn'][0]+d['mx'][1]-d['mn'][1])/2*1.1; h=d['mx'][2]*(1.25 if n!='Bristlecone' else 1.5)
            a,b={'Parasol':((0,0),(0,1)),'SkeinParasol':((1,0),(1,1)),'Bristlecone':((0,2),(1,2)),'LoomBanyan':((2,0),(2,1)) if d['mat']=='P12_Pile' else ((3,0),(3,1))}[n]; rosette(m,mx,*a,*b,r,h,R.random(),C,lod)
    if n=='LoomBanyan':
        T=[t for t in D['P12_Threads'] if t['r']<.05]
        if lod==2: T=T[::2]
        for t in T:
            p0,p1=Vector(t['p'][0])-Vector((156,0,0)),Vector(t['p'][-1])-Vector((156,0,0)); 
            if p0.z<p1.z: p0,p1=p1,p0
            p1=Vector((p1.x,p1.y,max(p1.z,.12))); j=R.randrange(4); w=(.105,.12,.17)[lod]; s=R.random()
            for k in range(2 if lod<2 else 1):
                a=s*6.28+k*math.pi/2; d=Vector((math.cos(a),math.sin(a),0))*w; q=[p1-d,p1+d,p0+d,p0-d]; u0,u1=.5+j/16,.5+(j+1)/16; m.quadgrid(q,[(u0,0),(u1,0),(u1,.5),(u0,.5)],[.8,.8,0,0],s,[Vector((-d.y,d.x,0))]*4,[(0,1,2,3)])
    if n=='LaceParasol':
        C=sum((x.translation for x in L),Vector())/len(L)-Vector((0,0,1.2))
        keep,grow=((1,1.),(.55,1.3),(.26,1.85))[lod]
        for i,mx in thin(L,keep,grow):
            s=R.random(); fl=R.random()<.5; pr=[(-.17,-.03),(.17,-.03),(.55,.66),(.55,1.07),(-.55,1.07),(-.55,.66)]; q=[mx@Vector((x,0,z)) for x,z in pr]; nn=(mx.to_3x3()@Vector((0,1,0))).normalized()
            if nn.dot(q[3]-C)<0: nn=-nn
            m.quadgrid(q,[cell(3,3,.5+(-x if fl else x)/1.1,(z+.03)/1.1) for x,z in pr],[.1,.1,.4,.7,.7,.4],s,[soft(nn,p,C,.6) for p in q],[(0,1,2,5),(5,2,3,4)])
    if n=='YarnColumn':
        C=sum((x.translation for x in L),Vector())/len(L)-Vector((0,0,1.5)); keep,grow=((1,1.),(.6,1.25),(.3,1.75))[lod]
        for i,mx in thin(L,keep,grow):
            k=int(D[n][i]['mat'][-1]); s=R.random()
            for e in range((3,2,1)[lod] if lod<2 else 2):
                a=s*6.28+e*math.pi/(3 if lod==0 else 2); d=Vector((math.cos(a),math.sin(a),0)); pr=[(-.6,-1.12),(.6,-1.12),(.6,.07),(-.6,.07)]; q=[mx@(d*x+Vector((0,0,z))) for x,z in pr]; nn=Vector((-d.y,d.x,0))
                m.quadgrid(q,[cell(k%4,k//4,x/1.2+.5,(z+1.12)/1.19) for x,z in pr],[.75,.75,.15,.15],s,[soft(nn*.5+Vector((0,0,.5)),p,C,.5) for p in q],[(0,1,2,3)])
    if n=='KnotTree':
        for x,y,z in((2.34,.44,2.52),(-.68,.81,3.18),(.14,.49,4.75),(.32,-.76,3.94)):
            s=R.random()
            for e in range((5,3,2)[lod]):
                a=s*6.28+e*math.pi/(5,3,2)[lod]; d=Vector((math.cos(a),math.sin(a),0)); q=[Vector((x,y,z))+d*u+Vector((0,0,w)) for u,w in((-.2,-1.72),(.2,-1.72),(.15,0),(-.15,0))]; o=R.random()*.45; m.quadgrid(q,[cell(3,1,o+u,v) for u,v in((0,0),(.5,0),(.45,1),(.05,1))],[.8,.8,0,0],s,[Vector((-d.y,d.x,.2))]*4,[(0,1,2,3)])
    if n=='NetCanopy':
        o=bpy.data.objects['P10_Canopy']; me=o.data.copy(); t=bpy.data.objects.new('tmpN',me); bpy.context.scene.collection.objects.link(t); md=t.modifiers.new('d','DECIMATE'); md.ratio=(620,230,90)[lod]/sum(len(p.vertices)-2 for p in me.polygons); dg=bpy.context.evaluated_depsgraph_get(); dm=t.evaluated_get(dg).to_mesh(); W=[v.co.copy() for v in dm.vertices]; N=[v.normal.copy() for v in dm.vertices]; sg=1 if sum(q.z for q in N)>0 else -1
        net=lambda p:((p.x/10.5+.5)*.5,(p.y/10.5+.5)*.5); m.quadgrid(W,[net(p) for p in W],[.25+.5*(math.hypot(p.x,p.y)/5.2)**2 for p in W],.5,[q*sg for q in N],[tuple(f.vertices)[::sg] for f in dm.polygons]); t.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(t); bpy.data.meshes.remove(me)
        S=(10,7,0)[lod]
        if S:      # the net sleeve pulled over the trunk
            P=[];U=[];N=[];F=[]
            for j,(z,r) in enumerate(((.15,.56),(1.6,.45),(3.3,.36))):
                for i in range(S+1): a=2*math.pi*i/S; P.append((r*math.cos(a),r*math.sin(a),z)); U.append((.08+.17*i/S*1.6,.15+z*.047)); N.append((math.cos(a),math.sin(a),0))
            for j in range(2):
                for i in range(S): b=j*(S+1)+i; F.append((b,b+1,b+S+2,b+S+1))
            m.quadgrid(P,U,[0]*len(P),.5,N,F)
        for mx in L:
            S=(8,6,4)[lod]; rings=((-1.5,.05),(-1.1,.72),(-.2,1.),(.7,.72),(1.35,.12)) if lod<2 else ((-1.5,.05),(-.5,1.1),(1.35,.1)); P=[];U=[];N=[];F=[]; s=R.random()
            for j,(z,r) in enumerate(rings):
                for i in range(S+1): a=2*math.pi*i/S; P.append(mx@Vector((r*math.cos(a),r*math.sin(a),z))); U.append((.5+.01+.23*abs(((i*2/S)%2)-1),.25+.02+.21*(z+1.5)/3)); N.append(Vector((math.cos(a),math.sin(a),z*.45)))
            for j in range(len(rings)-1):
                for i in range(S): b=j*(S+1)+i; F.append((b,b+1,b+S+2,b+S+1))
            m.quadgrid(P,U,[.35]*len(P),s,N,F); c=mx.translation
            if lod<2: m.quadgrid([c+Vector((-.03,0,.4)),c+Vector((.03,0,.4)),c+Vector((.03,0,1.1)),c+Vector((-.03,0,1.1))],[(.515,.26),(.525,.26),(.525,.48),(.515,.48)],[.35,.35,.3,.3],s,[(0,1,0)]*4,[(0,1,2,3)])
SHEET={'YarnColumn':'Grove_Yarn','KnotTree':'Grove_Yarn','NetCanopy':'Grove_Yarn'}
WOODT={'Parasol':(1200,380),'LaceParasol':(1100,360),'NetCanopy':(900,320),'Bristlecone':(1500,450),'SkeinParasol':(1600,480),'YarnColumn':(2400,1500),'KnotTree':(1400,420),'LoomBanyan':(1700,520)}
def preview(sheet):
    m=bpy.data.materials.get(sheet)
    if not m:
        m=bpy.data.materials.new(sheet); m.use_nodes=True; nt=m.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); nt.links.new(t.outputs['Color'],p.inputs['Base Color']); g=nt.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.4; nt.links.new(t.outputs['Alpha'],g.inputs[0]); nt.links.new(g.outputs[0],p.inputs['Alpha']); p.inputs['Roughness'].default_value=.8
    t=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'); f=B+'../out/'+sheet+'.png'
    if t.image: t.image.filepath=f; t.image.reload()
    else: t.image=bpy.data.images.load(f)
    return m
def assemble(n):
    col=bpy.data.collections['V_'+n]; base=bpy.data.objects.get(n+'_Wood') or bpy.data.objects[n+'_LOD0']; base.name=n+'_Wood'
    for o in list(col.objects):
        if o.name.startswith(n+'_LOD'): bpy.data.objects.remove(o)
    sheet=SHEET.get(n,'Grove_Leaves'); mat=preview(sheet); out=[]
    for lod in range(3):
        w=base.copy(); w.data=base.data.copy(); col.objects.link(w); w.hide_set(False); w.hide_render=False
        if lod:
            k=sum(len(p.vertices)-2 for p in w.data.polygons); md=w.modifiers.new('d','DECIMATE'); md.ratio=WOODT[n][lod-1]/k
            for x in bpy.context.selected_objects: x.select_set(False)
            bpy.context.view_layer.objects.active=w; w.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name)
        wt=sum(len(p.vertices)-2 for p in w.data.polygons); m=M(); crown(n,m,lod); me=bpy.data.meshes.new('c'); me.from_pydata(m.v,[],m.f); me.materials.append(mat); u=me.uv_layers.new(name='UVMap'); li=[l.vertex_index for l in me.loops]; u.data.foreach_set('uv',[x for i in li for x in m.uv[i]])
        for a,d in((me,m.c),(w.data,None)):
            c=a.color_attributes.new('Col','BYTE_COLOR','CORNER'); L_=[l.vertex_index for l in a.loops]; c.data.foreach_set('color_srgb',[x for i in L_ for x in (d[i] if d else (0,.5,0,1))])
        for p in me.polygons: p.use_smooth=True
        me.normals_split_custom_set_from_vertices([x[:] for x in m.n]); co=bpy.data.objects.new('c',me); col.objects.link(co); co.location=w.location; ct=sum(len(f)-2 for f in m.f)
        for x in bpy.context.selected_objects: x.select_set(False)
        co.select_set(True); w.select_set(True); bpy.context.view_layer.objects.active=w; bpy.ops.object.join(); w.name=f'{n}_LOD{lod}'; w.data.name=w.name; w['lod']=lod; out.append((wt,ct)); w.hide_render=False
    base.hide_set(True); base.hide_render=True; print(n,'wood+cards',out,[m.name for m in w.data.materials])
def trunkpreview(n):
    m=bpy.data.materials[n+'_Trunk']; nt=m.node_tree; p=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value=.8
    for x in [x for x in nt.nodes if x.type in('TEX_IMAGE','NORMAL_MAP')]: nt.nodes.remove(x)
    a=nt.nodes.new('ShaderNodeTexImage'); a.image=bpy.data.images[n+'_DIFFUSE']; nt.links.new(a.outputs['Color'],p.inputs['Base Color']); b=nt.nodes.new('ShaderNodeTexImage'); b.image=bpy.data.images[n+'_NORMAL']; k=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(b.outputs['Color'],k.inputs['Color']); nt.links.new(k.outputs['Normal'],p.inputs['Normal'])

def export(n):
    G='D:/Unity Projects/Pink Hill Zone/Assets/PinkHillZone/Forest/Game/Models/'
    for s in bpy.context.selected_objects: s.select_set(False)
    L=[bpy.data.objects[f'{n}_LOD{i}'] for i in range(3)]; keep=L[0].location.copy(); e=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(e)
    for o in L: o.location=(0,0,0); o.parent=e; o.select_set(True)
    e.select_set(True); bpy.ops.export_scene.fbx(filepath=G+n+'.fbx',use_selection=True,object_types={'EMPTY','MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',bake_space_transform=True,mesh_smooth_type='OFF',use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,colors_type='SRGB')
    for o in L: o.parent=None; o.location=keep
    bpy.data.objects.remove(e)
