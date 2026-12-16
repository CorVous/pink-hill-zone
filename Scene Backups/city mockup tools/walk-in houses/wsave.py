import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import welcome as w,bpy
from kit import mat
PROJ=sys.argv[sys.argv.index('--')+1];OUT=PROJ+'/Assets/PinkHillZone/City/Source~/WelcomeWalkIn.blend'
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
S=bpy.context.scene;S.name='Welcome walk-in'
def add(col,n,v,f,uv=None,m=None,sm=None):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);o=bpy.data.objects.new(n,me);col.objects.link(o)
    if m:me.materials.append(mat(m))
    if uv:me.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for p in uv for c in p]);me.polygons.foreach_set('use_smooth',sm)
    me.update()
for l in range(3):
    s=w.build(l);c=bpy.data.collections.new(('Near','Middle','Far')[l]);S.collection.children.link(c);G={}
    for m,P,F,U,sm,_ in s.I:
        d=G.setdefault(m,[[],[],[],[]]);o=len(d[0]);d[0]+=[tuple(p) for p in P];d[1]+=[[o+i for i in f] for f in F];d[2]+=[u for q in U for u in q];d[3]+=[sm]*len(F)
    for m,d in G.items():add(c,f'{c.name} '+' '.join(map(str,m)),d[0],d[1],d[2],m,d[3])
    if l:c.hide_render=True;bpy.context.view_layer.layer_collection.children[c.name].hide_viewport=True
    else:
        k=bpy.data.collections.new('Collider');S.collection.children.link(k);add(k,'Collider',[tuple(v) for q in s.col for v in q],[[4*i,4*i+1,4*i+2,4*i+3] for i in range(len(s.col))]);k.hide_render=True;bpy.context.view_layer.layer_collection.children['Collider'].hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
for i in bpy.data.images:
    if i.source=='FILE':
        b=os.path.basename(i.filepath);p=[q for q in(f'{PROJ}/Assets/PinkHillZone/{d}/Textures/{b}' for d in('Buildings','Lantern')) if os.path.isfile(q)];assert p,b;i.filepath=bpy.path.relpath(p[0])
for a in [a for c in bpy.data.screens for a in c.areas]:
    for q in a.spaces:
        if q.type=='FILE_BROWSER' and q.params:q.params.directory=b'//'+b'_'*300;q.params.directory=b'//'
S.render.filepath='//'
bpy.data.orphans_purge();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
print('SAVED',len(bpy.data.objects),[i.filepath for i in bpy.data.images if not i.filepath.startswith('//')])
